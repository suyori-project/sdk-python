"""Suyori v1 wire contract enums, dataclasses, and ProtoJSON serialization helpers."""

from __future__ import annotations

import base64
import dataclasses
import json
import re
import types
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum, StrEnum
from typing import Any, Final, TypeVar, Union, get_args, get_origin, get_type_hints

CONTRACT_VERSION: Final[str] = "v1"

T = TypeVar("T")

_CAMEL_BOUNDARY_1 = re.compile(r"(.)([A-Z][a-z]+)")
_CAMEL_BOUNDARY_2 = re.compile(r"([a-z0-9])([A-Z])")


# ---------------------------------------------------------------------------
# Strict v1 Contract Enums (aligned with suyori/common/v1 & suyori/plugin/v1)
# ---------------------------------------------------------------------------


class MediaDomain(StrEnum):
    """Strict 3-domain separation: Anime, non-anime Show, non-anime Movie."""

    UNSPECIFIED = "MEDIA_DOMAIN_UNSPECIFIED"
    ANIME = "MEDIA_DOMAIN_ANIME"
    SHOW = "MEDIA_DOMAIN_SHOW"
    MOVIE = "MEDIA_DOMAIN_MOVIE"


class AnimeFormat(StrEnum):
    """Entry format within the Anime domain."""

    UNSPECIFIED = "ANIME_FORMAT_UNSPECIFIED"
    TV = "ANIME_FORMAT_TV"
    MOVIE = "ANIME_FORMAT_MOVIE"
    OVA = "ANIME_FORMAT_OVA"
    ONA = "ANIME_FORMAT_ONA"
    SPECIAL = "ANIME_FORMAT_SPECIAL"
    MUSIC = "ANIME_FORMAT_MUSIC"


class ReleaseStatus(StrEnum):
    """Publication/airing lifecycle status."""

    UNSPECIFIED = "RELEASE_STATUS_UNSPECIFIED"
    RELEASING = "RELEASE_STATUS_RELEASING"
    FINISHED = "RELEASE_STATUS_FINISHED"
    NOT_YET_RELEASED = "RELEASE_STATUS_NOT_YET_RELEASED"
    CANCELLED = "RELEASE_STATUS_CANCELLED"
    HIATUS = "RELEASE_STATUS_HIATUS"


class RelationType(StrEnum):
    """Directed relationship types linking canonical entries."""

    UNSPECIFIED = "RELATION_TYPE_UNSPECIFIED"
    PREQUEL = "RELATION_TYPE_PREQUEL"
    SEQUEL = "RELATION_TYPE_SEQUEL"
    SIDE_STORY = "RELATION_TYPE_SIDE_STORY"
    SPIN_OFF = "RELATION_TYPE_SPIN_OFF"
    ADAPTATION = "RELATION_TYPE_ADAPTATION"
    PARENT = "RELATION_TYPE_PARENT"
    SUMMARY = "RELATION_TYPE_SUMMARY"
    ALTERNATIVE = "RELATION_TYPE_ALTERNATIVE"
    COLLECTION = "RELATION_TYPE_COLLECTION"


class EpisodeKind(StrEnum):
    """Classification of canonical episodes."""

    UNSPECIFIED = "EPISODE_KIND_UNSPECIFIED"
    REGULAR = "EPISODE_KIND_REGULAR"
    SPECIAL = "EPISODE_KIND_SPECIAL"
    CREDIT = "EPISODE_KIND_CREDIT"
    TRAILER = "EPISODE_KIND_TRAILER"
    PARODY = "EPISODE_KIND_PARODY"
    OTHER = "EPISODE_KIND_OTHER"


class WatchStatus(StrEnum):
    """Canonical per-profile watch status."""

    UNSPECIFIED = "WATCH_STATUS_UNSPECIFIED"
    WATCHING = "WATCH_STATUS_WATCHING"
    REWATCHING = "WATCH_STATUS_REWATCHING"
    PAUSED = "WATCH_STATUS_PAUSED"
    COMPLETED = "WATCH_STATUS_COMPLETED"
    PLAN_TO_WATCH = "WATCH_STATUS_PLAN_TO_WATCH"
    DROPPED = "WATCH_STATUS_DROPPED"


class SyncRole(StrEnum):
    """Synchronization direction for an external library tracker."""

    UNSPECIFIED = "SYNC_ROLE_UNSPECIFIED"
    BIDIRECTIONAL = "SYNC_ROLE_BIDIRECTIONAL"
    PUSH_ONLY = "SYNC_ROLE_PUSH_ONLY"
    PULL_ONLY = "SYNC_ROLE_PULL_ONLY"


class ConflictPolicy(StrEnum):
    """Conflict resolution strategy for library sync conflicts."""

    UNSPECIFIED = "CONFLICT_POLICY_UNSPECIFIED"
    NON_REGRESSIVE_MERGE = "CONFLICT_POLICY_NON_REGRESSIVE_MERGE"
    PREFER_LOCAL = "CONFLICT_POLICY_PREFER_LOCAL"
    PREFER_REMOTE = "CONFLICT_POLICY_PREFER_REMOTE"
    MANUAL_REVIEW = "CONFLICT_POLICY_MANUAL_REVIEW"


class HealthState(StrEnum):
    """Operational health state reported by core and plugins."""

    UNSPECIFIED = "HEALTH_STATE_UNSPECIFIED"
    HEALTHY = "HEALTH_STATE_HEALTHY"
    DEGRADED = "HEALTH_STATE_DEGRADED"
    UNHEALTHY = "HEALTH_STATE_UNHEALTHY"


class CircuitBreakerState(StrEnum):
    """Plugin circuit breaker state."""

    UNSPECIFIED = "CIRCUIT_BREAKER_STATE_UNSPECIFIED"
    CLOSED = "CIRCUIT_BREAKER_STATE_CLOSED"
    HALF_OPEN = "CIRCUIT_BREAKER_STATE_HALF_OPEN"
    OPEN = "CIRCUIT_BREAKER_STATE_OPEN"


class DeliveryMode(StrEnum):
    """Playback stream delivery mode."""

    UNSPECIFIED = "DELIVERY_MODE_UNSPECIFIED"
    DIRECT_REDIRECT = "DELIVERY_MODE_DIRECT_REDIRECT"
    DIRECT_STREAM = "DELIVERY_MODE_DIRECT_STREAM"
    LOSSLESS_REMUX = "DELIVERY_MODE_LOSSLESS_REMUX"
    AUDIO_TRANSCODE = "DELIVERY_MODE_AUDIO_TRANSCODE"
    VIDEO_TRANSCODE = "DELIVERY_MODE_VIDEO_TRANSCODE"


class HdrProfile(StrEnum):
    """Supported HDR dynamic range profiles."""

    UNSPECIFIED = "HDR_PROFILE_UNSPECIFIED"
    SDR = "HDR_PROFILE_SDR"
    HDR10 = "HDR_PROFILE_HDR10"
    HDR10_PLUS = "HDR_PROFILE_HDR10_PLUS"
    DOLBY_VISION = "HDR_PROFILE_DOLBY_VISION"
    HLG = "HDR_PROFILE_HLG"


class HardwareAccelKind(StrEnum):
    """Hardware transcoding acceleration backend."""

    UNSPECIFIED = "HARDWARE_ACCEL_KIND_UNSPECIFIED"
    NONE = "HARDWARE_ACCEL_KIND_NONE"
    QSV = "HARDWARE_ACCEL_KIND_QSV"
    VAAPI = "HARDWARE_ACCEL_KIND_VAAPI"
    NVENC = "HARDWARE_ACCEL_KIND_NVENC"


class PluginCategory(StrEnum):
    """All 16 independently optional plugin categories in Suyori v1."""

    UNSPECIFIED = "PLUGIN_CATEGORY_UNSPECIFIED"
    IDENTITY = "PLUGIN_CATEGORY_IDENTITY"
    LIBRARY = "PLUGIN_CATEGORY_LIBRARY"
    METADATA = "PLUGIN_CATEGORY_METADATA"
    MAPPING = "PLUGIN_CATEGORY_MAPPING"
    CATALOG = "PLUGIN_CATEGORY_CATALOG"
    RECOMMENDATION = "PLUGIN_CATEGORY_RECOMMENDATION"
    INDEXER = "PLUGIN_CATEGORY_INDEXER"
    RELEASE_INTELLIGENCE = "PLUGIN_CATEGORY_RELEASE_INTELLIGENCE"
    SOURCE = "PLUGIN_CATEGORY_SOURCE"
    STORAGE = "PLUGIN_CATEGORY_STORAGE"
    SUBTITLES = "PLUGIN_CATEGORY_SUBTITLES"
    PLAYBACK_ENRICHMENT = "PLUGIN_CATEGORY_PLAYBACK_ENRICHMENT"
    PLAYBACK_TRANSFORM = "PLUGIN_CATEGORY_PLAYBACK_TRANSFORM"
    NOTIFICATIONS = "PLUGIN_CATEGORY_NOTIFICATIONS"
    PRESENCE = "PLUGIN_CATEGORY_PRESENCE"
    IMPORT_EXPORT = "PLUGIN_CATEGORY_IMPORT_EXPORT"


# ---------------------------------------------------------------------------
# Timestamp & Key Conversion Helpers
# ---------------------------------------------------------------------------


def utc_now_rfc3339() -> str:
    """Return the current UTC timestamp formatted as RFC 3339 with a ``Z`` suffix."""
    return format_rfc3339(datetime.now(timezone.utc))


def format_rfc3339(dt: datetime) -> str:
    """Format a ``datetime`` as a UTC RFC 3339 timestamp string."""
    utc_dt = dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
    return utc_dt.isoformat().replace("+00:00", "Z")


def parse_rfc3339(value: str) -> datetime:
    """Parse and validate an RFC 3339 timestamp string with timezone designator."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamp must be a non-empty RFC 3339 string")
    if "T" not in value and "t" not in value:
        raise ValueError(f"invalid RFC 3339 timestamp (missing time separator): {value!r}")
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError(f"RFC 3339 timestamp must include timezone offset or 'Z': {value!r}")
    return parsed.astimezone(timezone.utc)


def snake_to_camel(name: str) -> str:
    """Convert a Protobuf ``snake_case`` field name to ProtoJSON ``lowerCamelCase``."""
    parts = name.split("_")
    if len(parts) == 1:
        return name
    return parts[0] + "".join(part[:1].upper() + part[1:] for part in parts[1:] if part)


def camel_to_snake(name: str) -> str:
    """Convert a ProtoJSON ``lowerCamelCase`` field name to ``snake_case``."""
    step1 = _CAMEL_BOUNDARY_1.sub(r"\1_\2", name)
    return _CAMEL_BOUNDARY_2.sub(r"\1_\2", step1).lower()


# ---------------------------------------------------------------------------
# Contract Dataclasses
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class ExternalId:
    """External identifier with provenance metadata (``suyori.common.v1.ExternalId``)."""

    provider: str = ""
    domain: MediaDomain = MediaDomain.UNSPECIFIED
    value: str = ""
    confidence: float = 0.0
    source_plugin_id: str = ""


@dataclass(slots=True)
class CanonicalRef:
    """Canonical media reference anchored on an immutable UUIDv7 internal ID."""

    canonical_id: str = ""
    domain: MediaDomain = MediaDomain.UNSPECIFIED
    external_ids: list[ExternalId] = field(default_factory=list)


@dataclass(slots=True)
class EpisodeRef:
    """Canonical episode identifier (``suyori.common.v1.EpisodeRef``)."""

    canonical_episode_id: str = ""
    canonical_media_id: str = ""
    kind: EpisodeKind = EpisodeKind.UNSPECIFIED
    season_number: int | None = None
    episode_number: int = 0
    absolute_number: int | None = None
    external_ids: list[ExternalId] = field(default_factory=list)


@dataclass(slots=True)
class PageRequest:
    """Cursor pagination request (``suyori.common.v1.PageRequest``)."""

    page_size: int = 0
    page_token: str = ""


@dataclass(slots=True)
class PageResponse:
    """Cursor pagination response (``suyori.common.v1.PageResponse``)."""

    next_page_token: str = ""
    total_size: int | None = None


@dataclass(slots=True)
class PluginManifest:
    """Static plugin descriptor (``suyori.plugin.v1.PluginManifest``)."""

    id: str = ""
    name: str = ""
    version: str = ""
    contract_version: str = CONTRACT_VERSION
    license_spdx: str = ""
    categories: list[PluginCategory] = field(default_factory=list)
    supported_domains: list[MediaDomain] = field(default_factory=list)
    egress_hosts_hint: list[str] = field(default_factory=list)
    supports_batching: bool = False


@dataclass(slots=True)
class HealthReport:
    """Plugin health report mapping to ``suyori.plugin.v1.HealthCheckResponse``."""

    state: HealthState = HealthState.HEALTHY
    message: str = ""
    checked_at: str | None = None
    details: dict[str, str] = field(default_factory=dict)

    @classmethod
    def healthy(
        cls,
        message: str = "ok",
        details: Mapping[str, str] | None = None,
    ) -> HealthReport:
        """Construct a healthy report."""
        return cls(
            state=HealthState.HEALTHY,
            message=message,
            details=dict(details) if details else {},
        )

    @classmethod
    def degraded(
        cls,
        message: str,
        details: Mapping[str, str] | None = None,
    ) -> HealthReport:
        """Construct a degraded report."""
        return cls(
            state=HealthState.DEGRADED,
            message=message,
            details=dict(details) if details else {},
        )

    @classmethod
    def unhealthy(
        cls,
        message: str,
        details: Mapping[str, str] | None = None,
    ) -> HealthReport:
        """Construct an unhealthy report."""
        return cls(
            state=HealthState.UNHEALTHY,
            message=message,
            details=dict(details) if details else {},
        )

    def with_detail(self, key: str, value: str) -> HealthReport:
        """Attach a non-secret diagnostic key/value entry and return ``self``."""
        self.details[str(key)] = str(value)
        return self


@dataclass(slots=True)
class ConfigValidation:
    """Result of ``ValidateConfig`` mapping to ``suyori.plugin.v1.ValidateConfigResponse``."""

    valid: bool = True
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.errors:
            self.valid = False

    @classmethod
    def ok(cls, warnings: list[str] | None = None) -> ConfigValidation:
        """Return a valid configuration validation result."""
        return cls(valid=True, errors=[], warnings=list(warnings) if warnings else [])

    @classmethod
    def invalid(
        cls,
        *errors: str,
        warnings: list[str] | None = None,
    ) -> ConfigValidation:
        """Return an invalid configuration validation result."""
        return cls(
            valid=False,
            errors=list(errors),
            warnings=list(warnings) if warnings else [],
        )

    def with_error(self, error: str) -> ConfigValidation:
        """Add a validation error and mark the configuration invalid."""
        self.errors.append(error)
        self.valid = False
        return self

    def with_warning(self, warning: str) -> ConfigValidation:
        """Add a non-fatal validation warning."""
        self.warnings.append(warning)
        return self


@dataclass(slots=True)
class RateLimitBucket:
    """Provider rate-limit budget bucket (``suyori.plugin.v1.RateLimitBucket``)."""

    bucket_name: str = ""
    limit: int = 0
    remaining: int = 0
    reset_at: str | None = None


@dataclass(slots=True)
class ClientCapabilities:
    """Client playback capabilities (``suyori.common.v1.ClientCapabilities``)."""

    client_id: str = ""
    platform: str = ""
    player_engine: str = ""
    direct_containers: list[str] = field(default_factory=list)
    video_codecs: list[str] = field(default_factory=list)
    audio_codecs: list[str] = field(default_factory=list)
    subtitle_formats: list[str] = field(default_factory=list)
    hdr_profiles: list[HdrProfile] = field(default_factory=list)
    max_height: int = 0
    max_audio_channels: int = 0
    supports_embedded_fonts: bool = False
    supports_chapters: bool = False
    supports_direct_redirect: bool = False


@dataclass(slots=True)
class FallbackDecision:
    """Individual candidate or strategy evaluation step in a playback trace."""

    step: str = ""
    candidate_id: str = ""
    outcome: str = ""
    reason: str = ""


@dataclass(slots=True)
class FallbackTrace:
    """Playback resolution trace (``suyori.common.v1.FallbackTrace``)."""

    trace_id: str = ""
    selected_mode: DeliveryMode = DeliveryMode.UNSPECIFIED
    selected_source_plugin_id: str = ""
    transform_worker_plugin_id: str = ""
    decisions: list[FallbackDecision] = field(default_factory=list)
    evaluated_at: str | None = None


@dataclass(slots=True)
class LibraryEntry:
    """Canonical per-profile library entry (``suyori.api.v1.LibraryEntry``)."""

    profile_id: str = ""
    media: CanonicalRef | None = None
    status: WatchStatus = WatchStatus.UNSPECIFIED
    progress_count: int = 0
    watched_episode_ids: list[str] = field(default_factory=list)
    rewatch_count: int = 0
    score_normalized: int | None = None
    started_at: str | None = None
    completed_at: str | None = None
    updated_at: str | None = None
    notes: str = ""
    is_private: bool = False
    custom_lists: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# ProtoJSON Serialization / Deserialization Helpers
# ---------------------------------------------------------------------------


def to_proto_json(value: Any, *, omit_none: bool = True) -> Any:
    """Convert dataclasses, enums, datetimes, bytes, and containers to ProtoJSON structures.

    Dataclass field names are encoded in Proto3 ``lowerCamelCase``; dictionary keys
    (such as ``map<string, string>`` and ``google.protobuf.Struct`` payloads) are
    preserved verbatim.
    """
    if value is None:
        return None
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, datetime):
        return format_rfc3339(value)
    if isinstance(value, (bytes, bytearray)):
        return base64.b64encode(bytes(value)).decode("ascii")
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        encoded: dict[str, Any] = {}
        for f in dataclasses.fields(value):
            raw = getattr(value, f.name)
            if omit_none and raw is None:
                continue
            encoded[snake_to_camel(f.name)] = to_proto_json(raw, omit_none=omit_none)
        return encoded
    if isinstance(value, Mapping):
        return {
            str(k): to_proto_json(v, omit_none=omit_none)
            for k, v in value.items()
            if not (omit_none and v is None)
        }
    if isinstance(value, (list, tuple)):
        return [to_proto_json(item, omit_none=omit_none) for item in value]
    if isinstance(value, (str, int, float, bool)):
        return value
    raise TypeError(f"Unsupported type for ProtoJSON serialization: {type(value).__name__}")


def _unwrap_optional(annotation: Any) -> tuple[Any, bool]:
    origin = get_origin(annotation)
    if origin in (Union, types.UnionType):
        args = [arg for arg in get_args(annotation) if arg is not type(None)]
        is_optional = len(args) < len(get_args(annotation))
        if len(args) == 1:
            return args[0], is_optional
    return annotation, False


def _coerce_enum(enum_cls: type[Enum], raw: Any, field_name: str) -> Enum:
    if isinstance(raw, enum_cls):
        return raw
    if isinstance(raw, bool):
        raise ValueError(f"invalid enum value for {field_name}: {raw!r}")
    if isinstance(raw, str):
        try:
            return enum_cls(raw)
        except ValueError:
            if raw in enum_cls.__members__:
                return enum_cls[raw]
            raise ValueError(f"invalid {enum_cls.__name__} value for {field_name}: {raw!r}") from None
    if isinstance(raw, int):
        members = list(enum_cls)
        if 0 <= raw < len(members):
            return members[raw]
        raise ValueError(f"out-of-range {enum_cls.__name__} value for {field_name}: {raw!r}")
    raise ValueError(f"expected {enum_cls.__name__} for {field_name}, got {type(raw).__name__}")


def _coerce_value(annotation: Any, raw: Any, field_name: str) -> Any:
    target, is_optional = _unwrap_optional(annotation)
    if raw is None:
        if is_optional or target is Any:
            return None
        raise ValueError(f"field {field_name!r} cannot be null")

    if target is Any:
        return raw

    if isinstance(target, type) and issubclass(target, Enum):
        return _coerce_enum(target, raw, field_name)

    if isinstance(target, type) and dataclasses.is_dataclass(target):
        if not isinstance(raw, Mapping):
            raise ValueError(f"expected object for {field_name!r}, got {type(raw).__name__}")
        return from_proto_json(target, raw)

    origin = get_origin(target)
    if origin is list:
        (item_type,) = get_args(target) or (Any,)
        if not isinstance(raw, list):
            raise ValueError(f"expected list for {field_name!r}, got {type(raw).__name__}")
        return [_coerce_value(item_type, item, f"{field_name}[{idx}]") for idx, item in enumerate(raw)]

    if origin in (dict, Mapping):
        args = get_args(target)
        key_type = args[0] if len(args) >= 1 else str
        val_type = args[1] if len(args) >= 2 else Any
        if not isinstance(raw, Mapping):
            raise ValueError(f"expected object for {field_name!r}, got {type(raw).__name__}")
        return {
            _coerce_value(key_type, k, f"{field_name}.<key>"): _coerce_value(
                val_type, v, f"{field_name}[{k!r}]"
            )
            for k, v in raw.items()
        }

    if target is bool:
        if not isinstance(raw, bool):
            raise ValueError(f"expected bool for {field_name!r}, got {type(raw).__name__}")
        return raw

    if target is int:
        if isinstance(raw, bool):
            raise ValueError(f"expected int for {field_name!r}, got bool")
        if isinstance(raw, int):
            return raw
        if isinstance(raw, str) and raw.strip():
            try:
                return int(raw.strip(), 10)
            except ValueError as exc:
                raise ValueError(f"invalid integer string for {field_name!r}: {raw!r}") from exc
        raise ValueError(f"expected int for {field_name!r}, got {type(raw).__name__}")

    if target is float:
        if isinstance(raw, bool):
            raise ValueError(f"expected float for {field_name!r}, got bool")
        if isinstance(raw, (int, float)):
            return float(raw)
        if isinstance(raw, str):
            try:
                return float(raw)
            except ValueError as exc:
                raise ValueError(f"invalid float string for {field_name!r}: {raw!r}") from exc
        raise ValueError(f"expected float for {field_name!r}, got {type(raw).__name__}")

    if target is str:
        if not isinstance(raw, str):
            raise ValueError(f"expected str for {field_name!r}, got {type(raw).__name__}")
        return raw

    if target is bytes:
        if isinstance(raw, (bytes, bytearray)):
            return bytes(raw)
        if isinstance(raw, str):
            try:
                return base64.b64decode(raw, validate=True)
            except Exception as exc:
                raise ValueError(f"invalid base64 bytes for {field_name!r}") from exc
        raise ValueError(f"expected base64 str for {field_name!r}, got {type(raw).__name__}")

    if target is datetime:
        if isinstance(raw, datetime):
            return raw
        if isinstance(raw, str):
            return parse_rfc3339(raw)
        raise ValueError(f"expected RFC 3339 timestamp string for {field_name!r}")

    return raw


def from_proto_json(cls: type[T], data: Mapping[str, Any] | str | bytes) -> T:
    """Deserialize a ProtoJSON mapping (or JSON string/bytes) into dataclass ``cls``.

    Accepts both canonical ProtoJSON ``lowerCamelCase`` and ``snake_case`` field names.
    """
    if not dataclasses.is_dataclass(cls) or not isinstance(cls, type):
        raise TypeError(f"from_proto_json target must be a dataclass type, got {cls!r}")

    if isinstance(data, (str, bytes, bytearray)):
        parsed = json.loads(data)
    else:
        parsed = data

    if not isinstance(parsed, Mapping):
        raise ValueError(f"expected JSON object for {cls.__name__}, got {type(parsed).__name__}")

    hints = get_type_hints(cls)
    kwargs: dict[str, Any] = {}
    for f in dataclasses.fields(cls):
        camel_key = snake_to_camel(f.name)
        if camel_key in parsed:
            raw_val = parsed[camel_key]
            present = True
        elif f.name in parsed:
            raw_val = parsed[f.name]
            present = True
        else:
            raw_val = None
            present = False

        if not present:
            if (
                f.default is dataclasses.MISSING
                and f.default_factory is dataclasses.MISSING
            ):
                raise ValueError(f"missing required field {camel_key!r} for {cls.__name__}")
            continue

        field_type = hints.get(f.name, Any)
        if raw_val is None and (
            f.default is not dataclasses.MISSING
            or f.default_factory is not dataclasses.MISSING
        ):
            _, is_opt = _unwrap_optional(field_type)
            if not is_opt:
                continue
        kwargs[f.name] = _coerce_value(field_type, raw_val, f"{cls.__name__}.{f.name}")

    return cls(**kwargs)
