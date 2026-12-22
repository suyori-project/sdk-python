"""Zero-dependency ASGI 3.0 adapter for Suyori ConnectRPC plugins."""

from __future__ import annotations

import asyncio
import inspect
import logging
from collections.abc import Awaitable, Callable, Mapping
from typing import TYPE_CHECKING, Any

from ._http import (
    decode_connect_request_body,
    encode_connect_error,
    encode_connect_response_body,
    normalize_handler_result,
    parse_content_type,
    validate_content_encoding,
    validate_content_type,
)
from ._transport import ConnectError

if TYPE_CHECKING:
    from .plugin import PluginServer

LOGGER = logging.getLogger("suyori_sdk.asgi")

AsgiScope = Mapping[str, Any]
AsgiMessage = dict[str, Any]
AsgiReceive = Callable[[], Awaitable[AsgiMessage]]
AsgiSend = Callable[[AsgiMessage], Awaitable[None]]


async def _send_response(
    send: AsgiSend, status: int, content_type: str, body: bytes
) -> None:
    await send(
        {
            "type": "http.response.start",
            "status": status,
            "headers": [
                (b"content-type", content_type.encode("ascii")),
                (b"connect-protocol-version", b"1"),
                (b"content-length", str(len(body)).encode("ascii")),
            ],
        }
    )
    await send({"type": "http.response.body", "body": body, "more_body": False})


async def _read_bounded_asgi_body(receive: AsgiReceive, max_bytes: int) -> bytes:
    buf = bytearray()
    while True:
        message = await receive()
        msg_type = message.get("type")
        if msg_type == "http.disconnect":
            raise ConnectError(code="canceled", message="client disconnected", http_status=499)
        if msg_type != "http.request":
            continue
        chunk = bytes(message.get("body", b""))
        if len(buf) + len(chunk) > max_bytes:
            raise ConnectError(
                code="resource_exhausted",
                message="request body exceeds configured limit",
                http_status=413,
            )
        buf.extend(chunk)
        if not message.get("more_body", False):
            return bytes(buf)


def _header_map(scope: AsgiScope) -> dict[str, str]:
    result: dict[str, str] = {}
    for raw_k, raw_v in scope.get("headers", ()):
        key = raw_k.decode("latin-1").lower()
        val = raw_v.decode("latin-1")
        result[key] = val
    return result


class PluginASGIApp:
    """ASGI 3.0 callable wrapping a :class:`PluginServer` route registry.

    Supports both ``application/json`` and binary ``application/proto`` unary
    ConnectRPC requests, bounded streaming request reads (HTTP 413 on overflow),
    and async or sync RPC handlers.
    """

    def __init__(self, plugin_server: PluginServer) -> None:
        self._plugin_server = plugin_server

    async def __call__(
        self, scope: AsgiScope, receive: AsgiReceive, send: AsgiSend
    ) -> None:
        scope_type = scope.get("type")
        if scope_type == "lifespan":
            while True:
                msg = await receive()
                if msg.get("type") == "lifespan.startup":
                    await send({"type": "lifespan.startup.complete"})
                elif msg.get("type") == "lifespan.shutdown":
                    await send({"type": "lifespan.shutdown.complete"})
                    return
        if scope_type != "http":
            return

        method = str(scope.get("method", "")).upper()
        if method != "POST":
            status, ct, body = encode_connect_error(
                ConnectError(
                    code="unimplemented",
                    message="ConnectRPC unary endpoints require HTTP POST",
                    http_status=405,
                )
            )
            await _send_response(send, status, ct, body)
            return

        path = str(scope.get("path", "")).lstrip("/")
        parts = path.split("/")
        if len(parts) != 2 or not parts[0] or not parts[1]:
            status, ct, body = encode_connect_error(
                ConnectError(
                    code="unimplemented",
                    message=f"unknown ConnectRPC path: /{path}",
                    http_status=404,
                )
            )
            await _send_response(send, status, ct, body)
            return

        service, rpc_method = parts
        route = self._plugin_server._lookup_route_entry(service, rpc_method)
        if route is None:
            status, ct, body = encode_connect_error(
                ConnectError(
                    code="unimplemented",
                    message=f"unimplemented procedure: {service}/{rpc_method}",
                    http_status=404,
                )
            )
            await _send_response(send, status, ct, body)
            return

        headers = _header_map(scope)
        try:
            validate_content_encoding(headers.get("content-encoding", ""))
            media_type = validate_content_type(
                parse_content_type(headers.get("content-type", ""))
            )
            body_bytes = await _read_bounded_asgi_body(
                receive, self._plugin_server.max_request_bytes
            )
            request_obj = decode_connect_request_body(
                media_type, body_bytes, route.request_type
            )
            raw_result = route.handler(request_obj)
            if inspect.isawaitable(raw_result):
                result = await raw_result
            else:
                result = raw_result
            response_payload = normalize_handler_result(result)
            resp_ct, resp_body = encode_connect_response_body(
                media_type, response_payload, route.response_type
            )
            await _send_response(send, 200, resp_ct, resp_body)
        except ConnectError as err:
            status, ct, body = encode_connect_error(err)
            await _send_response(send, status, ct, body)
        except asyncio.CancelledError:
            raise
        except Exception:
            LOGGER.exception("Unhandled error in ASGI RPC %s/%s", service, rpc_method)
            status, ct, body = encode_connect_error(
                ConnectError(
                    code="internal", message="internal plugin error", http_status=500
                )
            )
            await _send_response(send, status, ct, body)
