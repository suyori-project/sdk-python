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
    relay_v1,
    to_proto_json,
)
from suyori_sdk._generated.descriptors import FieldDescriptor
from suyori_sdk._proto_well_known import (
    decode_fieldmask,
    encode_fieldmask,
    encode_len_delimited,
    encode_tag,
    encode_varint,
)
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

        # FieldMask round-trip: ProtoJSON camelCase <-> binary snake_case
        upd = {
            "profileId": "p-1",
            "canonicalMediaId": "m-1",
            "updateMask": "status,scoreNormalized,customLists,startedAt,completedAt",
        }
        u_wire = encode_proto_message("suyori.api.v1.UpdateLibraryEntryRequest", upd)
        u_dec = decode_proto_message("suyori.api.v1.UpdateLibraryEntryRequest", u_wire)
        self.assertEqual(
            u_dec["updateMask"],
            "status,scoreNormalized,customLists,startedAt,completedAt",
        )
        # Verify exact binary wire paths use snake_case per Proto3 FieldMask spec
        fm_wire = encode_fieldmask("status,scoreNormalized,fooBar.bazQux,aBC")
        expected_fm_wire = (
            encode_len_delimited(1, b"status")
            + encode_len_delimited(1, b"score_normalized")
            + encode_len_delimited(1, b"foo_bar.baz_qux")
            + encode_len_delimited(1, b"a_b_c")
        )
        self.assertEqual(fm_wire, expected_fm_wire)
        self.assertEqual(
            decode_fieldmask(expected_fm_wire, 0, len(expected_fm_wire)),
            "status,scoreNormalized,fooBar.bazQux,aBC",
        )
        # List input with mixed snake_case and camelCase normalizes to snake_case on wire
        list_wire = encode_fieldmask(["score_normalized", "customLists", "nestedPath.subField"])
        self.assertEqual(
            list_wire,
            encode_len_delimited(1, b"score_normalized")
            + encode_len_delimited(1, b"custom_lists")
            + encode_len_delimited(1, b"nested_path.sub_field"),
        )
        self.assertEqual(
            decode_fieldmask(list_wire, 0, len(list_wire)),
            "scoreNormalized,customLists,nestedPath.subField",
        )
        with self.assertRaises(ProtoDecodeError):
            bad_fm = encode_len_delimited(1, b"\xff\xfe")
            decode_fieldmask(bad_fm, 0, len(bad_fm))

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
        # Excessive nesting depth on ValidateConfigRequest.config (field 1)
        nested = encode_len_delimited(1, encode_len_delimited(1, encode_len_delimited(5, b"")))
        with self.assertRaises(ProtoDecodeError):
            decode_proto_message("suyori.plugin.v1.ValidateConfigRequest", nested, max_depth=1)

    def test_open_enum_forward_compatibility_across_wire_forms(self) -> None:
        # 1. Singular unknown positive and negative open-enum wire numbers
        raw_pos = encode_len_delimited(1, b"m-99") + encode_tag(2, 0) + encode_varint(999)
        dec_pos = decode_proto_message("suyori.common.v1.CanonicalRef", raw_pos)
        self.assertEqual(dec_pos, {"canonicalId": "m-99", "domain": 999})
        self.assertEqual(encode_proto_message("suyori.common.v1.CanonicalRef", dec_pos), raw_pos)
        ref_pos = from_proto_json(common_v1.CanonicalRef, dec_pos)
        self.assertEqual(ref_pos.domain, MediaDomain.UNSPECIFIED)

        raw_neg = encode_len_delimited(1, b"m-neg") + encode_tag(2, 0) + encode_varint(-7)
        dec_neg = decode_proto_message("suyori.common.v1.CanonicalRef", raw_neg)
        self.assertEqual(dec_neg, {"canonicalId": "m-neg", "domain": -7})
        self.assertEqual(encode_proto_message("suyori.common.v1.CanonicalRef", dec_neg), raw_neg)
        self.assertEqual(
            from_proto_json(common_v1.CanonicalRef, dec_neg).domain,
            MediaDomain.UNSPECIFIED,
        )

        # 2. Repeated packed unknown open-enum wire number
        packed_cats = encode_varint(3) + encode_varint(999) + encode_varint(16)
        raw_packed = encode_len_delimited(1, b"demo") + encode_len_delimited(6, packed_cats)
        dec_packed = decode_proto_message("suyori.plugin.v1.PluginManifest", raw_packed)
        self.assertEqual(
            dec_packed["categories"],
            ["PLUGIN_CATEGORY_METADATA", 999, "PLUGIN_CATEGORY_IMPORT_EXPORT"],
        )
        manifest_packed = from_proto_json(plugin_v1.PluginManifest, dec_packed)
        self.assertEqual(
            manifest_packed.categories,
            [
                PluginCategory.METADATA,
                PluginCategory.UNSPECIFIED,
                PluginCategory.IMPORT_EXPORT,
            ],
        )

        # 3. Repeated unpacked unknown open-enum wire number
        raw_unpacked = (
            encode_len_delimited(1, b"demo")
            + encode_tag(6, 0) + encode_varint(3)
            + encode_tag(6, 0) + encode_varint(999)
            + encode_tag(6, 0) + encode_varint(16)
        )
        dec_unpacked = decode_proto_message("suyori.plugin.v1.PluginManifest", raw_unpacked)
        self.assertEqual(dec_unpacked, dec_packed)
        reencoded = encode_proto_message("suyori.plugin.v1.PluginManifest", dec_unpacked)
        self.assertEqual(decode_proto_message("suyori.plugin.v1.PluginManifest", reencoded), dec_packed)

        # 4. Map<string, Enum> values with known, default(0), and unknown open-enum numbers
        synth_fqn = "suyori.test.v1.EnumMapHolder"
        MESSAGE_DESCRIPTORS[synth_fqn] = (
            FieldDescriptor(
                1,
                "domains_by_key",
                "domainsByKey",
                "map",
                "map",
                map_key_type="string",
                map_val_kind="enum",
                map_val_type="suyori.common.v1.MediaDomain",
            ),
        )
        try:
            payload = {
                "domainsByKey": {
                    "known": MediaDomain.ANIME,
                    "default": MediaDomain.UNSPECIFIED,
                    "future": 999,
                }
            }
            wire = encode_proto_message(synth_fqn, payload)
            decoded_map = decode_proto_message(synth_fqn, wire)
            self.assertEqual(
                decoded_map["domainsByKey"],
                {
                    "known": "MEDIA_DOMAIN_ANIME",
                    "default": "MEDIA_DOMAIN_UNSPECIFIED",
                    "future": 999,
                },
            )
            self.assertEqual(encode_proto_message(synth_fqn, decoded_map), wire)
        finally:
            del MESSAGE_DESCRIPTORS[synth_fqn]

    def test_v1_0_0_contracts_wire_additions(self) -> None:
        # P0-1: EpisodeRef.episode_number optional presence distinguishes Episode 0 from unset
        ep0_wire = encode_proto_message(
            "suyori.common.v1.EpisodeRef",
            {"canonicalEpisodeId": "ep-0", "episodeNumber": 0, "seasonNumber": 0},
        )
        ep0_dec = decode_proto_message("suyori.common.v1.EpisodeRef", ep0_wire)
        self.assertEqual(ep0_dec["episodeNumber"], 0)
        self.assertEqual(ep0_dec["seasonNumber"], 0)

        ep_unset_wire = encode_proto_message(
            "suyori.common.v1.EpisodeRef", {"canonicalEpisodeId": "ep-none"}
        )
        ep_unset_dec = decode_proto_message("suyori.common.v1.EpisodeRef", ep_unset_wire)
        self.assertNotIn("episodeNumber", ep_unset_dec)

        # P0-2: RemoteLibraryEntry clear_started_at / clear_completed_at
        rem_wire = encode_proto_message(
            "suyori.plugin.v1.RemoteLibraryEntry",
            {"clearStartedAt": True, "clearCompletedAt": True},
        )
        rem_dec = decode_proto_message("suyori.plugin.v1.RemoteLibraryEntry", rem_wire)
        self.assertTrue(rem_dec["clearStartedAt"])
        self.assertTrue(rem_dec["clearCompletedAt"])

        # P0-3: PlaybackResumeState on LibraryEntry & GetMediaResponse
        entry_wire = encode_proto_message(
            "suyori.api.v1.LibraryEntry",
            {
                "profileId": "p-1",
                "resume": {
                    "canonicalEpisodeId": "ep-3",
                    "positionSeconds": 412.5,
                    "durationSeconds": 1440.0,
                    "updatedAt": "2026-12-22T10:00:00Z",
                },
            },
        )
        entry_dec = decode_proto_message("suyori.api.v1.LibraryEntry", entry_wire)
        self.assertEqual(entry_dec["resume"]["canonicalEpisodeId"], "ep-3")
        self.assertEqual(entry_dec["resume"]["positionSeconds"], 412.5)

    def test_v1_1_0_contracts_wire_additions(self) -> None:
        # suyori.relay.v1.RelayGrant binary wire + ProtoJSON round-trip
        grant = relay_v1.RelayGrant(
            grant_id="gr-1",
            session_id="sess-1",
            kind=relay_v1.RelayGrantKind.STREAM,
            revision=2,
            upstream_url="https://origin.example.invalid/stream.mkv",
            upstream_headers={"X-Origin-Token": "opaque"},
            content_type="video/x-matroska",
            content_length=1048576,
            supports_byte_range=True,
            expires_at="2026-12-23T22:00:00Z",
            renewable=True,
            limits=relay_v1.RelayGrantLimits(
                max_concurrent_streams=4,
                max_response_bytes=2097152,
                max_bytes_per_second=524288,
            ),
            destination_policy=relay_v1.RelayDestinationPolicy(
                allow_private_networks=False,
                max_redirects=3,
                allow_cross_host_redirects=False,
                require_tls=True,
                upstream_timeout_ms=5000,
            ),
        )
        grant_wire = encode_proto_message("suyori.relay.v1.RelayGrant", grant)
        grant_dec = decode_proto_message("suyori.relay.v1.RelayGrant", grant_wire)
        self.assertEqual(grant_dec["upstreamHeaders"], {"X-Origin-Token": "opaque"})
        self.assertEqual(grant_dec["kind"], "RELAY_GRANT_KIND_STREAM")
        self.assertEqual(grant_dec["revision"], "2")
        self.assertEqual(grant_dec["contentLength"], "1048576")
        self.assertEqual(from_proto_json(relay_v1.RelayGrant, grant_dec), grant)

        # WatchRevocationsResponse wrapping RevocationEvent
        watch_resp = relay_v1.WatchRevocationsResponse(
            event=relay_v1.RevocationEvent(
                sequence=42,
                kind=relay_v1.RevocationEventKind.SESSION_REVOKED,
                session_id="sess-1",
                reason="session_stopped",
                emitted_at="2026-12-23T21:00:00Z",
            )
        )
        watch_wire = encode_proto_message("suyori.relay.v1.WatchRevocationsResponse", watch_resp)
        watch_dec = decode_proto_message("suyori.relay.v1.WatchRevocationsResponse", watch_wire)
        self.assertEqual(
            from_proto_json(relay_v1.WatchRevocationsResponse, watch_dec),
            watch_resp,
        )

        # WebGPU ClientCapabilities & ExternalId.globally_unique_episode_id
        caps = common_v1.ClientCapabilities(
            client_id="web-1",
            platform="web",
            supports_webgpu=True,
            supplemental_video_codecs=["av1", "hevc"],
            supplemental_audio_codecs=["eac3"],
            supported_subtitle_renderers=["jassub", "webvtt"],
            supports_tone_mapping=True,
        )
        caps_wire = encode_proto_message("suyori.common.v1.ClientCapabilities", caps)
        caps_dec = decode_proto_message("suyori.common.v1.ClientCapabilities", caps_wire)
        self.assertEqual(from_proto_json(common_v1.ClientCapabilities, caps_dec), caps)

        ext = common_v1.ExternalId(
            provider="example",
            domain=MediaDomain.ANIME,
            value="ep-9001",
            globally_unique_episode_id=True,
        )
        ext_dec = decode_proto_message(
            "suyori.common.v1.ExternalId",
            encode_proto_message("suyori.common.v1.ExternalId", ext),
        )
        self.assertTrue(ext_dec["globallyUniqueEpisodeId"])
        self.assertEqual(from_proto_json(common_v1.ExternalId, ext_dec), ext)

        # Public API display name fields
        link = api_v1.TrackerLinkSummary(
            plugin_id="library-example",
            account_handle="user",
            plugin_display_name="Example Tracker",
        )
        self.assertEqual(
            from_proto_json(api_v1.TrackerLinkSummary, to_proto_json(link)),
            link,
        )
        conflict = api_v1.SyncConflict(
            conflict_id="c-1",
            plugin_id="library-example",
            plugin_display_name="Example Tracker",
        )
        self.assertEqual(
            from_proto_json(api_v1.SyncConflict, to_proto_json(conflict)),
            conflict,
        )

        # Plugin v1.1.0 capability declarations & SearchSubtitlesRequest.file_hashes
        lib_caps = plugin_v1.LibraryCapabilities(
            native_id_provider="example",
            supported_id_providers=["example", "secondary"],
        )
        self.assertEqual(
            from_proto_json(
                plugin_v1.LibraryCapabilities,
                decode_proto_message(
                    "suyori.plugin.v1.LibraryCapabilities",
                    encode_proto_message("suyori.plugin.v1.LibraryCapabilities", lib_caps),
                ),
            ),
            lib_caps,
        )
        meta_caps = plugin_v1.MetadataCapabilities(native_id_provider="example")
        self.assertEqual(from_proto_json(plugin_v1.MetadataCapabilities, to_proto_json(meta_caps)), meta_caps)
        rec_caps = plugin_v1.RecommendationCapabilities(
            supported_seed_id_providers=["example", "secondary"]
        )
        self.assertEqual(
            from_proto_json(plugin_v1.RecommendationCapabilities, to_proto_json(rec_caps)),
            rec_caps,
        )
        sub_caps = plugin_v1.SubtitleCapabilities(supported_hash_algorithms=["hash_v1", "sha256"])
        self.assertEqual(from_proto_json(plugin_v1.SubtitleCapabilities, to_proto_json(sub_caps)), sub_caps)
        sub_req = plugin_v1.SearchSubtitlesRequest(file_hashes={"hash_v1": "deadbeef"})
        self.assertEqual(
            from_proto_json(
                plugin_v1.SearchSubtitlesRequest,
                decode_proto_message(
                    "suyori.plugin.v1.SearchSubtitlesRequest",
                    encode_proto_message("suyori.plugin.v1.SearchSubtitlesRequest", sub_req),
                ),
            ),
            sub_req,
        )

        # Backward compatibility: v1.0.0 payload without v1.1.0 fields decodes to safe defaults
        v1_0_caps = from_proto_json(
            common_v1.ClientCapabilities, {"clientId": "legacy", "platform": "desktop"}
        )
        self.assertFalse(v1_0_caps.supports_webgpu)
        self.assertFalse(v1_0_caps.supports_tone_mapping)
        self.assertEqual(v1_0_caps.supplemental_video_codecs, [])
        self.assertEqual(v1_0_caps.supported_subtitle_renderers, [])

    def test_enum_coercion_uses_wire_numbers_not_positions(self) -> None:
        # Descriptor-backed lookup matches exact wire numbers
        ref = from_proto_json(common_v1.CanonicalRef, {"canonicalId": "m-1", "domain": 3})
        self.assertEqual(ref.domain, MediaDomain.MOVIE)

        # Unknown open-enum wire number falls back to 0 (*_UNSPECIFIED)
        ref_unknown = from_proto_json(common_v1.CanonicalRef, {"canonicalId": "m-1", "domain": 99})
        self.assertEqual(ref_unknown.domain, MediaDomain.UNSPECIFIED)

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
