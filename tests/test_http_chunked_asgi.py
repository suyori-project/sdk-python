"""Tests for binary application/proto ConnectRPC, chunked encoding, and ASGI 3.0."""

from __future__ import annotations

import asyncio
import http.client
import json
import unittest
from typing import Any

from suyori_sdk import (
    AnimeFormat,
    ConfigValidation,
    ConnectError,
    HealthReport,
    HealthState,
    ManifestBuilder,
    MediaDomain,
    OpsClient,
    PluginASGIApp,
    PluginCategory,
    PluginLifecycle,
    PluginManifest,
    PluginServer,
    RateLimitBucket,
    SuyoriClient,
    assert_plugin_conformance,
    connect_unary_proto,
    decode_proto_message,
    encode_proto_message,
)


class _ProtoDemoPlugin(PluginLifecycle):
    def __init__(self) -> None:
        self._manifest = (
            ManifestBuilder("proto-demo", "Proto Demo", "1.0.0", "MIT OR Apache-2.0")
            .category(PluginCategory.METADATA)
            .domain(MediaDomain.ANIME)
            .egress_host("api.example.invalid")
            .build()
        )

    def manifest(self) -> PluginManifest:
        return self._manifest

    def health_check(self) -> HealthReport:
        return HealthReport.healthy("ready").with_detail("transport", "connect")

    def validate_config(self, config: dict[str, Any]) -> ConfigValidation:
        if config.get("bad"):
            return ConfigValidation.invalid("bad config flag")
        return ConfigValidation.ok(warnings=["default rate limit"])

    def rate_limits(self) -> list[RateLimitBucket]:
        return [
            RateLimitBucket(
                bucket_name="default",
                limit=60,
                remaining=58,
                reset_at="2026-12-22T00:00:00Z",
            )
        ]


def _chunked_encode(chunks: list[bytes], *, extension: str = "", trailers: list[bytes] | None = None) -> bytes:
    out = bytearray()
    for ch in chunks:
        ext = f";{extension}" if extension else ""
        out += f"{len(ch):x}{ext}\r\n".encode("ascii") + ch + b"\r\n"
    out += b"0\r\n"
    for tr in trailers or []:
        out += tr + b"\r\n"
    out += b"\r\n"
    return bytes(out)


def _send_raw_post(host: str, port: int, path: str, headers: dict[str, str], raw_body: bytes) -> tuple[int, dict[str, str], bytes]:
    conn = http.client.HTTPConnection(host, port, timeout=5.0)
    try:
        conn.putrequest("POST", path, skip_accept_encoding=True)
        for k, v in headers.items():
            conn.putheader(k, v)
        conn.endheaders()
        conn.send(raw_body)
        resp = conn.getresponse()
        body = resp.read()
        resp_headers = {k.lower(): v for k, v in resp.getheaders()}
        return resp.status, resp_headers, body
    finally:
        conn.close()


class TestProtoWireAndChunkedServer(unittest.TestCase):
    def test_plugin_server_binary_proto_conformance_and_category_rpc(self) -> None:
        plugin = _ProtoDemoPlugin()
        with PluginServer(plugin, host="127.0.0.1", port=0) as server:
            server.register_rpc(
                "suyori.plugin.v1.MetadataPluginService",
                "GetMetadataCapabilities",
                lambda _req: {
                    "capabilities": {
                        "supportedDomains": [MediaDomain.ANIME.value],
                        "supportsSearch": True,
                    }
                },
            )
            server.register_rpc(
                "suyori.plugin.v1.MetadataPluginService",
                "GetMediaMetadata",
                lambda req: {
                    "metadata": {
                        "domain": MediaDomain.ANIME.value,
                        "externalIds": [req["externalId"]],
                        "animeFormat": AnimeFormat.TV.value,
                        "titles": [{"language": "en", "value": "Sample Anime"}],
                    }
                },
            )

            # Binary application/proto conformance (no HTTP 415!)
            report = assert_plugin_conformance(server.base_url, use_proto=True)
            self.assertEqual(report.manifest.id, "proto-demo")
            self.assertEqual(report.health.state, HealthState.HEALTHY)
            self.assertEqual(report.health.details, {"transport": "connect"})
            self.assertTrue(report.config_validation.valid)
            self.assertEqual(report.rate_limits[0].remaining, 58)
            self.assertIn(PluginCategory.METADATA, report.category_probes)
            self.assertTrue(report.category_probes[PluginCategory.METADATA]["capabilities"]["supportsSearch"])

            # Config validation with nested Struct over binary proto
            bad_report = assert_plugin_conformance(
                server.base_url, config={"bad": True, "nested": {"k": [1, True, None]}}, use_proto=True
            )
            self.assertFalse(bad_report.config_validation.valid)
            self.assertEqual(bad_report.config_validation.errors, ["bad config flag"])

            # Category RPC round-trip over application/proto
            meta = connect_unary_proto(
                server.base_url,
                "suyori.plugin.v1.MetadataPluginService",
                "GetMediaMetadata",
                {"externalId": {"provider": "example", "value": "42"}},
            )
            self.assertEqual(meta["metadata"]["animeFormat"], "ANIME_FORMAT_TV")
            self.assertEqual(meta["metadata"]["externalIds"][0]["value"], "42")

            # Raw binary response verifies Content-Type: application/proto
            req_bytes = encode_proto_message("suyori.plugin.v1.GetManifestRequest", {})
            status, headers, raw_resp = _send_raw_post(
                server.host,
                server.port,
                "/suyori.plugin.v1.PluginService/GetManifest",
                {"Content-Type": "application/proto", "Content-Length": str(len(req_bytes))},
                req_bytes,
            )
            self.assertEqual(status, 200)
            self.assertEqual(headers["content-type"], "application/proto")
            self.assertEqual(headers["connect-protocol-version"], "1")
            decoded = decode_proto_message("suyori.plugin.v1.GetManifestResponse", raw_resp)
            self.assertEqual(decoded["manifest"]["id"], "proto-demo")

            # Errors remain JSON even when request used application/proto
            status_err, err_headers, err_body = _send_raw_post(
                server.host,
                server.port,
                "/suyori.plugin.v1.PluginService/NoSuchMethod",
                {"Content-Type": "application/proto", "Content-Length": "0"},
                b"",
            )
            self.assertEqual(status_err, 404)
            self.assertEqual(err_headers["content-type"], "application/json")
            self.assertEqual(json.loads(err_body.decode("utf-8"))["code"], "unimplemented")

    def test_chunked_transfer_encoding_json_proto_and_413_overflow(self) -> None:
        plugin = _ProtoDemoPlugin()
        with PluginServer(plugin, host="127.0.0.1", port=0, max_request_bytes=128) as server:
            # 1. Chunked JSON with chunk extension and trailer
            json_body = json.dumps({"config": {"bad": True}}).encode("utf-8")
            chunked_json = _chunked_encode(
                [json_body[:10], json_body[10:]],
                extension="ext=1",
                trailers=[b"X-Trailer: ok"],
            )
            status, _h, resp = _send_raw_post(
                server.host,
                server.port,
                "/suyori.plugin.v1.PluginService/ValidateConfig",
                {"Content-Type": "application/json", "Transfer-Encoding": "chunked"},
                chunked_json,
            )
            self.assertEqual(status, 200)
            parsed = json.loads(resp.decode("utf-8"))
            self.assertFalse(parsed["valid"])
            self.assertEqual(parsed["errors"], ["bad config flag"])

            # 2. Chunked binary application/proto
            proto_body = encode_proto_message(
                "suyori.plugin.v1.ValidateConfigRequest", {"config": {"bad": True}}
            )
            chunked_proto = _chunked_encode([proto_body[:5], proto_body[5:]])
            status_p, headers_p, resp_p = _send_raw_post(
                server.host,
                server.port,
                "/suyori.plugin.v1.PluginService/ValidateConfig",
                {"Content-Type": "application/proto", "Transfer-Encoding": "chunked"},
                chunked_proto,
            )
            self.assertEqual(status_p, 200)
            self.assertEqual(headers_p["content-type"], "application/proto")
            decoded_p = decode_proto_message("suyori.plugin.v1.ValidateConfigResponse", resp_p)
            self.assertFalse(decoded_p.get("valid", False))
            self.assertEqual(decoded_p["errors"], ["bad config flag"])

            # 3. Chunked overflow returns HTTP 413 resource_exhausted
            oversized = _chunked_encode([b"a" * 80, b"b" * 80])
            status_413, _h413, body_413 = _send_raw_post(
                server.host,
                server.port,
                "/suyori.plugin.v1.PluginService/ValidateConfig",
                {"Content-Type": "application/json", "Transfer-Encoding": "chunked"},
                oversized,
            )
            self.assertEqual(status_413, 413)
            self.assertEqual(json.loads(body_413.decode("utf-8"))["code"], "resource_exhausted")

            # 4. Malformed chunk hex returns HTTP 400
            status_400, _h400, _b400 = _send_raw_post(
                server.host,
                server.port,
                "/suyori.plugin.v1.PluginService/ValidateConfig",
                {"Content-Type": "application/json", "Transfer-Encoding": "chunked"},
                b"zz\r\nhello\r\n0\r\n\r\n",
            )
            self.assertEqual(status_400, 400)

            # 5. Ambiguous Transfer-Encoding + Content-Length rejected with HTTP 400
            status_amb, _hamb, _bamb = _send_raw_post(
                server.host,
                server.port,
                "/suyori.plugin.v1.PluginService/GetManifest",
                {
                    "Content-Type": "application/json",
                    "Transfer-Encoding": "chunked",
                    "Content-Length": "2",
                },
                _chunked_encode([b"{}"]),
            )
            self.assertEqual(status_amb, 400)

            # 6. Unsupported Content-Encoding rejected with HTTP 415
            status_enc, _henc, _benc = _send_raw_post(
                server.host,
                server.port,
                "/suyori.plugin.v1.PluginService/GetManifest",
                {"Content-Type": "application/json", "Content-Encoding": "br", "Content-Length": "2"},
                b"{}",
            )
            self.assertEqual(status_enc, 415)

    def test_suyori_and_ops_clients_proto_mode_and_isolation(self) -> None:
        plugin = _ProtoDemoPlugin()
        with PluginServer(plugin, host="127.0.0.1", port=0) as server:
            server.register_rpc(
                "suyori.api.v1.AuthService",
                "ListAuthProviders",
                lambda _req: {"providers": [{"pluginId": "oidc", "displayName": "OIDC"}]},
            )
            server.register_rpc(
                "suyori.ops.v1.OpsService",
                "GetSystemOverview",
                lambda _req: {"contractVersion": "v1", "overallHealth": HealthState.HEALTHY.value},
            )
            api = SuyoriClient(server.base_url, use_proto=True)
            ops = OpsClient(server.base_url, use_proto=True)

            providers = api.auth.list_auth_providers()
            self.assertEqual(providers["providers"][0]["pluginId"], "oidc")
            with self.assertRaises(ConnectError) as ctx_api:
                api.call("OpsService", "GetSystemOverview", {})
            self.assertEqual(ctx_api.exception.code, "permission_denied")

            overview = ops.get_system_overview()
            self.assertEqual(overview["overallHealth"], "HEALTH_STATE_HEALTHY")
            with self.assertRaises(ConnectError) as ctx_ops:
                ops.call("SetEffectiveConfig", {})
            self.assertEqual(ctx_ops.exception.code, "permission_denied")


async def _run_asgi(
    app: PluginASGIApp,
    method: str,
    path: str,
    headers: list[tuple[bytes, bytes]],
    chunks: list[bytes],
) -> tuple[int, dict[str, str], bytes]:
    scope = {
        "type": "http",
        "method": method,
        "path": path,
        "headers": headers,
    }
    queue = list(chunks)

    async def receive() -> dict[str, Any]:
        if queue:
            chunk = queue.pop(0)
            return {"type": "http.request", "body": chunk, "more_body": bool(queue)}
        return {"type": "http.request", "body": b"", "more_body": False}

    captured: dict[str, Any] = {"status": 0, "headers": {}, "body": bytearray()}

    async def send(message: dict[str, Any]) -> None:
        if message["type"] == "http.response.start":
            captured["status"] = message["status"]
            captured["headers"] = {
                k.decode("latin-1").lower(): v.decode("latin-1")
                for k, v in message["headers"]
            }
        elif message["type"] == "http.response.body":
            captured["body"].extend(message.get("body", b""))

    await app(scope, receive, send)
    return int(captured["status"]), captured["headers"], bytes(captured["body"])


class TestPluginASGIApp(unittest.TestCase):
    def test_asgi_lifespan_proto_json_async_and_413(self) -> None:
        server = PluginServer(_ProtoDemoPlugin(), max_request_bytes=64)

        async def _async_meta(req: dict[str, Any]) -> dict[str, Any]:
            await asyncio.sleep(0)
            return {
                "metadata": {
                    "domain": MediaDomain.ANIME.value,
                    "externalIds": [req["externalId"]],
                }
            }

        server.register_rpc("suyori.plugin.v1.MetadataPluginService", "GetMediaMetadata", _async_meta)
        app = server.asgi_app
        self.assertIsInstance(app, PluginASGIApp)

        # Lifespan
        events = [{"type": "lifespan.startup"}, {"type": "lifespan.shutdown"}]
        sent: list[str] = []

        async def _ls() -> None:
            async def recv() -> dict[str, Any]:
                return events.pop(0)

            async def snd(msg: dict[str, Any]) -> None:
                sent.append(msg["type"])

            await app({"type": "lifespan"}, recv, snd)

        asyncio.run(_ls())
        self.assertEqual(sent, ["lifespan.startup.complete", "lifespan.shutdown.complete"])

        # Async binary proto RPC across multiple chunks
        req = encode_proto_message(
            "suyori.plugin.v1.GetMediaMetadataRequest",
            {"externalId": {"provider": "example", "value": "99"}},
        )
        status, headers, body = asyncio.run(
            _run_asgi(
                app,
                "POST",
                "/suyori.plugin.v1.MetadataPluginService/GetMediaMetadata",
                [(b"content-type", b"application/proto")],
                [req[:4], req[4:]],
            )
        )
        self.assertEqual(status, 200)
        self.assertEqual(headers["content-type"], "application/proto")
        decoded = decode_proto_message("suyori.plugin.v1.GetMediaMetadataResponse", body)
        self.assertEqual(decoded["metadata"]["externalIds"][0]["value"], "99")

        # Streaming overflow returns HTTP 413
        s413, _h413, b413 = asyncio.run(
            _run_asgi(
                app,
                "POST",
                "/suyori.plugin.v1.PluginService/ValidateConfig",
                [(b"content-type", b"application/json")],
                [b"x" * 40, b"y" * 40],
            )
        )
        self.assertEqual(s413, 413)
        self.assertEqual(json.loads(b413.decode("utf-8"))["code"], "resource_exhausted")

        # Non-POST returns HTTP 405
        s405, _h405, _b405 = asyncio.run(
            _run_asgi(app, "GET", "/suyori.plugin.v1.PluginService/GetManifest", [], [])
        )
        self.assertEqual(s405, 405)


if __name__ == "__main__":
    unittest.main()
