"""Comprehensive test suite for suyori_sdk (compatible with unittest and pytest)."""

from __future__ import annotations

import base64
import hashlib
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from suyori_sdk import (
    CATEGORY_CONFORMANCE_PROBES,
    CONTRACT_VERSION,
    PROCEDURE_DESCRIPTORS,
    PUBLIC_API_SERVICES,
    READ_ONLY_OPS_METHODS,
    SERVICE_DESCRIPTORS,
    AnimeFormat,
    CanonicalRef,
    ClientCapabilities,
    ConfigValidation,
    ConflictPolicy,
    ConformanceError,
    ConnectError,
    DeliveryMode,
    ExternalId,
    FallbackDecision,
    FallbackTrace,
    HdrProfile,
    HealthReport,
    HealthState,
    LibraryEntry,
    ManifestBuilder,
    ManifestValidationError,
    MediaDomain,
    OpsClient,
    PageRequest,
    PlaybackFailureReason,
    PlaybackPreferences,
    PluginCategory,
    PluginLifecycle,
    PluginManifest,
    PluginServer,
    RateLimitBucket,
    SecretStr,
    StreamSelectionMode,
    SuyoriClient,
    WatchStatus,
    assert_plugin_conformance,
    compute_s256_challenge,
    connect_unary_json,
    from_proto_json,
    generate_pkce_pair,
    read_secret_file,
    to_proto_json,
)


class _DemoPlugin(PluginLifecycle):
    def __init__(self) -> None:
        self._manifest = (
            ManifestBuilder(
                "demo-metadata",
                "Demo Metadata Plugin",
                "1.2.3",
                "MIT OR Apache-2.0",
            )
            .category(PluginCategory.METADATA)
            .category(PluginCategory.CATALOG)
            .domain(MediaDomain.ANIME)
            .domain(MediaDomain.MOVIE)
            .egress_host("api.example.invalid")
            .supports_batching(True)
            .build()
        )

    def manifest(self) -> PluginManifest:
        return self._manifest

    def health_check(self) -> HealthReport:
        return HealthReport.healthy("upstream reachable").with_detail(
            "upstream_mode", "mock"
        )

    def validate_config(self, config: dict[str, Any]) -> ConfigValidation:
        if config.get("reject_me"):
            return ConfigValidation.invalid("reject_me must be false").with_warning(
                "deprecated test flag"
            )
        return ConfigValidation.ok(warnings=["using default timeout"])

    def rate_limits(self) -> list[RateLimitBucket]:
        return [
            RateLimitBucket(
                bucket_name="default",
                limit=90,
                remaining=87,
                reset_at="2026-12-18T00:00:00Z",
            )
        ]


class _BrokenPlugin(PluginLifecycle):
    def __init__(
        self,
        *,
        manifest: PluginManifest,
        health: HealthReport,
        rate_limits: list[RateLimitBucket] | None = None,
    ) -> None:
        self._manifest = manifest
        self._health = health
        self._rate_limits = rate_limits or []

    def manifest(self) -> PluginManifest:
        return self._manifest

    def health_check(self) -> HealthReport:
        return self._health

    def rate_limits(self) -> list[RateLimitBucket]:
        return self._rate_limits


class _MockConnectServer:
    """Loopback ConnectRPC JSON test double capturing requests and headers."""

    def __init__(
        self,
        handlers: dict[tuple[str, str], Any],
    ) -> None:
        self.handlers = handlers
        self.requests: list[dict[str, Any]] = []
        self._lock = threading.Lock()
        self._httpd: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> _MockConnectServer:
        parent = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, format: str, *args: Any) -> None:
                return

            def do_POST(self) -> None:
                path = urlsplit(self.path).path.lstrip("/")
                parts = path.split("/")
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length > 0 else b"{}"
                payload = json.loads(raw.decode("utf-8")) if raw.strip() else {}
                with parent._lock:
                    parent.requests.append(
                        {
                            "path": self.path,
                            "service": parts[0] if len(parts) == 2 else "",
                            "method": parts[1] if len(parts) == 2 else "",
                            "headers": {k.lower(): v for k, v in self.headers.items()},
                            "payload": payload,
                        }
                    )

                key = (parts[0], parts[1]) if len(parts) == 2 else ("", "")
                if key not in parent.handlers:
                    body = json.dumps(
                        {"code": "unimplemented", "message": f"unknown route {self.path}"}
                    ).encode("utf-8")
                    self.send_response(404)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.wfile.write(body)
                    return

                responder = parent.handlers[key]
                status = 200
                if callable(responder):
                    result = responder(payload, self.headers)
                    if isinstance(result, tuple):
                        status, resp_obj = result
                    else:
                        resp_obj = result
                else:
                    resp_obj = responder

                body = json.dumps(resp_obj).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Connect-Protocol-Version", "1")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(body)

        class Server(ThreadingHTTPServer):
            allow_reuse_address = True
            daemon_threads = True

        self._httpd = Server(("127.0.0.1", 0), Handler)
        self._thread = threading.Thread(
            target=self._httpd.serve_forever,
            kwargs={"poll_interval": 0.05},
            daemon=True,
        )
        self._thread.start()
        return self

    @property
    def base_url(self) -> str:
        assert self._httpd is not None
        host, port = self._httpd.server_address[:2]
        return f"http://{host}:{port}"

    def shutdown(self) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None
        if self._thread is not None:
            self._thread.join(timeout=5.0)
            self._thread = None

    def __enter__(self) -> _MockConnectServer:
        return self.start()

    def __exit__(self, _t: Any, _v: Any, _tb: Any) -> None:
        self.shutdown()


class TestContracts(unittest.TestCase):
    def test_contract_version_and_all_16_plugin_categories(self) -> None:
        self.assertEqual(CONTRACT_VERSION, "v1")
        non_unspecified = [
            c for c in PluginCategory if c is not PluginCategory.UNSPECIFIED
        ]
        self.assertEqual(len(non_unspecified), 16)
        self.assertEqual(PluginCategory.IDENTITY.value, "PLUGIN_CATEGORY_IDENTITY")
        self.assertEqual(
            PluginCategory.RELEASE_INTELLIGENCE.value,
            "PLUGIN_CATEGORY_RELEASE_INTELLIGENCE",
        )
        self.assertEqual(
            PluginCategory.IMPORT_EXPORT.value, "PLUGIN_CATEGORY_IMPORT_EXPORT"
        )
        self.assertEqual(AnimeFormat.ONA.value, "ANIME_FORMAT_ONA")
        self.assertEqual(WatchStatus.REWATCHING.value, "WATCH_STATUS_REWATCHING")
        self.assertEqual(
            DeliveryMode.LOSSLESS_REMUX.value, "DELIVERY_MODE_LOSSLESS_REMUX"
        )

    def test_proto_json_roundtrip_and_map_key_preservation(self) -> None:
        entry = LibraryEntry(
            profile_id="prof-1",
            media=CanonicalRef(
                canonical_id="0193f1a0-0000-7000-8000-000000000001",
                domain=MediaDomain.ANIME,
                external_ids=[
                    ExternalId(
                        provider="anilist",
                        domain=MediaDomain.ANIME,
                        value="154587",
                        confidence=1.0,
                        source_plugin_id="metadata-anilist",
                    )
                ],
            ),
            status=WatchStatus.WATCHING,
            progress_count=12,
            watched_episode_ids=["ep-1", "ep-2"],
            rewatch_count=1,
            score_normalized=90,
            updated_at="2026-12-17T23:00:00Z",
            notes="great soundtrack",
            is_private=False,
            custom_lists=["favorites"],
        )

        wire = to_proto_json(entry)
        self.assertEqual(wire["profileId"], "prof-1")
        self.assertEqual(wire["status"], "WATCH_STATUS_WATCHING")
        self.assertEqual(wire["media"]["domain"], "MEDIA_DOMAIN_ANIME")
        self.assertEqual(
            wire["media"]["externalIds"][0]["sourcePluginId"], "metadata-anilist"
        )
        self.assertNotIn("startedAt", wire)

        restored = from_proto_json(LibraryEntry, wire)
        self.assertEqual(restored, entry)

        # HealthReport details map keys must stay verbatim (not camelCased)
        health = HealthReport.healthy("ready", {"upstream_host": "api.example.invalid"})
        health.checked_at = "2026-12-17T23:00:00Z"
        health_wire = to_proto_json(health)
        self.assertEqual(
            health_wire["details"], {"upstream_host": "api.example.invalid"}
        )
        self.assertEqual(from_proto_json(HealthReport, health_wire), health)

    def test_from_proto_json_accepts_snake_case_numeric_enums_and_int64_strings(self) -> None:
        raw = {
            "trace_id": "trace-42",
            "selected_mode": 3,
            "selected_source_plugin_id": "source-http",
            "decisions": [
                {
                    "step": "candidate",
                    "candidate_id": "c-1",
                    "outcome": "selected",
                    "reason": "direct compatible",
                }
            ],
            "evaluated_at": "2026-12-17T23:10:00Z",
        }
        trace = from_proto_json(FallbackTrace, raw)
        self.assertEqual(trace.selected_mode, DeliveryMode.LOSSLESS_REMUX)
        self.assertEqual(len(trace.decisions), 1)
        self.assertEqual(trace.decisions[0], FallbackDecision("candidate", "c-1", "selected", "direct compatible"))

        bucket = from_proto_json(
            RateLimitBucket,
            {"bucketName": "api", "limit": "100", "remaining": "95"},
        )
        self.assertEqual(bucket.limit, 100)
        self.assertEqual(bucket.remaining, 95)

        dt_encoded = to_proto_json(
            {"at": datetime(2026, 12, 17, 23, 0, 0, tzinfo=UTC)}
        )
        self.assertEqual(dt_encoded["at"], "2026-12-17T23:00:00Z")

        with self.assertRaises(ValueError):
            from_proto_json(
                CanonicalRef, {"canonicalId": "m-1", "domain": "MEDIA_DOMAIN_UNKNOWN"}
            )

    def test_config_validation_invariant(self) -> None:
        v = ConfigValidation(errors=["missing endpoint"])
        self.assertFalse(v.valid)
        ok = ConfigValidation.ok().with_warning("optional field omitted")
        self.assertTrue(ok.valid)
        ok.with_error("bad port")
        self.assertFalse(ok.valid)


class TestSecrets(unittest.TestCase):
    def test_secret_str_redaction_and_equality(self) -> None:
        raw_value = "example-test-credential-value"
        secret = SecretStr(raw_value)

        self.assertEqual(repr(secret), "SecretStr([REDACTED])")
        self.assertEqual(str(secret), "[REDACTED]")
        self.assertEqual(f"token={secret}", "token=[REDACTED]")
        self.assertNotIn(raw_value, repr(secret))
        self.assertNotIn(raw_value, str(secret))
        self.assertEqual(secret.expose(), raw_value)
        self.assertEqual(len(secret), len(raw_value))
        self.assertTrue(bool(secret))

        self.assertEqual(secret, SecretStr(raw_value))
        self.assertNotEqual(secret, SecretStr("different-value"))
        self.assertNotEqual(secret, raw_value)
        with self.assertRaises(TypeError):
            hash(secret)

    def test_read_secret_file_supports_file_uri_and_local_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            secret_path = Path(tmpdir) / "api_token.txt"
            secret_path.write_text("  sample-file-secret-value\n\n", encoding="utf-8")

            loaded_uri = read_secret_file(secret_path.as_uri())
            self.assertIsInstance(loaded_uri, SecretStr)
            self.assertEqual(loaded_uri.expose(), "sample-file-secret-value")
            self.assertEqual(str(loaded_uri), "[REDACTED]")

            loaded_localhost = read_secret_file(f"file://localhost{secret_path}")
            self.assertEqual(loaded_localhost.expose(), "sample-file-secret-value")

            loaded_path = read_secret_file(str(secret_path))
            self.assertEqual(loaded_path, loaded_uri)

            empty_path = Path(tmpdir) / "empty.txt"
            empty_path.write_text("   \n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_secret_file(empty_path.as_uri())

            with self.assertRaises(ValueError):
                read_secret_file("file://remote.example.invalid/secret")

            with self.assertRaises(ValueError):
                read_secret_file("https://example.invalid/secret")

            with self.assertRaises(FileNotFoundError):
                read_secret_file(Path(tmpdir) / "nonexistent.txt")


class TestPkce(unittest.TestCase):
    def test_generate_pkce_pair_s256(self) -> None:
        pair1 = generate_pkce_pair()
        pair2 = generate_pkce_pair()

        self.assertEqual(pair1.method, "S256")
        self.assertNotEqual(pair1.code_verifier, pair2.code_verifier)
        self.assertGreaterEqual(len(pair1.code_verifier), 43)
        self.assertLessEqual(len(pair1.code_verifier), 128)
        self.assertNotIn("=", pair1.code_verifier)
        self.assertNotIn("=", pair1.code_challenge)

        expected = (
            base64.urlsafe_b64encode(
                hashlib.sha256(pair1.code_verifier.encode("ascii")).digest()
            )
            .rstrip(b"=")
            .decode("ascii")
        )
        self.assertEqual(pair1.code_challenge, expected)
        self.assertEqual(compute_s256_challenge(pair1.code_verifier), expected)

        wide_pair = generate_pkce_pair(num_bytes=96)
        self.assertEqual(len(wide_pair.code_verifier), 128)

        with self.assertRaises(ValueError):
            generate_pkce_pair(num_bytes=16)
        with self.assertRaises(ValueError):
            generate_pkce_pair(num_bytes=97)
        with self.assertRaises(ValueError):
            compute_s256_challenge("too-short")


class TestManifestBuilder(unittest.TestCase):
    def test_valid_manifest_build(self) -> None:
        manifest = (
            ManifestBuilder(
                "my_plugin-01",
                "My Plugin",
                "1.0.0-rc.1+build.7",
                "MIT OR Apache-2.0",
            )
            .category(PluginCategory.METADATA)
            .category(PluginCategory.METADATA)
            .domain(MediaDomain.ANIME)
            .domain(MediaDomain.ANIME)
            .egress_host("api.example.invalid")
            .supports_batching(True)
            .build()
        )
        self.assertEqual(manifest.contract_version, "v1")
        self.assertEqual(manifest.categories, [PluginCategory.METADATA])
        self.assertEqual(manifest.supported_domains, [MediaDomain.ANIME])
        self.assertEqual(manifest.egress_hosts_hint, ["api.example.invalid"])
        self.assertTrue(manifest.supports_batching)

    def test_manifest_validation_rejections(self) -> None:
        # Invalid identifiers
        for bad_id in ["a", "A-plugin", "1plugin", "bad.id", "bad id", "a" * 64]:
            with self.subTest(bad_id=bad_id):
                with self.assertRaises(ManifestValidationError):
                    (
                        ManifestBuilder(bad_id, "Name", "0.1.0", "MIT")
                        .category(PluginCategory.METADATA)
                        .build()
                    )

        # Empty name
        with self.assertRaises(ManifestValidationError):
            (
                ManifestBuilder("valid-id", "   ", "0.1.0", "MIT")
                .category(PluginCategory.METADATA)
                .build()
            )

        # Invalid SemVer
        for bad_ver in ["", "1.0", "v1.0.0", "01.0.0", "1.2.3.4"]:
            with self.subTest(bad_ver=bad_ver):
                with self.assertRaises(ManifestValidationError):
                    (
                        ManifestBuilder("valid-id", "Name", bad_ver, "MIT")
                        .category(PluginCategory.METADATA)
                        .build()
                    )

        # Empty SPDX license
        with self.assertRaises(ManifestValidationError):
            (
                ManifestBuilder("valid-id", "Name", "0.1.0", " ")
                .category(PluginCategory.METADATA)
                .build()
            )

        # Missing category
        with self.assertRaises(ManifestValidationError):
            ManifestBuilder("valid-id", "Name", "0.1.0", "MIT").build()

        # Unspecified category
        with self.assertRaises(ManifestValidationError):
            (
                ManifestBuilder("valid-id", "Name", "0.1.0", "MIT")
                .category(PluginCategory.UNSPECIFIED)
                .build()
            )

        # Unspecified domain
        with self.assertRaises(ManifestValidationError):
            (
                ManifestBuilder("valid-id", "Name", "0.1.0", "MIT")
                .category(PluginCategory.METADATA)
                .domain(MediaDomain.UNSPECIFIED)
                .build()
            )


class TestPluginServerAndConformance(unittest.TestCase):
    def test_live_plugin_server_conformance_and_custom_category_rpc(self) -> None:
        plugin = _DemoPlugin()
        with PluginServer(plugin, host="127.0.0.1", port=0) as server:
            self.assertGreater(server.port, 0)
            server.register_rpc(
                "suyori.plugin.v1.MetadataPluginService",
                "GetMetadataCapabilities",
                lambda _req: {
                    "capabilities": {
                        "supportedDomains": [MediaDomain.ANIME.value],
                        "supportedIdProviders": ["example"],
                        "supportsSearch": True,
                        "maxBatchSize": 25,
                    }
                },
            )
            server.register_rpc(
                "suyori.plugin.v1.CatalogPluginService",
                "ListCatalogDefinitions",
                lambda _req: {"catalogs": []},
            )
            server.register_rpc(
                "suyori.plugin.v1.MetadataPluginService",
                "GetMediaMetadata",
                lambda req: (
                    _raise_not_found()
                    if req.get("externalId", {}).get("value") == "missing"
                    else {
                        "metadata": {
                            "domain": MediaDomain.ANIME.value,
                            "animeFormat": AnimeFormat.TV.value,
                            "titles": [{"language": "en", "value": "Sample Title"}],
                        }
                    }
                ),
            )
            server.register_rpc(
                "suyori.plugin.v1.MetadataPluginService",
                "ExplodeInternal",
                lambda _req: (_ for _ in ()).throw(
                    RuntimeError("sensitive-internal-detail")
                ),
            )

            # Live conformance checks over loopback ConnectRPC JSON
            report = assert_plugin_conformance(server.base_url)
            self.assertEqual(report.manifest.id, "demo-metadata")
            self.assertEqual(report.manifest.contract_version, "v1")
            self.assertEqual(report.health.state, HealthState.HEALTHY)
            self.assertEqual(report.health.details, {"upstream_mode": "mock"})
            self.assertTrue(report.config_validation.valid)
            self.assertEqual(report.config_validation.warnings, ["using default timeout"])
            self.assertEqual(len(report.rate_limits), 1)
            self.assertEqual(report.rate_limits[0].bucket_name, "default")
            self.assertEqual(
                set(report.category_probes),
                {PluginCategory.METADATA, PluginCategory.CATALOG},
            )

            # Conformance with config returning validation errors (still contract-compliant)
            invalid_cfg_report = assert_plugin_conformance(
                server.base_url, config={"reject_me": True}
            )
            self.assertFalse(invalid_cfg_report.config_validation.valid)
            self.assertEqual(
                invalid_cfg_report.config_validation.errors, ["reject_me must be false"]
            )

            # Custom category RPC round-trip
            caps = connect_unary_json(
                server.base_url,
                "suyori.plugin.v1.MetadataPluginService",
                "GetMetadataCapabilities",
                {},
            )
            self.assertTrue(caps["capabilities"]["supportsSearch"])
            self.assertEqual(caps["capabilities"]["maxBatchSize"], 25)

            meta = connect_unary_json(
                server.base_url,
                "suyori.plugin.v1.MetadataPluginService",
                "GetMediaMetadata",
                {"externalId": {"provider": "example", "value": "101"}},
            )
            self.assertEqual(meta["metadata"]["animeFormat"], "ANIME_FORMAT_TV")

            # ConnectError propagation
            with self.assertRaises(ConnectError) as ctx:
                connect_unary_json(
                    server.base_url,
                    "suyori.plugin.v1.MetadataPluginService",
                    "GetMediaMetadata",
                    {"externalId": {"provider": "example", "value": "missing"}},
                )
            self.assertEqual(ctx.exception.code, "not_found")
            self.assertEqual(ctx.exception.http_status, 404)

            # Unhandled internal errors must never leak exception text
            with self.assertLogs("suyori_sdk.plugin", level="ERROR"):
                with self.assertRaises(ConnectError) as internal_ctx:
                    connect_unary_json(
                        server.base_url,
                        "suyori.plugin.v1.MetadataPluginService",
                        "ExplodeInternal",
                        {},
                    )
            self.assertEqual(internal_ctx.exception.code, "internal")
            self.assertEqual(internal_ctx.exception.http_status, 500)
            self.assertNotIn("sensitive-internal-detail", internal_ctx.exception.message)

            # Unknown RPC returns unimplemented (404)
            with self.assertRaises(ConnectError) as unk_ctx:
                connect_unary_json(
                    server.base_url,
                    "suyori.plugin.v1.MetadataPluginService",
                    "NoSuchMethod",
                    {},
                )
            self.assertEqual(unk_ctx.exception.code, "unimplemented")
            self.assertEqual(unk_ctx.exception.http_status, 404)

            # Non-POST method returns HTTP 405
            get_req = urllib.request.Request(
                f"{server.base_url}/suyori.plugin.v1.PluginService/GetManifest",
                method="GET",
            )
            with self.assertRaises(urllib.error.HTTPError) as get_ctx:
                urllib.request.urlopen(get_req, timeout=5.0)
            self.assertEqual(get_ctx.exception.code, 405)
            get_ctx.exception.close()

            # Invalid JSON body returns HTTP 400 invalid_argument
            bad_json_req = urllib.request.Request(
                f"{server.base_url}/suyori.plugin.v1.PluginService/ValidateConfig",
                data=b"{not-valid-json",
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with self.assertRaises(urllib.error.HTTPError) as bad_json_ctx:
                urllib.request.urlopen(bad_json_req, timeout=5.0)
            self.assertEqual(bad_json_ctx.exception.code, 400)
            bad_json_body = json.loads(bad_json_ctx.exception.read().decode("utf-8"))
            bad_json_ctx.exception.close()
            self.assertEqual(bad_json_body["code"], "invalid_argument")

            # Unsupported Content-Type returns HTTP 415
            bad_ct_req = urllib.request.Request(
                f"{server.base_url}/suyori.plugin.v1.PluginService/GetManifest",
                data=b"{}",
                headers={"Content-Type": "text/plain"},
                method="POST",
            )
            with self.assertRaises(urllib.error.HTTPError) as bad_ct_ctx:
                urllib.request.urlopen(bad_ct_req, timeout=5.0)
            self.assertEqual(bad_ct_ctx.exception.code, 415)
            bad_ct_ctx.exception.close()

        # Shutdown must be idempotent
        server.shutdown()

    def test_conformance_catches_contract_violations(self) -> None:
        valid_manifest = (
            ManifestBuilder("broken-plugin", "Broken", "0.1.0", "MIT")
            .category(PluginCategory.METADATA)
            .build()
        )

        # 1. HEALTH_STATE_UNSPECIFIED
        bad_health = _BrokenPlugin(
            manifest=valid_manifest,
            health=HealthReport(state=HealthState.UNSPECIFIED, message="bad"),
        )
        with PluginServer(bad_health, host="127.0.0.1", port=0) as srv:
            with self.assertRaises(ConformanceError):
                assert_plugin_conformance(srv.base_url)

        # 2. Wrong contract_version
        wrong_ver = PluginManifest(
            id="broken-plugin",
            name="Broken",
            version="0.1.0",
            contract_version="v2",
            license_spdx="MIT",
            categories=[PluginCategory.METADATA],
        )
        with PluginServer(
            _BrokenPlugin(manifest=wrong_ver, health=HealthReport.healthy()),
            host="127.0.0.1",
            port=0,
        ) as srv:
            with self.assertRaises(ConformanceError):
                assert_plugin_conformance(srv.base_url)

        # 3. Remaining > limit in rate-limit bucket
        bad_bucket = _BrokenPlugin(
            manifest=valid_manifest,
            health=HealthReport.healthy(),
            rate_limits=[RateLimitBucket(bucket_name="api", limit=10, remaining=20)],
        )
        with PluginServer(bad_bucket, host="127.0.0.1", port=0) as srv:
            with self.assertRaises(ConformanceError):
                assert_plugin_conformance(srv.base_url)

        # 4. Contradictory ValidateConfig (valid=true with non-empty errors)
        bad_validate_handlers: dict[tuple[str, str], Any] = {
            ("suyori.plugin.v1.PluginService", "GetManifest"): {
                "manifest": to_proto_json(valid_manifest)
            },
            ("suyori.plugin.v1.PluginService", "HealthCheck"): {
                "state": "HEALTH_STATE_HEALTHY",
                "message": "ok",
                "checkedAt": "2026-12-17T23:00:00Z",
            },
            ("suyori.plugin.v1.PluginService", "ValidateConfig"): {
                "valid": True,
                "errors": ["contradictory error"],
            },
            ("suyori.plugin.v1.PluginService", "GetRateLimitStatus"): {"buckets": []},
        }
        with _MockConnectServer(bad_validate_handlers) as srv:
            with self.assertRaises(ConformanceError):
                assert_plugin_conformance(srv.base_url)

        # 5. Missing declared category capability RPC fails conformance
        sub_manifest = (
            ManifestBuilder("sub-plugin", "Subtitles", "1.0.0", "MIT")
            .category(PluginCategory.SUBTITLES)
            .build()
        )
        with PluginServer(
            _BrokenPlugin(manifest=sub_manifest, health=HealthReport.healthy()),
            host="127.0.0.1",
            port=0,
        ) as srv:
            with self.assertRaises(ConformanceError):
                assert_plugin_conformance(srv.base_url)
            # Missing 'capabilities' object in response also fails conformance
            srv.register_rpc(
                "suyori.plugin.v1.SubtitlesPluginService",
                "GetSubtitleCapabilities",
                lambda _req: {},
            )
            with self.assertRaises(ConformanceError):
                assert_plugin_conformance(srv.base_url)

    def test_conformance_probes_all_16_declared_categories_json_and_proto(self) -> None:
        all_categories = [c for c in PluginCategory if c is not PluginCategory.UNSPECIFIED]
        self.assertEqual(len(all_categories), 16)
        self.assertEqual(set(CATEGORY_CONFORMANCE_PROBES), set(all_categories))
        for svc, method in CATEGORY_CONFORMANCE_PROBES.values():
            self.assertIn((svc, method), PROCEDURE_DESCRIPTORS)

        builder = ManifestBuilder("all-cats", "All Categories", "1.0.0", "MIT OR Apache-2.0")
        for cat in all_categories:
            builder.category(cat)
        full_manifest = builder.domain(MediaDomain.ANIME).build()

        plugin = _BrokenPlugin(manifest=full_manifest, health=HealthReport.healthy())
        with PluginServer(plugin, host="127.0.0.1", port=0) as srv:
            for cat, (svc, method) in CATEGORY_CONFORMANCE_PROBES.items():
                if cat is PluginCategory.CATALOG:
                    srv.register_rpc(svc, method, lambda _req: {"catalogs": []})
                elif cat is PluginCategory.SUBTITLES:
                    srv.register_rpc(
                        svc,
                        method,
                        lambda _req: {
                            "capabilities": {
                                "supportedDomains": [MediaDomain.ANIME.value],
                                "supportedFormats": ["ass", "srt"],
                                "supportsFileHashSearch": True,
                            }
                        },
                    )
                elif cat is PluginCategory.PLAYBACK_ENRICHMENT:
                    srv.register_rpc(
                        svc,
                        method,
                        lambda _req: {
                            "capabilities": {
                                "supportedDomains": [MediaDomain.ANIME.value],
                                "supportsSegments": True,
                                "supportsChapters": True,
                                "supportsTrickplay": True,
                            }
                        },
                    )
                else:
                    srv.register_rpc(svc, method, lambda _req: {"capabilities": {}})

            for use_proto in (False, True):
                with self.subTest(use_proto=use_proto):
                    report = assert_plugin_conformance(srv.base_url, use_proto=use_proto)
                    self.assertEqual(set(report.category_probes), set(all_categories))
                    self.assertTrue(
                        report.category_probes[PluginCategory.SUBTITLES]["capabilities"][
                            "supportsFileHashSearch"
                        ]
                    )
                    self.assertTrue(
                        report.category_probes[PluginCategory.PLAYBACK_ENRICHMENT]["capabilities"][
                            "supportsTrickplay"
                        ]
                    )

    def test_register_service_and_json_string_deserialization(self) -> None:
        plugin = _DemoPlugin()
        with PluginServer(plugin, host="127.0.0.1", port=0) as server:
            server.register_service(
                "suyori.plugin.v1.CatalogPluginService",
                {
                    "ListCatalogDefinitions": lambda _req: {
                        "catalogs": [
                            {
                                "catalogId": "trending-anime",
                                "title": "Trending Anime",
                                "domain": MediaDomain.ANIME.value,
                            }
                        ]
                    }
                },
            )
            resp = connect_unary_json(
                server.base_url,
                "suyori.plugin.v1.CatalogPluginService",
                "ListCatalogDefinitions",
                {},
            )
            self.assertEqual(resp["catalogs"][0]["catalogId"], "trending-anime")

        parsed = from_proto_json(
            CanonicalRef,
            json.dumps({"canonicalId": "c-1", "domain": "MEDIA_DOMAIN_MOVIE"}),
        )
        self.assertEqual(parsed.domain, MediaDomain.MOVIE)


def _raise_not_found() -> Any:
    raise ConnectError("not_found", "media entry not found", http_status=404)


class TestSuyoriClientAndOpsClient(unittest.TestCase):
    def test_public_api_client_covers_all_7_services_and_enforces_boundary(self) -> None:
        self.assertEqual(len(PUBLIC_API_SERVICES), 7)

        handlers: dict[tuple[str, str], Any] = {
            ("suyori.api.v1.AuthService", "ListAuthProviders"): {
                "providers": [
                    {
                        "pluginId": "identity-oidc",
                        "displayName": "OIDC",
                        "supportsOidcPkce": True,
                        "supportsDeviceFlow": True,
                    }
                ]
            },
            ("suyori.api.v1.AuthService", "BeginLogin"): {
                "authorizationUrl": "https://idp.example.invalid/auth",
                "state": "state-1",
            },
            ("suyori.api.v1.AuthService", "FinishLogin"): {
                "tokens": {"accessToken": "tok-1"},
                "user": {"userId": "u-1", "username": "alice", "displayName": "Alice"},
            },
            ("suyori.api.v1.AuthService", "BeginDeviceLogin"): {
                "deviceCode": "dev-1",
                "userCode": "ABCD-1234",
                "verificationUri": "https://idp.example.invalid/device",
            },
            ("suyori.api.v1.AuthService", "PollDeviceLogin"): {"pending": True},
            ("suyori.api.v1.AuthService", "RefreshSession"): {
                "tokens": {"accessToken": "tok-2", "refreshToken": "ref-2"},
                "user": {"userId": "u-1", "username": "alice"},
            },
            ("suyori.api.v1.AuthService", "Logout"): {},
            ("suyori.api.v1.AuthService", "GetCurrentUser"): {
                "user": {"userId": "u-1", "username": "alice", "displayName": "Alice"}
            },
            ("suyori.api.v1.ProfileService", "ListProfiles"): {
                "profiles": [{"profileId": "p-1", "userId": "u-1", "name": "Main"}]
            },
            ("suyori.api.v1.ProfileService", "CreateProfile"): {
                "profile": {"profileId": "p-2", "userId": "u-1", "name": "Guest"}
            },
            ("suyori.api.v1.ProfileService", "UpdateProfile"): {
                "profile": {"profileId": "p-2", "userId": "u-1", "name": "Kids", "isDefault": True}
            },
            ("suyori.api.v1.ProfileService", "DeleteProfile"): {},
            ("suyori.api.v1.ProfileService", "UpdatePlaybackPreferences"): {
                "profile": {"profileId": "p-1", "userId": "u-1", "name": "Main"}
            },
            ("suyori.api.v1.ProfileService", "StartProfileTrackerOAuth"): {
                "authorizationUrl": "https://tracker.example.invalid/oauth",
                "state": "st-2",
            },
            ("suyori.api.v1.ProfileService", "CompleteProfileTrackerOAuth"): {
                "link": {"pluginId": "library-anilist", "accountHandle": "alice"}
            },
            ("suyori.api.v1.ProfileService", "UnlinkProfileTracker"): {},
            ("suyori.api.v1.LibraryService", "GetLibraryEntry"): {
                "entry": {
                    "profileId": "p-1",
                    "media": {"canonicalId": "m-1", "domain": "MEDIA_DOMAIN_ANIME"},
                    "status": "WATCH_STATUS_WATCHING",
                    "progressCount": 5,
                }
            },
            ("suyori.api.v1.LibraryService", "ListLibraryEntries"): {
                "entries": [],
                "page": {"nextPageToken": ""},
            },
            ("suyori.api.v1.LibraryService", "UpdateLibraryEntry"): {
                "entry": {
                    "profileId": "p-1",
                    "status": "WATCH_STATUS_COMPLETED",
                    "progressCount": 12,
                }
            },
            ("suyori.api.v1.LibraryService", "DeleteLibraryEntry"): {"deleted": True},
            ("suyori.api.v1.LibraryService", "MarkEpisodeWatched"): {
                "entry": {"profileId": "p-1", "progressCount": 6}
            },
            ("suyori.api.v1.LibraryService", "ListSyncConflicts"): {
                "conflicts": [{"conflictId": "conf-1", "profileId": "p-1", "fieldName": "status"}],
                "page": {"nextPageToken": ""},
            },
            ("suyori.api.v1.LibraryService", "ResolveSyncConflict"): {
                "entry": {"profileId": "p-1", "status": "WATCH_STATUS_WATCHING"}
            },
            ("suyori.api.v1.LibraryService", "TriggerLibrarySync"): {
                "importedEntries": 1,
                "updatedEntries": 2,
                "pushedEntries": 1,
                "syncedAt": "2026-12-22T00:00:00Z",
            },
            ("suyori.api.v1.MediaService", "GetAiringSchedule"): {
                "entries": [],
                "page": {"nextPageToken": ""},
            },
            ("suyori.api.v1.MediaService", "GetMedia"): {
                "media": {"ref": {"canonicalId": "m-1", "domain": "MEDIA_DOMAIN_ANIME"}},
                "episodes": [],
            },
            ("suyori.api.v1.MediaService", "SearchMedia"): {
                "items": [],
                "page": {"nextPageToken": ""},
            },
            ("suyori.api.v1.ViewService", "GetLayout"): {
                "shelves": [],
                "profileCustomizationAllowed": True,
            },
            ("suyori.api.v1.ViewService", "EvaluateSmartView"): {
                "viewId": "continue-watching",
                "title": "Continue Watching",
                "items": [],
            },
            ("suyori.api.v1.PlaybackService", "ListPlaybackOptions"): {
                "options": [{"optionId": "opt-1", "releaseTitle": "Sample 1080p"}]
            },
            ("suyori.api.v1.PlaybackService", "ReportPlaybackFailure"): {
                "playback": {"selectedOptionId": "opt-2"}
            },
            ("suyori.api.v1.PlaybackService", "ResolvePlayback"): {
                "primaryStream": {
                    "sessionId": "s-1",
                    "deliveryMode": "DELIVERY_MODE_DIRECT_STREAM",
                    "streamUrl": "https://stream.example.invalid/video.mkv",
                },
                "trace": {
                    "traceId": "tr-1",
                    "selectedMode": "DELIVERY_MODE_DIRECT_STREAM",
                    "selectedSourcePluginId": "source-http",
                    "evaluatedAt": "2026-12-17T23:30:00Z",
                },
            },
            ("suyori.api.v1.PlaybackService", "ReportPlaybackProgress"): {
                "autoMarkedWatched": True
            },
            ("suyori.api.v1.PlaybackService", "FetchSubtitle"): {
                "format": "ass",
                "contentType": "text/x-ssa",
                "payload": base64.b64encode(b"[Script Info]").decode("ascii"),
            },
            ("suyori.api.v1.PlaybackService", "StopPlaybackSession"): {"released": True},
            ("suyori.api.v1.WatchTogetherService", "GetServerTime"): {
                "serverTime": "2026-12-22T00:00:00Z"
            },
            ("suyori.api.v1.WatchTogetherService", "CreateWatchTogetherRoom"): {
                "room": {"roomId": "room-1", "hostProfileId": "p-1", "revision": "1"}
            },
            ("suyori.api.v1.WatchTogetherService", "JoinWatchTogetherRoom"): {
                "room": {"roomId": "room-1", "hostProfileId": "p-1", "revision": "2"}
            },
            ("suyori.api.v1.WatchTogetherService", "SyncWatchTogetherState"): {
                "room": {"roomId": "room-1", "playing": True, "revision": "3"}
            },
            ("suyori.api.v1.WatchTogetherService", "LeaveWatchTogetherRoom"): {},
        }

        with _MockConnectServer(handlers) as srv:
            token = SecretStr("bearer-demo-token")
            client = SuyoriClient(srv.base_url, access_token=token)
            self.assertNotIn("bearer-demo-token", repr(client))

            # 1. AuthService
            providers = client.auth.list_auth_providers()
            self.assertEqual(providers["providers"][0]["pluginId"], "identity-oidc")
            pkce = generate_pkce_pair()
            login = client.auth.begin_login(
                "identity-oidc", "http://127.0.0.1/cb", pkce.code_challenge
            )
            self.assertEqual(login["state"], "state-1")
            finished = client.auth.finish_login(
                "identity-oidc", "code-1", "state-1", "http://127.0.0.1/cb", pkce.code_verifier
            )
            self.assertEqual(finished["user"]["username"], "alice")
            dev = client.auth.begin_device_login("identity-oidc")
            self.assertEqual(dev["userCode"], "ABCD-1234")
            poll = client.auth.poll_device_login("identity-oidc", "dev-1")
            self.assertTrue(poll["pending"])
            refreshed = client.auth.refresh_session(SecretStr("ref-1"))
            self.assertEqual(refreshed["tokens"]["accessToken"], "tok-2")
            self.assertEqual(client.auth.get_current_user()["user"]["username"], "alice")
            self.assertEqual(client.auth.logout(), {})

            # 2. ProfileService
            self.assertEqual(len(client.profile.list_profiles()["profiles"]), 1)
            self.assertEqual(client.profile.create_profile("Guest")["profile"]["name"], "Guest")
            updated_prof = client.profile.update_profile(
                "p-2",
                name="Kids",
                make_default=True,
                playback_preferences=PlaybackPreferences(
                    auto_skip_intro=True,
                    stream_selection_mode=StreamSelectionMode.ALWAYS_CHOOSE,
                ),
                default_domain=MediaDomain.ANIME,
            )
            self.assertEqual(updated_prof["profile"]["name"], "Kids")
            self.assertEqual(client.profile.delete_profile("p-2"), {})
            client.profile.update_playback_preferences("p-1", {"autoSkipIntro": True})
            client.profile.start_profile_tracker_oauth("p-1", "library-anilist", "http://127.0.0.1/cb")
            client.profile.complete_profile_tracker_oauth(
                "p-1", "library-anilist", "c", "st-2", "http://127.0.0.1/cb"
            )
            client.profile.unlink_profile_tracker("p-1", "library-anilist")

            # 3. LibraryService
            entry_resp = client.library.get_library_entry("p-1", "m-1")
            entry = from_proto_json(LibraryEntry, entry_resp["entry"])
            self.assertEqual(entry.status, WatchStatus.WATCHING)
            self.assertEqual(entry.progress_count, 5)
            client.library.list_library_entries(
                "p-1",
                domain=MediaDomain.ANIME,
                statuses=[WatchStatus.WATCHING],
                page=PageRequest(page_size=25),
            )
            client.library.update_library_entry(
                "p-1",
                "m-1",
                status=WatchStatus.COMPLETED,
                score_normalized=95,
                idempotency_key="idem-1",
                update_mask=["status", "score_normalized"],
            )
            self.assertTrue(client.library.delete_library_entry("p-1", "m-1")["deleted"])
            client.library.mark_episode_watched(
                "p-1", "m-1", "ep-6", True, position_seconds=1320.0, duration_seconds=1420.0
            )
            conflicts = client.library.list_sync_conflicts("p-1", page=PageRequest(page_size=10))
            self.assertEqual(conflicts["conflicts"][0]["conflictId"], "conf-1")
            client.library.resolve_sync_conflict(
                "conf-1", ConflictPolicy.NON_REGRESSIVE_MERGE, profile_id="p-1"
            )
            with self.assertRaises(ValueError):
                client.library.resolve_sync_conflict(
                    "conf-1", ConflictPolicy.NON_REGRESSIVE_MERGE, profile_id="  "
                )
            sync_resp = client.library.trigger_library_sync(
                "p-1", plugin_id="library-anilist", pull_remote=True, push_local=False
            )
            self.assertEqual(sync_resp["updatedEntries"], 2)

            # 4. MediaService
            client.media.get_airing_schedule(
                "2026-12-20T00:00:00Z",
                datetime(2026, 12, 27, 0, 0, 0, tzinfo=UTC),
                domain=MediaDomain.ANIME,
                profile_id="p-1",
                page=PageRequest(page_size=20),
            )
            client.media.get_media("p-1", "m-1")
            client.media.search_media(
                "p-1", "frieren", domain=MediaDomain.ANIME, page=PageRequest(page_size=10)
            )

            # 5. ViewService
            client.view.get_layout("p-1", "home", items_per_shelf=12)
            client.view.evaluate_smart_view("p-1", "continue-watching")

            # 6. PlaybackService
            caps = ClientCapabilities(
                client_id="py-test",
                platform="linux",
                player_engine="mpv",
                direct_containers=["mkv", "mp4"],
                video_codecs=["hevc", "av1"],
                audio_codecs=["opus", "flac"],
                subtitle_formats=["ass", "srt"],
                hdr_profiles=[HdrProfile.SDR, HdrProfile.HDR10],
                max_height=2160,
                max_audio_channels=8,
                supports_embedded_fonts=True,
                supports_chapters=True,
                supports_direct_redirect=True,
            )
            opts = client.playback.list_playback_options(
                "p-1", "m-1", caps, canonical_episode_id="ep-1", bypass_discovery_cache=True
            )
            self.assertEqual(opts["options"][0]["optionId"], "opt-1")
            playback = client.playback.resolve_playback(
                "p-1", "m-1", caps, canonical_episode_id="ep-1"
            )
            trace = from_proto_json(FallbackTrace, playback["trace"])
            self.assertEqual(trace.selected_mode, DeliveryMode.DIRECT_STREAM)
            fail_resp = client.playback.report_playback_failure(
                "p-1",
                "s-1",
                PlaybackFailureReason.DECODE,
                exclude_option_ids=["opt-1"],
            )
            self.assertEqual(fail_resp["playback"]["selectedOptionId"], "opt-2")
            prog = client.playback.report_playback_progress(
                "p-1", "m-1", 1300.0, 1400.0, False, "s-1", canonical_episode_id="ep-1"
            )
            self.assertTrue(prog["autoMarkedWatched"])
            sub = client.playback.fetch_subtitle("p-1", "sub-src", "trk-1")
            self.assertEqual(sub["format"], "ass")
            self.assertTrue(client.playback.stop_playback_session("p-1", "s-1")["released"])

            # 7. WatchTogetherService
            self.assertEqual(
                client.watch_together.get_server_time()["serverTime"],
                "2026-12-22T00:00:00Z",
            )
            room = client.watch_together.create_watch_together_room("p-1", "m-1")
            self.assertEqual(room["room"]["roomId"], "room-1")
            client.watch_together.join_watch_together_room("p-2", "room-1")
            client.watch_together.sync_watch_together_state(
                "p-1", "room-1", True, 42.5, 1.0, 2
            )
            client.watch_together.leave_watch_together_room("p-2", "room-1")

            # Verify every unary RPC across all 7 Public API services was exercised
            expected_unary = {
                (f"suyori.api.v1.{svc}", rpc.method)
                for svc in PUBLIC_API_SERVICES
                for rpc in SERVICE_DESCRIPTORS[f"suyori.api.v1.{svc}"]
                if not rpc.client_streaming and not rpc.server_streaming
            }
            observed_calls = {(req["service"], req["method"]) for req in srv.requests}
            self.assertEqual(observed_calls, expected_unary)
            self.assertEqual(len(srv.requests), len(expected_unary))

            # Verify UpdateLibraryEntry normalized snake_case update_mask to ProtoJSON camelCase
            update_reqs = [r for r in srv.requests if r["method"] == "UpdateLibraryEntry"]
            self.assertEqual(update_reqs[0]["payload"]["updateMask"], "status,scoreNormalized")

            # Verify ResolveSyncConflict transmitted required profileId
            resolve_reqs = [r for r in srv.requests if r["method"] == "ResolveSyncConflict"]
            self.assertEqual(len(resolve_reqs), 1)
            self.assertEqual(
                resolve_reqs[0]["payload"],
                {
                    "conflictId": "conf-1",
                    "resolution": "CONFLICT_POLICY_NON_REGRESSIVE_MERGE",
                    "profileId": "p-1",
                },
            )

            for req in srv.requests:
                self.assertEqual(req["headers"]["connect-protocol-version"], "1")
                self.assertEqual(req["headers"]["content-type"], "application/json")
                self.assertEqual(req["headers"]["authorization"], "Bearer bearer-demo-token")

            # Public API boundary check: OpsService must be rejected client-side
            with self.assertRaises(ConnectError) as boundary_ctx:
                client.call("OpsService", "GetSystemOverview", {})
            self.assertEqual(boundary_ctx.exception.code, "permission_denied")
            self.assertEqual(boundary_ctx.exception.http_status, 403)

    def test_ops_client_covers_all_7_read_only_rpcs_and_blocks_mutations(self) -> None:
        self.assertEqual(len(READ_ONLY_OPS_METHODS), 7)

        handlers: dict[tuple[str, str], Any] = {
            ("suyori.ops.v1.OpsService", "GetSystemOverview"): {
                "serverVersion": "0.1.0",
                "contractVersion": "v1",
                "haMode": False,
                "overallHealth": "HEALTH_STATE_HEALTHY",
                "pluginsTotal": 5,
            },
            ("suyori.ops.v1.OpsService", "ListPluginStatuses"): {
                "plugins": [
                    {
                        "endpoint": "http://plugin-meta:50051",
                        "health": "HEALTH_STATE_HEALTHY",
                        "circuitBreaker": "CIRCUIT_BREAKER_STATE_CLOSED",
                        "totalRequests": "120",
                        "totalErrors": "0",
                    }
                ]
            },
            ("suyori.ops.v1.OpsService", "GetInfrastructureStatus"): {
                "backends": [
                    {
                        "subsystem": "database",
                        "implementation": "postgresql",
                        "supportsHa": True,
                        "state": "HEALTH_STATE_HEALTHY",
                    }
                ]
            },
            ("suyori.ops.v1.OpsService", "ListSyncStatuses"): {
                "trackers": [
                    {
                        "pluginId": "library-anilist",
                        "pendingOutboxItems": "0",
                        "failedOutboxItems": "0",
                        "openConflicts": "1",
                    }
                ]
            },
            ("suyori.ops.v1.OpsService", "ListAllSyncConflicts"): {
                "conflicts": [{"conflictId": "conf-1", "fieldName": "status"}],
                "page": {"nextPageToken": ""},
            },
            ("suyori.ops.v1.OpsService", "GetEffectiveConfig"): {
                "schemaVersion": "suyori.io/v1",
                "configSha256": "abc123",
                "redactedYaml": "server:\n  ha_mode: false\n",
                "loadedAt": "2026-12-17T23:00:00Z",
            },
            ("suyori.ops.v1.OpsService", "ListPlaybackTraces"): {
                "traces": [
                    {
                        "traceId": "tr-99",
                        "selectedMode": "DELIVERY_MODE_DIRECT_REDIRECT",
                        "selectedSourcePluginId": "source-http",
                        "evaluatedAt": "2026-12-17T23:15:00Z",
                    }
                ],
                "page": {"nextPageToken": ""},
            },
        }

        with _MockConnectServer(handlers) as srv:
            ops = OpsClient(srv.base_url, access_token="ops-read-token")
            self.assertNotIn("ops-read-token", repr(ops))

            overview = ops.get_system_overview()
            self.assertEqual(overview["contractVersion"], "v1")
            self.assertEqual(overview["overallHealth"], "HEALTH_STATE_HEALTHY")

            statuses = ops.list_plugin_statuses()
            self.assertEqual(len(statuses["plugins"]), 1)

            infra = ops.get_infrastructure_status()
            self.assertEqual(infra["backends"][0]["subsystem"], "database")

            syncs = ops.list_sync_statuses()
            self.assertEqual(syncs["trackers"][0]["pluginId"], "library-anilist")

            conflicts = ops.list_all_sync_conflicts(page=PageRequest(page_size=50))
            self.assertEqual(conflicts["conflicts"][0]["conflictId"], "conf-1")

            cfg = ops.get_effective_config()
            self.assertEqual(cfg["schemaVersion"], "suyori.io/v1")

            traces_resp = ops.list_playback_traces(page=PageRequest(page_size=20))
            trace = from_proto_json(FallbackTrace, traces_resp["traces"][0])
            self.assertEqual(trace.selected_mode, DeliveryMode.DIRECT_REDIRECT)

            self.assertEqual(len(srv.requests), 7)
            for req in srv.requests:
                self.assertEqual(req["service"], "suyori.ops.v1.OpsService")
                self.assertIn(req["method"], READ_ONLY_OPS_METHODS)

            # Strictly read-only: any non-allowlisted method is rejected locally
            with self.assertRaises(ConnectError) as err_ctx:
                ops.call("SetEffectiveConfig", {"yaml": "nope"})
            self.assertEqual(err_ctx.exception.code, "permission_denied")
            self.assertEqual(err_ctx.exception.http_status, 403)
            self.assertEqual(len(srv.requests), 7)

    def test_connect_error_decoding_from_server(self) -> None:
        handlers: dict[tuple[str, str], Any] = {
            ("suyori.api.v1.AuthService", "BeginLogin"): lambda _p, _h: (
                401,
                {
                    "code": "unauthenticated",
                    "message": "expired session",
                    "details": [{"type": "suyori.error.Detail", "value": "e30="}],
                },
            )
        }
        with _MockConnectServer(handlers) as srv:
            client = SuyoriClient(srv.base_url)
            with self.assertRaises(ConnectError) as ctx:
                client.auth.begin_login("oidc", "http://127.0.0.1/cb", "challenge")
            self.assertEqual(ctx.exception.code, "unauthenticated")
            self.assertEqual(ctx.exception.message, "expired session")
            self.assertEqual(ctx.exception.http_status, 401)
            self.assertEqual(len(ctx.exception.details), 1)


if __name__ == "__main__":
    unittest.main()
