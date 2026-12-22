"""Low-level ConnectRPC unary JSON and binary Protobuf HTTP transport helpers."""

from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.request
from collections.abc import Mapping, Sequence
from typing import Any, Final, NoReturn

from ._generated.descriptors import PROCEDURE_DESCRIPTORS
from ._serde import to_proto_json
from .proto_wire import ProtoDecodeError, decode_proto_message, encode_proto_message
from .secrets import SecretStr

CONNECT_ERROR_HTTP_STATUS: Final[dict[str, int]] = {
    "canceled": 499,
    "unknown": 500,
    "invalid_argument": 400,
    "deadline_exceeded": 504,
    "not_found": 404,
    "already_exists": 409,
    "permission_denied": 403,
    "resource_exhausted": 429,
    "failed_precondition": 400,
    "aborted": 409,
    "out_of_range": 400,
    "unimplemented": 404,
    "internal": 500,
    "unavailable": 503,
    "data_loss": 500,
    "unauthenticated": 401,
}

HTTP_STATUS_CONNECT_ERROR: Final[dict[int, str]] = {
    400: "invalid_argument",
    401: "unauthenticated",
    403: "permission_denied",
    404: "unimplemented",
    408: "deadline_exceeded",
    409: "aborted",
    413: "resource_exhausted",
    415: "unimplemented",
    429: "unavailable",
    499: "canceled",
    500: "internal",
    501: "unimplemented",
    502: "unavailable",
    503: "unavailable",
    504: "unavailable",
}


class ConnectError(Exception):
    """Error raised when a ConnectRPC unary invocation fails."""

    def __init__(
        self,
        code: str,
        message: str,
        http_status: int | None = None,
        details: Sequence[dict[str, Any]] | None = None,
    ) -> None:
        self.code = code
        self.message = message
        self.http_status = (
            http_status
            if http_status is not None
            else CONNECT_ERROR_HTTP_STATUS.get(code, 500)
        )
        self.details: list[dict[str, Any]] = list(details) if details else []
        super().__init__(f"{self.code} (HTTP {self.http_status}): {self.message}")

    def to_wire_dict(self) -> dict[str, Any]:
        """Serialize as a ConnectRPC unary JSON error body."""
        body: dict[str, Any] = {"code": self.code, "message": self.message}
        if self.details:
            body["details"] = self.details
        return body


def normalize_base_url(base_url: str) -> str:
    stripped = base_url.strip()
    if not stripped:
        raise ValueError("base_url must not be empty")
    return stripped.rstrip("/")


def normalize_token(token: str | SecretStr | None) -> SecretStr | None:
    if token is None:
        return None
    if isinstance(token, SecretStr):
        return token
    return SecretStr(token)


def _raise_from_http_error(err: urllib.error.HTTPError) -> NoReturn:
    raw_err = b""
    try:
        raw_err = err.read()
    except Exception:
        raw_err = b""
    finally:
        try:
            err.close()
        except Exception:
            pass
    text = raw_err.decode("utf-8", errors="replace").strip()
    default_code = HTTP_STATUS_CONNECT_ERROR.get(err.code, "unknown")
    if text:
        try:
            parsed_err = json.loads(text)
        except json.JSONDecodeError:
            raise ConnectError(
                code=default_code,
                message=f"HTTP {err.code}: {text[:200]}",
                http_status=err.code,
            ) from None
        if isinstance(parsed_err, dict):
            code = (
                parsed_err["code"]
                if isinstance(parsed_err.get("code"), str)
                else default_code
            )
            message = (
                parsed_err["message"]
                if isinstance(parsed_err.get("message"), str)
                else f"ConnectRPC request failed with HTTP {err.code}"
            )
            details = (
                parsed_err["details"]
                if isinstance(parsed_err.get("details"), list)
                else None
            )
            raise ConnectError(
                code=code, message=message, http_status=err.code, details=details
            ) from None
    raise ConnectError(
        code=default_code,
        message=f"ConnectRPC request failed with HTTP {err.code}",
        http_status=err.code,
    ) from None


def _execute_connect_post(
    base_url: str,
    service: str,
    method: str,
    body_bytes: bytes,
    content_type: str,
    *,
    access_token: str | SecretStr | None = None,
    timeout: float = 30.0,
    headers: Mapping[str, str] | None = None,
    ssl_context: ssl.SSLContext | None = None,
) -> tuple[int, str, bytes]:
    normalized_base = normalize_base_url(base_url)
    svc = service.strip("/")
    mth = method.strip("/")
    url = f"{normalized_base}/{svc}/{mth}"

    req_headers: dict[str, str] = {
        "Content-Type": content_type,
        "Accept": content_type,
        "Connect-Protocol-Version": "1",
    }
    if headers:
        for k, v in headers.items():
            req_headers[str(k)] = str(v)

    token = normalize_token(access_token)
    if token is not None and bool(token):
        req_headers["Authorization"] = f"Bearer {token.expose()}"

    request = urllib.request.Request(url, data=body_bytes, headers=req_headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=ssl_context) as resp:
            status = getattr(resp, "status", 200)
            resp_ct = str(resp.headers.get("Content-Type", "")).split(";", 1)[0].strip().lower()
            raw_bytes = resp.read()
            return status, resp_ct, raw_bytes
    except urllib.error.HTTPError as err:
        _raise_from_http_error(err)
    except urllib.error.URLError as err:
        raise ConnectError(
            code="unavailable",
            message=f"transport error calling {svc}/{mth}: {err.reason}",
            http_status=0,
        ) from None
    except TimeoutError:
        raise ConnectError(
            code="deadline_exceeded",
            message=f"request timed out calling {svc}/{mth}",
            http_status=504,
        ) from None


def connect_unary_json(
    base_url: str,
    service: str,
    method: str,
    payload: Any = None,
    *,
    access_token: str | SecretStr | None = None,
    timeout: float = 30.0,
    headers: Mapping[str, str] | None = None,
    ssl_context: ssl.SSLContext | None = None,
) -> dict[str, Any]:
    """Execute a ConnectRPC unary JSON POST request using the Python standard library."""
    encoded_payload = to_proto_json(payload) if payload is not None else {}
    if not isinstance(encoded_payload, Mapping):
        raise TypeError("ConnectRPC unary JSON payload must serialize to a JSON object")
    body_bytes = json.dumps(encoded_payload, separators=(",", ":")).encode("utf-8")

    status, _resp_ct, raw_bytes = _execute_connect_post(
        base_url,
        service,
        method,
        body_bytes,
        "application/json",
        access_token=access_token,
        timeout=timeout,
        headers=headers,
        ssl_context=ssl_context,
    )
    text = raw_bytes.decode("utf-8").strip()
    if not text:
        return {}
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ConnectError(
            code="internal",
            message=f"invalid JSON returned by {service}/{method}: {exc.msg}",
            http_status=status,
        ) from None
    if not isinstance(parsed, dict):
        raise ConnectError(
            code="internal",
            message=f"expected JSON object from {service}/{method}, got {type(parsed).__name__}",
            http_status=status,
        )
    return parsed


def connect_unary_proto(
    base_url: str,
    service: str,
    method: str,
    payload: Any = None,
    *,
    request_type: str | None = None,
    response_type: str | None = None,
    access_token: str | SecretStr | None = None,
    timeout: float = 30.0,
    headers: Mapping[str, str] | None = None,
    ssl_context: ssl.SSLContext | None = None,
) -> dict[str, Any]:
    """Execute a ConnectRPC unary binary ``application/proto`` POST request."""
    svc = service.strip("/")
    mth = method.strip("/")
    desc = PROCEDURE_DESCRIPTORS.get((svc, mth))
    req_fqn = request_type or (desc.request_type if desc else None)
    resp_fqn = response_type or (desc.response_type if desc else None)
    if not req_fqn or not resp_fqn:
        raise ValueError(f"missing Protobuf descriptors for {svc}/{mth}")

    body_bytes = encode_proto_message(req_fqn, payload if payload is not None else {})
    status, _resp_ct, raw_bytes = _execute_connect_post(
        base_url,
        svc,
        mth,
        body_bytes,
        "application/proto",
        access_token=access_token,
        timeout=timeout,
        headers=headers,
        ssl_context=ssl_context,
    )
    try:
        return decode_proto_message(resp_fqn, raw_bytes)
    except (ProtoDecodeError, KeyError, ValueError) as exc:
        raise ConnectError(
            code="internal",
            message=f"invalid protobuf returned by {svc}/{mth}: {exc}",
            http_status=status,
        ) from None
