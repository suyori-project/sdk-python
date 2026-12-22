"""Plugin authoring primitives: ``ManifestBuilder``, ``PluginLifecycle``, and ``PluginServer``."""

from __future__ import annotations

import logging
import threading
from abc import ABC, abstractmethod
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Final, Self
from urllib.parse import urlsplit

from ._generated.descriptors import PROCEDURE_DESCRIPTORS
from ._http import (
    encode_connect_error,
    invoke_route_sync,
    parse_content_type,
    read_bounded_bytes,
    read_chunked_body,
    validate_content_encoding,
    validate_content_type,
)
from ._transport import ConnectError
from .asgi import PluginASGIApp
from .contracts import (
    ConfigValidation,
    HealthReport,
    PluginManifest,
    RateLimitBucket,
    to_proto_json,
    utc_now_rfc3339,
)
from .manifest import (
    IDENTIFIER_RE,
    SEMVER_RE,
    ManifestBuilder,
    ManifestValidationError,
    validate_identifier,
    validate_manifest,
    validate_semver,
)

LOGGER = logging.getLogger("suyori_sdk.plugin")

PLUGIN_SERVICE_FQN: Final[str] = "suyori.plugin.v1.PluginService"
RpcHandler = Callable[[dict[str, Any]], Any]


@dataclass(slots=True)
class _RouteEntry:
    handler: RpcHandler
    request_type: str | None = None
    response_type: str | None = None


class PluginLifecycle(ABC):
    """Mandatory lifecycle interface implemented by every Suyori Python plugin."""

    @abstractmethod
    def manifest(self) -> PluginManifest:
        """Return the plugin's static validated ``PluginManifest``."""

    @abstractmethod
    def health_check(self) -> HealthReport:
        """Report current plugin health and optional non-secret diagnostics."""

    def validate_config(self, config: dict[str, Any]) -> ConfigValidation:
        """Validate plugin-specific declarative configuration passed from core."""
        return ConfigValidation.ok()

    def rate_limits(self) -> list[RateLimitBucket]:
        """Report active upstream rate-limit budget buckets."""
        return []


class _ConnectHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(
        self,
        server_address: tuple[str, int],
        handler_class: type[BaseHTTPRequestHandler],
        plugin_server: PluginServer,
    ) -> None:
        self.plugin_server = plugin_server
        super().__init__(server_address, handler_class)


class _ConnectRequestHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:
        LOGGER.debug("%s - " + format, self.address_string(), *args)

    def _send_bytes(self, status_code: int, content_type: str, raw: bytes) -> None:
        self.send_response(status_code)
        self.send_header("Content-Type", content_type)
        self.send_header("Connect-Protocol-Version", "1")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(raw)

    def _send_connect_error(self, error: ConnectError) -> None:
        status, ct, body = encode_connect_error(error)
        self._send_bytes(status, ct, body)

    def _reject_method(self) -> None:
        self._send_connect_error(
            ConnectError("unimplemented", "ConnectRPC unary endpoints require HTTP POST", 405)
        )

    def do_GET(self) -> None:
        self._reject_method()

    def do_PUT(self) -> None:
        self._reject_method()

    def do_DELETE(self) -> None:
        self._reject_method()

    def do_PATCH(self) -> None:
        self._reject_method()

    def _read_request_body(self, max_bytes: int) -> bytes:
        te_header = self.headers.get("Transfer-Encoding", "")
        length_header = self.headers.get("Content-Length")
        te_tokens = [tok.strip().lower() for tok in te_header.split(",") if tok.strip()]

        if te_tokens:
            if length_header is not None:
                raise ConnectError(
                    "invalid_argument",
                    "ambiguous request framing: both Transfer-Encoding and Content-Length present",
                    400,
                )
            if te_tokens == ["chunked"]:
                return read_chunked_body(self.rfile, max_bytes)
            raise ConnectError("unimplemented", f"unsupported transfer-encoding: {te_header!r}", 501)

        if length_header is None:
            return b""
        try:
            content_length = int(length_header.strip())
        except ValueError:
            raise ConnectError("invalid_argument", "invalid Content-Length header", 400) from None
        return read_bounded_bytes(self.rfile, content_length, max_bytes)

    def do_POST(self) -> None:
        assert isinstance(self.server, _ConnectHTTPServer)
        plugin_server = self.server.plugin_server
        path = urlsplit(self.path).path.lstrip("/")
        parts = path.split("/")
        if len(parts) != 2 or not parts[0] or not parts[1]:
            self._send_connect_error(ConnectError("unimplemented", f"unknown ConnectRPC path: /{path}", 404))
            return
        service, method = parts
        route = plugin_server._lookup_route_entry(service, method)
        if route is None:
            self._send_connect_error(ConnectError("unimplemented", f"unimplemented procedure: {service}/{method}", 404))
            return

        try:
            validate_content_encoding(self.headers.get("Content-Encoding", ""))
            media_type = validate_content_type(
                parse_content_type(self.headers.get("Content-Type", ""))
            )
            body_bytes = self._read_request_body(plugin_server.max_request_bytes)
        except ConnectError as err:
            self._send_connect_error(err)
            return

        status, resp_ct, resp_body = invoke_route_sync(
            service,
            method,
            route.handler,
            media_type,
            body_bytes,
            route.request_type,
            route.response_type,
        )
        self._send_bytes(status, resp_ct, resp_body)


class PluginServer:
    """ConnectRPC server supporting both ``application/json`` and ``application/proto``.

    Built on ``http.server.ThreadingHTTPServer`` with zero external dependencies,
    RFC 9112 chunked transfer decoding, ephemeral port ``0`` binding, and an
    ASGI 3.0 adapter exposed via :attr:`asgi_app`.
    """

    def __init__(
        self,
        lifecycle: PluginLifecycle,
        host: str = "127.0.0.1",
        port: int = 0,
        *,
        max_request_bytes: int = 16 * 1024 * 1024,
    ) -> None:
        self._lifecycle = lifecycle
        self._host = host
        self._requested_port = port
        self.max_request_bytes = max_request_bytes

        self._lock = threading.RLock()
        self._routes: dict[tuple[str, str], _RouteEntry] = {}
        self._httpd: _ConnectHTTPServer | None = None
        self._thread: threading.Thread | None = None
        self._asgi_app: PluginASGIApp | None = None

        self._register_lifecycle_routes()

    def _register_lifecycle_routes(self) -> None:
        self.register_rpc(PLUGIN_SERVICE_FQN, "GetManifest", self._handle_get_manifest)
        self.register_rpc(PLUGIN_SERVICE_FQN, "HealthCheck", self._handle_health_check)
        self.register_rpc(PLUGIN_SERVICE_FQN, "ValidateConfig", self._handle_validate_config)
        self.register_rpc(PLUGIN_SERVICE_FQN, "GetRateLimitStatus", self._handle_get_rate_limit_status)

    def _handle_get_manifest(self, _request: dict[str, Any]) -> dict[str, Any]:
        return {"manifest": to_proto_json(self._lifecycle.manifest())}

    def _handle_health_check(self, _request: dict[str, Any]) -> dict[str, Any]:
        report = self._lifecycle.health_check()
        return {
            "state": report.state.value,
            "message": report.message,
            "checkedAt": report.checked_at or utc_now_rfc3339(),
            "details": dict(report.details),
        }

    def _handle_validate_config(self, request: dict[str, Any]) -> dict[str, Any]:
        raw_config = request.get("config")
        if raw_config is None:
            config: dict[str, Any] = {}
        elif isinstance(raw_config, dict):
            config = raw_config
        else:
            raise ConnectError(
                code="invalid_argument",
                message="ValidateConfigRequest.config must be a JSON object",
                http_status=400,
            )
        validation = self._lifecycle.validate_config(config)
        return {
            "valid": bool(validation.valid and not validation.errors),
            "errors": list(validation.errors),
            "warnings": list(validation.warnings),
        }

    def _handle_get_rate_limit_status(self, _request: dict[str, Any]) -> dict[str, Any]:
        return {"buckets": [to_proto_json(b) for b in self._lifecycle.rate_limits()]}

    def register_rpc(
        self,
        service: str,
        method: str,
        handler: RpcHandler,
        *,
        request_type: str | None = None,
        response_type: str | None = None,
    ) -> Self:
        """Register a ConnectRPC unary handler for ``/<service>/<method>``."""
        svc = service.strip("/")
        mth = method.strip("/")
        if not svc or not mth:
            raise ValueError("service and method must be non-empty strings")
        if not callable(handler):
            raise TypeError("RPC handler must be callable")
        desc = PROCEDURE_DESCRIPTORS.get((svc, mth))
        req_fqn = request_type or (desc.request_type if desc else None)
        resp_fqn = response_type or (desc.response_type if desc else None)
        with self._lock:
            self._routes[(svc, mth)] = _RouteEntry(handler, req_fqn, resp_fqn)
        return self

    def register_service(self, service: str, handlers: Mapping[str, RpcHandler]) -> Self:
        """Register multiple method handlers for a category service."""
        for method, handler in handlers.items():
            self.register_rpc(service, method, handler)
        return self

    def _lookup_route_entry(self, service: str, method: str) -> _RouteEntry | None:
        with self._lock:
            return self._routes.get((service, method))

    @property
    def asgi_app(self) -> PluginASGIApp:
        """Return an ASGI 3.0 callable exposing all registered ConnectRPC routes."""
        with self._lock:
            if self._asgi_app is None:
                self._asgi_app = PluginASGIApp(self)
            return self._asgi_app

    def bind(self) -> tuple[str, int]:
        with self._lock:
            if self._httpd is None:
                self._httpd = _ConnectHTTPServer(
                    (self._host, self._requested_port), _ConnectRequestHandler, self
                )
            host, port = self._httpd.server_address[:2]
            return str(host), int(port)

    @property
    def address(self) -> tuple[str, int]:
        return self.bind()

    @property
    def host(self) -> str:
        return self.address[0]

    @property
    def port(self) -> int:
        return self.address[1]

    @property
    def base_url(self) -> str:
        host, port = self.address
        if ":" in host and not host.startswith("["):
            return f"http://[{host}]:{port}"
        return f"http://{host}:{port}"

    def start(self) -> Self:
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                return self
            self.bind()
            assert self._httpd is not None
            httpd = self._httpd
            thread = threading.Thread(
                target=httpd.serve_forever,
                kwargs={"poll_interval": 0.05},
                name=f"suyori-plugin-{self._lifecycle.manifest().id or 'server'}",
                daemon=True,
            )
            self._thread = thread
            thread.start()
        return self

    def serve_forever(self) -> None:
        self.bind()
        assert self._httpd is not None
        try:
            self._httpd.serve_forever(poll_interval=0.2)
        except KeyboardInterrupt:
            pass
        finally:
            self.shutdown()

    def shutdown(self) -> None:
        with self._lock:
            httpd, thread = self._httpd, self._thread
            self._httpd = None
            self._thread = None
        if httpd is not None:
            if thread is not None and thread.is_alive():
                httpd.shutdown()
            httpd.server_close()
        if thread is not None and thread.is_alive() and thread is not threading.current_thread():
            thread.join(timeout=5.0)

    def __enter__(self) -> Self:
        return self.start()

    def __exit__(self, _exc_type: Any, _exc: Any, _tb: Any) -> None:
        self.shutdown()


__all__ = [
    "IDENTIFIER_RE",
    "PLUGIN_SERVICE_FQN",
    "SEMVER_RE",
    "ManifestBuilder",
    "ManifestValidationError",
    "PluginLifecycle",
    "PluginServer",
    "RpcHandler",
    "validate_identifier",
    "validate_manifest",
    "validate_semver",
]
