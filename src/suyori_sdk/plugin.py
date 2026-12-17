"""Plugin authoring primitives: ``ManifestBuilder``, ``PluginLifecycle``, and ``PluginServer``."""

from __future__ import annotations

import json
import logging
import re
import threading
from abc import ABC, abstractmethod
from collections.abc import Callable, Mapping
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Final, Self
from urllib.parse import urlsplit

from .client import ConnectError
from .contracts import (
    CONTRACT_VERSION,
    ConfigValidation,
    HealthReport,
    MediaDomain,
    PluginCategory,
    PluginManifest,
    RateLimitBucket,
    to_proto_json,
    utc_now_rfc3339,
)

LOGGER = logging.getLogger("suyori_sdk.plugin")

PLUGIN_SERVICE_FQN: Final[str] = "suyori.plugin.v1.PluginService"
IDENTIFIER_RE: Final[re.Pattern[str]] = re.compile(r"^[a-z][a-z0-9_-]{1,62}$")
SEMVER_RE: Final[re.Pattern[str]] = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)

RpcHandler = Callable[[dict[str, Any]], Any]


class ManifestValidationError(ValueError):
    """Raised when a plugin manifest violates Suyori v1 contract invariants."""


def validate_identifier(identifier: str) -> None:
    """Validate Suyori identifier syntax ``^[a-z][a-z0-9_-]{1,62}$``."""
    if not isinstance(identifier, str) or not IDENTIFIER_RE.match(identifier):
        raise ManifestValidationError(
            f"id {identifier!r} must match ^[a-z][a-z0-9_-]{{1,62}}$"
        )


def validate_semver(version: str) -> None:
    """Validate strict SemVer 2.0.0 version syntax."""
    if not isinstance(version, str) or not SEMVER_RE.match(version):
        raise ManifestValidationError(f"version {version!r} is not valid SemVer 2.0.0")


def validate_manifest(manifest: PluginManifest) -> None:
    """Validate all Suyori v1 contract invariants on a ``PluginManifest``."""
    validate_identifier(manifest.id)
    if not isinstance(manifest.name, str) or not manifest.name.strip():
        raise ManifestValidationError("name must not be empty")
    validate_semver(manifest.version)
    if manifest.contract_version != CONTRACT_VERSION:
        raise ManifestValidationError(
            f"contract_version {manifest.contract_version!r} != expected {CONTRACT_VERSION!r}"
        )
    if not isinstance(manifest.license_spdx, str) or not manifest.license_spdx.strip():
        raise ManifestValidationError("license_spdx must not be empty")
    if not manifest.categories:
        raise ManifestValidationError("at least one plugin category is required")
    for category in manifest.categories:
        if not isinstance(category, PluginCategory):
            raise ManifestValidationError(f"invalid plugin category: {category!r}")
        if category is PluginCategory.UNSPECIFIED:
            raise ManifestValidationError("PLUGIN_CATEGORY_UNSPECIFIED is not allowed")
    for domain in manifest.supported_domains:
        if not isinstance(domain, MediaDomain):
            raise ManifestValidationError(f"invalid media domain: {domain!r}")
        if domain is MediaDomain.UNSPECIFIED:
            raise ManifestValidationError("MEDIA_DOMAIN_UNSPECIFIED is not allowed")


class ManifestBuilder:
    """Validated fluent builder for ``suyori.plugin.v1.PluginManifest``."""

    def __init__(
        self,
        id: str,
        name: str,
        version: str,
        license_spdx: str,
    ) -> None:
        self._id = id
        self._name = name
        self._version = version
        self._license_spdx = license_spdx
        self._categories: list[PluginCategory] = []
        self._supported_domains: list[MediaDomain] = []
        self._egress_hosts_hint: list[str] = []
        self._supports_batching = False

    def category(self, category: PluginCategory) -> Self:
        """Declare an implemented plugin category (deduplicated)."""
        if not isinstance(category, PluginCategory):
            raise ManifestValidationError(f"expected PluginCategory, got {type(category).__name__}")
        if category not in self._categories:
            self._categories.append(category)
        return self

    def domain(self, domain: MediaDomain) -> Self:
        """Declare a supported canonical media domain (deduplicated)."""
        if not isinstance(domain, MediaDomain):
            raise ManifestValidationError(f"expected MediaDomain, got {type(domain).__name__}")
        if domain not in self._supported_domains:
            self._supported_domains.append(domain)
        return self

    def egress_host(self, host: str) -> Self:
        """Declare an outbound host hint for narrow operator egress policies."""
        stripped = host.strip()
        if not stripped:
            raise ManifestValidationError("egress host hint must not be empty")
        if stripped not in self._egress_hosts_hint:
            self._egress_hosts_hint.append(stripped)
        return self

    def supports_batching(self, enabled: bool = True) -> Self:
        """Declare whether this plugin supports batched RPC operations."""
        self._supports_batching = bool(enabled)
        return self

    def build(self) -> PluginManifest:
        """Validate all fields and construct an immutable contract-compliant manifest."""
        manifest = PluginManifest(
            id=self._id,
            name=self._name,
            version=self._version,
            contract_version=CONTRACT_VERSION,
            license_spdx=self._license_spdx,
            categories=list(self._categories),
            supported_domains=list(self._supported_domains),
            egress_hosts_hint=list(self._egress_hosts_hint),
            supports_batching=self._supports_batching,
        )
        validate_manifest(manifest)
        return manifest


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

    def _send_json(self, status_code: int, payload: Mapping[str, Any]) -> None:
        raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Connect-Protocol-Version", "1")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(raw)

    def _send_connect_error(self, error: ConnectError) -> None:
        self._send_json(error.http_status, error.to_wire_dict())

    def _reject_method(self) -> None:
        self._send_connect_error(
            ConnectError(
                code="unimplemented",
                message="ConnectRPC unary endpoints require HTTP POST",
                http_status=405,
            )
        )

    def do_GET(self) -> None:
        self._reject_method()

    def do_PUT(self) -> None:
        self._reject_method()

    def do_DELETE(self) -> None:
        self._reject_method()

    def do_PATCH(self) -> None:
        self._reject_method()

    def do_POST(self) -> None:
        assert isinstance(self.server, _ConnectHTTPServer)
        plugin_server = self.server.plugin_server

        path = urlsplit(self.path).path.lstrip("/")
        parts = path.split("/")
        if len(parts) != 2 or not parts[0] or not parts[1]:
            self._send_connect_error(
                ConnectError(
                    code="unimplemented",
                    message=f"unknown ConnectRPC path: /{path}",
                    http_status=404,
                )
            )
            return

        service, method = parts
        handler = plugin_server._lookup_route(service, method)
        if handler is None:
            self._send_connect_error(
                ConnectError(
                    code="unimplemented",
                    message=f"unimplemented procedure: {service}/{method}",
                    http_status=404,
                )
            )
            return

        content_type = self.headers.get("Content-Type", "")
        media_type = content_type.split(";", 1)[0].strip().lower()
        if media_type and media_type != "application/json":
            self._send_connect_error(
                ConnectError(
                    code="unimplemented",
                    message=f"unsupported content-type {media_type!r}; expected application/json",
                    http_status=415,
                )
            )
            return

        length_header = self.headers.get("Content-Length")
        body_bytes = b""
        if length_header is not None:
            try:
                content_length = int(length_header)
            except ValueError:
                self._send_connect_error(
                    ConnectError(
                        code="invalid_argument",
                        message="invalid Content-Length header",
                        http_status=400,
                    )
                )
                return
            if content_length < 0:
                self._send_connect_error(
                    ConnectError(
                        code="invalid_argument",
                        message="negative Content-Length header",
                        http_status=400,
                    )
                )
                return
            if content_length > plugin_server.max_request_bytes:
                self._send_connect_error(
                    ConnectError(
                        code="resource_exhausted",
                        message="request body exceeds configured limit",
                        http_status=413,
                    )
                )
                return
            if content_length > 0:
                body_bytes = self.rfile.read(content_length)

        request_obj: dict[str, Any]
        if not body_bytes.strip():
            request_obj = {}
        else:
            try:
                parsed = json.loads(body_bytes.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._send_connect_error(
                    ConnectError(
                        code="invalid_argument",
                        message="invalid JSON request body",
                        http_status=400,
                    )
                )
                return
            if not isinstance(parsed, dict):
                self._send_connect_error(
                    ConnectError(
                        code="invalid_argument",
                        message="ConnectRPC JSON request body must be a JSON object",
                        http_status=400,
                    )
                )
                return
            request_obj = parsed

        try:
            result = handler(request_obj)
            response_payload = to_proto_json(result) if result is not None else {}
            if not isinstance(response_payload, Mapping):
                raise ConnectError(
                    code="internal",
                    message="RPC handler must return a JSON-serializable object or dataclass",
                    http_status=500,
                )
        except ConnectError as err:
            self._send_connect_error(err)
            return
        except Exception:
            LOGGER.exception("Unhandled error in RPC %s/%s", service, method)
            self._send_connect_error(
                ConnectError(
                    code="internal",
                    message="internal plugin error",
                    http_status=500,
                )
            )
            return

        self._send_json(200, response_payload)


class PluginServer:
    """ConnectRPC JSON server hosting ``suyori.plugin.v1.PluginService`` and category RPCs.

    Built on ``http.server.ThreadingHTTPServer`` with zero external dependencies,
    ephemeral port ``0`` binding support, context-manager lifecycle, and clean shutdown.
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
        self._routes: dict[tuple[str, str], RpcHandler] = {}
        self._httpd: _ConnectHTTPServer | None = None
        self._thread: threading.Thread | None = None

        self._register_lifecycle_routes()

    def _register_lifecycle_routes(self) -> None:
        self.register_rpc(PLUGIN_SERVICE_FQN, "GetManifest", self._handle_get_manifest)
        self.register_rpc(PLUGIN_SERVICE_FQN, "HealthCheck", self._handle_health_check)
        self.register_rpc(PLUGIN_SERVICE_FQN, "ValidateConfig", self._handle_validate_config)
        self.register_rpc(
            PLUGIN_SERVICE_FQN,
            "GetRateLimitStatus",
            self._handle_get_rate_limit_status,
        )

    def _handle_get_manifest(self, _request: dict[str, Any]) -> dict[str, Any]:
        return {"manifest": to_proto_json(self._lifecycle.manifest())}

    def _handle_health_check(self, _request: dict[str, Any]) -> dict[str, Any]:
        report = self._lifecycle.health_check()
        checked_at = report.checked_at or utc_now_rfc3339()
        return {
            "state": report.state.value,
            "message": report.message,
            "checkedAt": checked_at,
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
        buckets = self._lifecycle.rate_limits()
        return {"buckets": [to_proto_json(bucket) for bucket in buckets]}

    def register_rpc(
        self,
        service: str,
        method: str,
        handler: RpcHandler,
    ) -> Self:
        """Register a ConnectRPC unary JSON handler for ``/<service>/<method>``."""
        svc = service.strip("/")
        mth = method.strip("/")
        if not svc or not mth:
            raise ValueError("service and method must be non-empty strings")
        if not callable(handler):
            raise TypeError("RPC handler must be callable")
        with self._lock:
            self._routes[(svc, mth)] = handler
        return self

    def register_service(
        self,
        service: str,
        handlers: Mapping[str, RpcHandler],
    ) -> Self:
        """Register multiple method handlers for a category service."""
        for method, handler in handlers.items():
            self.register_rpc(service, method, handler)
        return self

    def _lookup_route(self, service: str, method: str) -> RpcHandler | None:
        with self._lock:
            return self._routes.get((service, method))

    def bind(self) -> tuple[str, int]:
        """Bind the underlying TCP listening socket (resolving ephemeral port ``0``)."""
        with self._lock:
            if self._httpd is None:
                self._httpd = _ConnectHTTPServer(
                    (self._host, self._requested_port),
                    _ConnectRequestHandler,
                    self,
                )
            host, port = self._httpd.server_address[:2]
            return str(host), int(port)

    @property
    def address(self) -> tuple[str, int]:
        """Return the bound ``(host, port)`` tuple, binding first if necessary."""
        return self.bind()

    @property
    def host(self) -> str:
        """Return the bound host address."""
        return self.address[0]

    @property
    def port(self) -> int:
        """Return the bound TCP port."""
        return self.address[1]

    @property
    def base_url(self) -> str:
        """Return the HTTP base URL for the bound server."""
        host, port = self.address
        if ":" in host and not host.startswith("["):
            return f"http://[{host}]:{port}"
        return f"http://{host}:{port}"

    def start(self) -> Self:
        """Bind and start serving ConnectRPC requests in a background daemon thread."""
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
        """Bind and serve ConnectRPC requests synchronously in the current thread."""
        self.bind()
        assert self._httpd is not None
        try:
            self._httpd.serve_forever(poll_interval=0.2)
        except KeyboardInterrupt:
            pass
        finally:
            self.shutdown()

    def shutdown(self) -> None:
        """Stop serving requests, join any background thread, and close the listening socket."""
        with self._lock:
            httpd = self._httpd
            thread = self._thread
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
