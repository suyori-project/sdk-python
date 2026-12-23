"""Generated Proto3 models for ``suyori.common.v1``.

Source commit: fd0e4a07cb4e943094840082f6550bc8bb3d1f28
Do not edit by hand; regenerate via ``python3 scripts/generate.py``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class AnimeFormat(StrEnum):
    UNSPECIFIED = "ANIME_FORMAT_UNSPECIFIED"
    TV = "ANIME_FORMAT_TV"
    MOVIE = "ANIME_FORMAT_MOVIE"
    OVA = "ANIME_FORMAT_OVA"
    ONA = "ANIME_FORMAT_ONA"
    SPECIAL = "ANIME_FORMAT_SPECIAL"
    MUSIC = "ANIME_FORMAT_MUSIC"


class CacheState(StrEnum):
    UNSPECIFIED = "CACHE_STATE_UNSPECIFIED"
    QUEUED = "CACHE_STATE_QUEUED"
    CACHING = "CACHE_STATE_CACHING"
    READY = "CACHE_STATE_READY"
    FAILED = "CACHE_STATE_FAILED"


class CircuitBreakerState(StrEnum):
    UNSPECIFIED = "CIRCUIT_BREAKER_STATE_UNSPECIFIED"
    CLOSED = "CIRCUIT_BREAKER_STATE_CLOSED"
    HALF_OPEN = "CIRCUIT_BREAKER_STATE_HALF_OPEN"
    OPEN = "CIRCUIT_BREAKER_STATE_OPEN"


class ConflictPolicy(StrEnum):
    UNSPECIFIED = "CONFLICT_POLICY_UNSPECIFIED"
    NON_REGRESSIVE_MERGE = "CONFLICT_POLICY_NON_REGRESSIVE_MERGE"
    PREFER_LOCAL = "CONFLICT_POLICY_PREFER_LOCAL"
    PREFER_REMOTE = "CONFLICT_POLICY_PREFER_REMOTE"
    MANUAL_REVIEW = "CONFLICT_POLICY_MANUAL_REVIEW"


class DeliveryMode(StrEnum):
    UNSPECIFIED = "DELIVERY_MODE_UNSPECIFIED"
    DIRECT_REDIRECT = "DELIVERY_MODE_DIRECT_REDIRECT"
    DIRECT_STREAM = "DELIVERY_MODE_DIRECT_STREAM"
    LOSSLESS_REMUX = "DELIVERY_MODE_LOSSLESS_REMUX"
    AUDIO_TRANSCODE = "DELIVERY_MODE_AUDIO_TRANSCODE"
    VIDEO_TRANSCODE = "DELIVERY_MODE_VIDEO_TRANSCODE"


class DolbyVisionProfile(StrEnum):
    UNSPECIFIED = "DOLBY_VISION_PROFILE_UNSPECIFIED"
    DV_ONLY = "DOLBY_VISION_PROFILE_DV_ONLY"
    DV_HDR10 = "DOLBY_VISION_PROFILE_DV_HDR10"


class EpisodeKind(StrEnum):
    UNSPECIFIED = "EPISODE_KIND_UNSPECIFIED"
    REGULAR = "EPISODE_KIND_REGULAR"
    SPECIAL = "EPISODE_KIND_SPECIAL"
    CREDIT = "EPISODE_KIND_CREDIT"
    TRAILER = "EPISODE_KIND_TRAILER"
    PARODY = "EPISODE_KIND_PARODY"
    OTHER = "EPISODE_KIND_OTHER"


class HardwareAccelKind(StrEnum):
    UNSPECIFIED = "HARDWARE_ACCEL_KIND_UNSPECIFIED"
    NONE = "HARDWARE_ACCEL_KIND_NONE"
    QSV = "HARDWARE_ACCEL_KIND_QSV"
    VAAPI = "HARDWARE_ACCEL_KIND_VAAPI"
    NVENC = "HARDWARE_ACCEL_KIND_NVENC"


class HdrProfile(StrEnum):
    UNSPECIFIED = "HDR_PROFILE_UNSPECIFIED"
    SDR = "HDR_PROFILE_SDR"
    HDR10 = "HDR_PROFILE_HDR10"
    HDR10_PLUS = "HDR_PROFILE_HDR10_PLUS"
    DOLBY_VISION = "HDR_PROFILE_DOLBY_VISION"
    HLG = "HDR_PROFILE_HLG"


class HealthState(StrEnum):
    UNSPECIFIED = "HEALTH_STATE_UNSPECIFIED"
    HEALTHY = "HEALTH_STATE_HEALTHY"
    DEGRADED = "HEALTH_STATE_DEGRADED"
    UNHEALTHY = "HEALTH_STATE_UNHEALTHY"


class MediaDomain(StrEnum):
    UNSPECIFIED = "MEDIA_DOMAIN_UNSPECIFIED"
    ANIME = "MEDIA_DOMAIN_ANIME"
    SHOW = "MEDIA_DOMAIN_SHOW"
    MOVIE = "MEDIA_DOMAIN_MOVIE"


class RelationType(StrEnum):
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


class ReleaseStatus(StrEnum):
    UNSPECIFIED = "RELEASE_STATUS_UNSPECIFIED"
    RELEASING = "RELEASE_STATUS_RELEASING"
    FINISHED = "RELEASE_STATUS_FINISHED"
    NOT_YET_RELEASED = "RELEASE_STATUS_NOT_YET_RELEASED"
    CANCELLED = "RELEASE_STATUS_CANCELLED"
    HIATUS = "RELEASE_STATUS_HIATUS"


class SyncRole(StrEnum):
    UNSPECIFIED = "SYNC_ROLE_UNSPECIFIED"
    BIDIRECTIONAL = "SYNC_ROLE_BIDIRECTIONAL"
    PUSH_ONLY = "SYNC_ROLE_PUSH_ONLY"
    PULL_ONLY = "SYNC_ROLE_PULL_ONLY"


class WatchStatus(StrEnum):
    UNSPECIFIED = "WATCH_STATUS_UNSPECIFIED"
    WATCHING = "WATCH_STATUS_WATCHING"
    REWATCHING = "WATCH_STATUS_REWATCHING"
    PAUSED = "WATCH_STATUS_PAUSED"
    COMPLETED = "WATCH_STATUS_COMPLETED"
    PLAN_TO_WATCH = "WATCH_STATUS_PLAN_TO_WATCH"
    DROPPED = "WATCH_STATUS_DROPPED"


@dataclass(slots=True)
class Artwork:
    kind: str = ""
    url: str = ""
    width: int | None = None
    height: int | None = None
    language: str = ""
    source_plugin_id: str = ""


@dataclass(slots=True)
class CacheProgress:
    state: CacheState = CacheState.UNSPECIFIED
    progress_percent: int | None = None
    retry_after_seconds: int = 0


@dataclass(slots=True)
class CanonicalRef:
    canonical_id: str = ""
    domain: MediaDomain = MediaDomain.UNSPECIFIED
    external_ids: list[ExternalId] = field(default_factory=list)


@dataclass(slots=True)
class ClientCapabilities:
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
    supports_custom_headers: bool = False
    max_bit_depth: int = 0
    supports_webgpu: bool = False
    supplemental_video_codecs: list[str] = field(default_factory=list)
    supplemental_audio_codecs: list[str] = field(default_factory=list)
    supported_subtitle_renderers: list[str] = field(default_factory=list)
    supports_tone_mapping: bool = False


@dataclass(slots=True)
class EpisodeRef:
    canonical_episode_id: str = ""
    canonical_media_id: str = ""
    kind: EpisodeKind = EpisodeKind.UNSPECIFIED
    season_number: int | None = None
    episode_number: int | None = None
    absolute_number: int | None = None
    external_ids: list[ExternalId] = field(default_factory=list)


@dataclass(slots=True)
class ExternalId:
    provider: str = ""
    domain: MediaDomain = MediaDomain.UNSPECIFIED
    value: str = ""
    confidence: float = 0.0
    source_plugin_id: str = ""
    globally_unique_episode_id: bool = False


@dataclass(slots=True)
class FallbackDecision:
    step: str = ""
    candidate_id: str = ""
    outcome: str = ""
    reason: str = ""


@dataclass(slots=True)
class FallbackTrace:
    trace_id: str = ""
    selected_mode: DeliveryMode = DeliveryMode.UNSPECIFIED
    selected_source_plugin_id: str = ""
    transform_worker_plugin_id: str = ""
    decisions: list[FallbackDecision] = field(default_factory=list)
    evaluated_at: str | None = None


@dataclass(slots=True)
class LocalizedText:
    language: str = ""
    value: str = ""


@dataclass(slots=True)
class PageRequest:
    page_size: int = 0
    page_token: str = ""


@dataclass(slots=True)
class PageResponse:
    next_page_token: str = ""
    total_size: int | None = None
