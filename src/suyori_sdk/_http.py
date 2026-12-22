"""Shared ConnectRPC HTTP/1.1 body decoding, chunked transfer, and dispatch helpers."""

from __future__ import annotations

import json
import logging
from collections.abc import Callable, Mapping
from io import BufferedIOBase
from typing import Any, BinaryIO

from ._serde import to_proto_json
from ._transport import ConnectError
from .proto_wire import ProtoDecodeError, decode_proto_message, encode_proto_message

LOGGER = logging.getLogger("suyori_sdk.plugin")

SUPPORTED_CONTENT_TYPES = frozenset({"application/json", "application/proto"})
_MAX_CHUNK_LINE_BYTES = 1024
_MAX_TRAILER_LINES = 64


def parse_content_type(header_value: str) -> str:
    """Return lowercased MIME media type stripped of parameters."""
    return header_value.split(";", 1)[0].strip().lower()


def validate_content_type(media_type: str) -> str:
    """Normalize and validate ConnectRPC unary request media type."""
    if not media_type:
        return "application/json"
    if media_type in SUPPORTED_CONTENT_TYPES:
        return media_type
    raise ConnectError(
        code="unimplemented",
        message=(
            f"unsupported content-type {media_type!r}; "
            "expected application/json or application/proto"
        ),
        http_status=415,
    )


def validate_content_encoding(header_value: str) -> None:
    """Reject unsupported Content-Encoding values explicitly."""
    encoding = header_value.strip().lower()
    if encoding and encoding != "identity":
        raise ConnectError(
            code="unimplemented",
            message=f"unsupported content-encoding {encoding!r}",
            http_status=415,
        )


def read_bounded_bytes(rfile: BufferedIOBase | BinaryIO, content_length: int, max_bytes: int) -> bytes:
    """Read exactly ``content_length`` bytes, rejecting negative or oversized bodies."""
    if content_length < 0:
        raise ConnectError(
            code="invalid_argument",
            message="negative Content-Length header",
            http_status=400,
        )
    if content_length > max_bytes:
        raise ConnectError(
            code="resource_exhausted",
            message="request body exceeds configured limit",
            http_status=413,
        )
    if content_length == 0:
        return b""
    data = rfile.read(content_length)
    if len(data) != content_length:
        raise ConnectError(
            code="invalid_argument",
            message="incomplete request body",
            http_status=400,
        )
    return data


def read_chunked_body(rfile: BufferedIOBase | BinaryIO, max_bytes: int) -> bytes:
    """Decode an HTTP/1.1 ``Transfer-Encoding: chunked`` body with strict size bounds."""
    out = bytearray()
    while True:
        size_line = rfile.readline(_MAX_CHUNK_LINE_BYTES + 1)
        if not size_line or len(size_line) > _MAX_CHUNK_LINE_BYTES:
            raise ConnectError(
                code="invalid_argument",
                message="malformed or oversized chunk size line",
                http_status=400,
            )
        if not size_line.endswith(b"\r\n"):
            raise ConnectError(
                code="invalid_argument",
                message="chunk size line missing CRLF terminator",
                http_status=400,
            )
        size_token = size_line[:-2].split(b";", 1)[0].strip()
        if not size_token:
            raise ConnectError(
                code="invalid_argument",
                message="empty chunk size",
                http_status=400,
            )
        try:
            chunk_size = int(size_token, 16)
        except ValueError:
            raise ConnectError(
                code="invalid_argument",
                message="invalid hexadecimal chunk size",
                http_status=400,
            ) from None
        if chunk_size < 0:
            raise ConnectError(
                code="invalid_argument",
                message="negative chunk size",
                http_status=400,
            )
        if chunk_size == 0:
            break
        if len(out) + chunk_size > max_bytes:
            raise ConnectError(
                code="resource_exhausted",
                message="request body exceeds configured limit",
                http_status=413,
            )
        chunk = rfile.read(chunk_size)
        if len(chunk) != chunk_size:
            raise ConnectError(
                code="invalid_argument",
                message="truncated chunk payload",
                http_status=400,
            )
        crlf = rfile.read(2)
        if crlf != b"\r\n":
            raise ConnectError(
                code="invalid_argument",
                message="chunk payload missing CRLF terminator",
                http_status=400,
            )
        out.extend(chunk)

    for _ in range(_MAX_TRAILER_LINES + 1):
        trailer = rfile.readline(_MAX_CHUNK_LINE_BYTES + 1)
        if trailer in (b"\r\n", b"\n", b""):
            return bytes(out)
        if len(trailer) > _MAX_CHUNK_LINE_BYTES:
            raise ConnectError(
                code="invalid_argument",
                message="oversized chunk trailer line",
                http_status=400,
            )
    raise ConnectError(
        code="invalid_argument",
        message="too many chunk trailer lines",
        http_status=400,
    )


def decode_connect_request_body(
    media_type: str,
    body_bytes: bytes,
    request_type: str | None,
) -> dict[str, Any]:
    """Decode a ConnectRPC unary request body (JSON or binary Protobuf)."""
    if media_type == "application/proto":
        if not request_type:
            raise ConnectError(
                code="unimplemented",
                message="binary application/proto requires a known request message descriptor",
                http_status=415,
            )
        try:
            return decode_proto_message(request_type, body_bytes)
        except (ProtoDecodeError, KeyError, ValueError) as exc:
            raise ConnectError(
                code="invalid_argument",
                message=f"invalid protobuf request body: {exc}",
                http_status=400,
            ) from None

    if not body_bytes.strip():
        return {}
    try:
        parsed = json.loads(body_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ConnectError(
            code="invalid_argument",
            message="invalid JSON request body",
            http_status=400,
        ) from None
    if not isinstance(parsed, dict):
        raise ConnectError(
            code="invalid_argument",
            message="ConnectRPC JSON request body must be a JSON object",
            http_status=400,
        )
    return parsed


def encode_connect_response_body(
    media_type: str,
    payload: Mapping[str, Any],
    response_type: str | None,
) -> tuple[str, bytes]:
    """Encode a ConnectRPC unary response payload matching request media type."""
    if media_type == "application/proto":
        if not response_type:
            raise ConnectError(
                code="unimplemented",
                message="binary application/proto requires a known response message descriptor",
                http_status=415,
            )
        try:
            return "application/proto", encode_proto_message(response_type, payload)
        except (KeyError, ValueError, TypeError) as exc:
            LOGGER.exception("Failed to encode protobuf response for %s", response_type)
            raise ConnectError(
                code="internal",
                message=f"failed to encode protobuf response: {exc}",
                http_status=500,
            ) from None
    return "application/json", json.dumps(payload, separators=(",", ":")).encode("utf-8")


def encode_connect_error(error: ConnectError) -> tuple[int, str, bytes]:
    """Encode a ConnectRPC unary error (always JSON per Connect protocol spec)."""
    raw = json.dumps(error.to_wire_dict(), separators=(",", ":")).encode("utf-8")
    return error.http_status, "application/json", raw


def normalize_handler_result(result: Any) -> Mapping[str, Any]:
    """Convert an RPC handler return value into a ProtoJSON mapping."""
    response_payload = to_proto_json(result) if result is not None else {}
    if not isinstance(response_payload, Mapping):
        raise ConnectError(
            code="internal",
            message="RPC handler must return a JSON-serializable object or dataclass",
            http_status=500,
        )
    return response_payload


def invoke_route_sync(
    service: str,
    method: str,
    handler: Callable[[dict[str, Any]], Any],
    media_type: str,
    body_bytes: bytes,
    request_type: str | None,
    response_type: str | None,
) -> tuple[int, str, bytes]:
    """Decode request, invoke sync RPC handler, and encode response or Connect error."""
    try:
        request_obj = decode_connect_request_body(media_type, body_bytes, request_type)
        result = handler(request_obj)
        response_payload = normalize_handler_result(result)
        resp_ct, resp_body = encode_connect_response_body(
            media_type, response_payload, response_type
        )
        return 200, resp_ct, resp_body
    except ConnectError as err:
        return encode_connect_error(err)
    except Exception:
        LOGGER.exception("Unhandled error in RPC %s/%s", service, method)
        return encode_connect_error(
            ConnectError(code="internal", message="internal plugin error", http_status=500)
        )
