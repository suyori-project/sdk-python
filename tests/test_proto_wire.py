"""Tests for stdlib Protobuf v3 binary wire codec and enum coercion safety."""

from __future__ import annotations

import struct
import unittest
from enum import Enum

from suyori_sdk import (
    ENUM_NAME_TO_NUMBER,
    ENUM_NUMBER_TO_NAME,
    MESSAGE_DESCRIPTORS,
    PROCEDURE_DESCRIPTORS,
    AnimeFormat,
    DeliveryMode,
    HealthState,
    MediaDomain,
    PluginCategory,
    ProtoDecodeError,
    api_v1,
    common_v1,
    decode_proto_message,
    encode_proto_message,
    from_proto_json,
    plugin_v1,
)
from suyori_sdk._proto_well_known import encode_len_delimited, encode_tag, encode_varint
from suyori_sdk._serde import _coerce_enum


class _FakeNonProtoEnum(Enum):
    ALPHA = "A"
    BETA = "B"


class TestProtoWireCodec(unittest.TestCase):
    def test_handcrafted_canonical_ref_wire_bytes_exact_match(self) -> None:
        # field 1 (string canonical_id = "m-1"), field 2 (enum MediaDomain = ANIME (1))
        expected_wire = (
            encode_len_delimited(1, b"m-1")
            + encode_tag(2, 0)
            + encode_varint(1)
        )
        encoded = encode_proto_message(
            "suyori.common.v1.CanonicalRef",
            {"canonicalId": "m-1", "domain": "MEDIA_DOMAIN_ANIME"},
        )
        self.assertEqual(encoded, expected_wire)
        decoded = decode_proto_message("suyori.common.v1.CanonicalRef", expected_wire)
        self.assertEqual(decoded, {"canonicalId": "m-1", "domain": "MEDIA_DOMAIN_ANIME"})

    def test_packed_and_unpacked_repeated_enums_and_scalars(self) -> None:
        # PluginManifest.categories = field 6 (enum), packed wire type 2
        packed_cats = encode_varint(3) + encode_varint(5) + encode_varint(16)
        raw = (
            encode_len_delimited(1, b"demo-plugin")
            + encode_len_delimited(2, b"Demo")
            + encode_len_delimited(6, packed_cats)
        )
        decoded = decode_proto_message("suyori.plugin.v1.PluginManifest", raw)
        self.assertEqual(
            decoded["categories"],
            [
                "PLUGIN_CATEGORY_METADATA",
                "PLUGIN_CATEGORY_CATALOG",
                "PLUGIN_CATEGORY_IMPORT_EXPORT",
            ],
        )

        # Unpacked encoding round-trip produces identical decoded structure
        unpacked = encode_proto_message(
            "suyori.plugin.v1.PluginManifest",
            {
                "id": "demo-plugin",
                "name": "Demo",
                "categories": [
                    PluginCategory.METADATA,
                    PluginCategory.CATALOG,
                    PluginCategory.IMPORT_EXPORT,
                ],
            },
        )
        self.assertEqual(decode_proto_message("suyori.plugin.v1.PluginManifest", unpacked), decoded)

    def test_struct_timestamp_fieldmask_and_map_roundtrip(self) -> None:
        cfg = {
            "config": {
                "enabled": True,
                "retries": 3,
                "ratio": 0.75,
                "empty": None,
                "label": "hello",
                "nested": {"tags": ["a", 2, False, None]},
            }
        }
        wire = encode_proto_message("suyori.plugin.v1.ValidateConfigRequest", cfg)
        decoded = decode_proto_message("suyori.plugin.v1.ValidateConfigRequest", wire)
        self.assertEqual(decoded["config"]["enabled"], True)
        self.assertEqual(decoded["config"]["retries"], 3.0)
        self.assertEqual(decoded["config"]["ratio"], 0.75)
        self.assertIsNone(decoded["config"]["empty"])
        self.assertEqual(decoded["config"]["label"], "hello")
        self.assertEqual(decoded["config"]["nested"], {"tags": ["a", 2.0, False, None]})

        # Timestamp with nanosecond precision
        health = {
            "state": HealthState.DEGRADED,
            "message": "slow upstream",
            "checkedAt": "2026-12-22T12:34:56.123456789Z",
            "details": {"upstream_host": "api.example.invalid", "region": "eu"},
        }
        h_wire = encode_proto_message("suyori.plugin.v1.HealthCheckResponse", health)
        h_dec = decode_proto_message("suyori.plugin.v1.HealthCheckResponse", h_wire)
        self.assertEqual(h_dec["state"], "HEALTH_STATE_DEGRADED")
        self.assertEqual(h_dec["checkedAt"], "2026-12-22T12:34:56.123456789Z")
        self.assertEqual(h_dec["details"], {"upstream_host": "api.example.invalid", "region": "eu"})

        # FieldMask round-trip
        upd = {
            "profileId": "p-1",
            "canonicalMediaId": "m-1",
            "updateMask": "status,scoreNormalized",
        }
        u_wire = encode_proto_message("suyori.api.v1.UpdateLibraryEntryRequest", upd)
        u_dec = decode_proto_message("suyori.api.v1.UpdateLibraryEntryRequest", u_wire)
        self.assertEqual(u_dec["updateMask"], "status,scoreNormalized")

    def test_optional_defaults_oneof_uint64_and_name_collision_packages(self) -> None:
        # Optional uint32 = 0 must be preserved on wire (explicit presence)
        cache_wire = encode_proto_message(
            "suyori.common.v1.CacheProgress",
            {"state": "CACHE_STATE_QUEUED", "progressPercent": 0, "retryAfterSeconds": 5},
        )
        cache_dec = decode_proto_message("suyori.common.v1.CacheProgress", cache_wire)
        self.assertEqual(cache_dec["progressPercent"], 0)
        self.assertEqual(cache_dec["retryAfterSeconds"], 5)

        # uint64 encodes large values and decodes as decimal string (ProtoJSON spec)
        status_wire = encode_proto_message(
            "suyori.ops.v1.PluginStatusRecord",
            {"endpoint": "http://plugin:8080", "totalRequests": "9007199254740993"},
        )
        status_dec = decode_proto_message("suyori.ops.v1.PluginStatusRecord", status_wire)
        self.assertEqual(status_dec["totalRequests"], "9007199254740993")

        # oneof payload in WatchTogetherEnvelope
        env_wire = encode_proto_message(
            "suyori.api.v1.WatchTogetherEnvelope",
            {
                "sync": {
                    "profileId": "p-1",
                    "roomId": "r-1",
                    "playing": True,
                    "positionSeconds": 12.5,
                    "playbackRate": 1.0,
                    "expectedRevision": "7",
                }
            },
        )
        env_dec = decode_proto_message("suyori.api.v1.WatchTogetherEnvelope", env_wire)
        self.assertEqual(env_dec["sync"]["expectedRevision"], "7")
        self.assertTrue(env_dec["sync"]["playing"])
        self.assertNotIn("event", env_dec)

        # Disambiguate colliding FetchSubtitleRequest across api.v1 and plugin.v1
        api_req = api_v1.FetchSubtitleRequest(
            profile_id="p-1", source_plugin_id="sub-src", track_id="trk-1"
        )
        plugin_req = plugin_v1.FetchSubtitleRequest(track_id="trk-9")
        self.assertEqual(
            decode_proto_message(
                "suyori.api.v1.FetchSubtitleRequest",
                encode_proto_message("suyori.api.v1.FetchSubtitleRequest", api_req),
            )["profileId"],
            "p-1",
        )
        self.assertEqual(
            decode_proto_message(
                "suyori.plugin.v1.FetchSubtitleRequest",
                encode_proto_message("suyori.plugin.v1.FetchSubtitleRequest", plugin_req),
            )["trackId"],
            "trk-9",
        )

    def test_unknown_fields_skipped_and_malformed_wire_rejected(self) -> None:
        # Add unknown fields of all 4 wire types (varint, fixed64, len, fixed32)
        raw = (
            encode_len_delimited(1, b"m-42")
            + encode_tag(99, 0) + encode_varint(12345)
            + encode_tag(100, 1) + struct.pack("<Q", 0xDEADBEEF)
            + encode_len_delimited(101, b"future-field")
            + encode_tag(102, 5) + struct.pack("<I", 0x1234)
        )
        decoded = decode_proto_message("suyori.common.v1.CanonicalRef", raw)
        self.assertEqual(decoded, {"canonicalId": "m-42"})

        # Field number 0
        with self.assertRaises(ProtoDecodeError):
            decode_proto_message("suyori.common.v1.CanonicalRef", b"\x00\x01")
        # Truncated varint
        with self.assertRaises(ProtoDecodeError):
            decode_proto_message("suyori.common.v1.CanonicalRef", b"\x10\x80")
        # Truncated length-delimited string
        with self.assertRaises(ProtoDecodeError):
            decode_proto_message("suyori.common.v1.CanonicalRef", b"\x0a\x10abc")
        # Invalid UTF-8
        with self.assertRaises(ProtoDecodeError):
            decode_proto_message("suyori.common.v1.CanonicalRef", b"\x0a\x02\xff\xfe")
        # Unknown enum wire number
        with self.assertRaises(ProtoDecodeError):
            decode_proto_message("suyori.common.v1.CanonicalRef", encode_tag(2, 0) + encode_varint(999))
        # Excessive nesting depth on ValidateConfigRequest.config (field 1)
        nested = encode_len_delimited(1, encode_len_delimited(1, encode_len_delimited(5, b"")))
        with self.assertRaises(ProtoDecodeError):
            decode_proto_message("suyori.plugin.v1.ValidateConfigRequest", nested, max_depth=1)

    def test_enum_coercion_uses_wire_numbers_not_positions(self) -> None:
        # Descriptor-backed lookup matches exact wire numbers
        ref = from_proto_json(common_v1.CanonicalRef, {"canonicalId": "m-1", "domain": 3})
        self.assertEqual(ref.domain, MediaDomain.MOVIE)

        # Out-of-range wire number rejected
        with self.assertRaises(ValueError):
            from_proto_json(common_v1.CanonicalRef, {"canonicalId": "m-1", "domain": 99})

        # Unregistered enum refuses positional int indexing (regression test)
        with self.assertRaises(ValueError):
            _coerce_enum(_FakeNonProtoEnum, 0, "test_field")

        # Sanity: descriptor tables match enum classes
        self.assertEqual(
            ENUM_NUMBER_TO_NAME["suyori.common.v1.AnimeFormat"][
                ENUM_NAME_TO_NUMBER["suyori.common.v1.AnimeFormat"][AnimeFormat.ONA.value]
            ],
            "ANIME_FORMAT_ONA",
        )
        self.assertEqual(
            ENUM_NAME_TO_NUMBER["suyori.common.v1.DeliveryMode"][DeliveryMode.LOSSLESS_REMUX.value],
            3,
        )
        self.assertIn("suyori.plugin.v1.PluginManifest", MESSAGE_DESCRIPTORS)
        self.assertIn(("suyori.plugin.v1.PluginService", "GetManifest"), PROCEDURE_DESCRIPTORS)


if __name__ == "__main__":
    unittest.main()
