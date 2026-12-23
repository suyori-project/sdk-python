"""Generated Proto3 models for ``suyori.plugin.v1``.

Source commit: fd0e4a07cb4e943094840082f6550bc8bb3d1f28
Do not edit by hand; regenerate via ``python3 scripts/generate.py``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from . import common_v1


class AvailabilityState(StrEnum):
    UNSPECIFIED = "AVAILABILITY_STATE_UNSPECIFIED"
    INSTANT_CACHED = "AVAILABILITY_STATE_INSTANT_CACHED"
    ON_DEMAND_STREAMABLE = "AVAILABILITY_STATE_ON_DEMAND_STREAMABLE"
    UNCACHED_DOWNLOAD_REQUIRED = "AVAILABILITY_STATE_UNCACHED_DOWNLOAD_REQUIRED"
    UNAVAILABLE = "AVAILABILITY_STATE_UNAVAILABLE"


class MediaSegmentKind(StrEnum):
    UNSPECIFIED = "MEDIA_SEGMENT_KIND_UNSPECIFIED"
    INTRO = "MEDIA_SEGMENT_KIND_INTRO"
    OUTRO = "MEDIA_SEGMENT_KIND_OUTRO"
    RECAP = "MEDIA_SEGMENT_KIND_RECAP"
    PREVIEW = "MEDIA_SEGMENT_KIND_PREVIEW"
    CREDITS = "MEDIA_SEGMENT_KIND_CREDITS"


class PluginCategory(StrEnum):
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


class ReleaseProtocol(StrEnum):
    UNSPECIFIED = "RELEASE_PROTOCOL_UNSPECIFIED"
    BITTORRENT = "RELEASE_PROTOCOL_BITTORRENT"
    USENET_NZB = "RELEASE_PROTOCOL_USENET_NZB"
    HTTP_DIRECT = "RELEASE_PROTOCOL_HTTP_DIRECT"
    STORAGE_PATH = "RELEASE_PROTOCOL_STORAGE_PATH"


@dataclass(slots=True)
class AnalyzeCandidatesRequest:
    media: common_v1.CanonicalRef | None = None
    episode: common_v1.EpisodeRef | None = None
    candidates: list[ReleaseCandidate] = field(default_factory=list)


@dataclass(slots=True)
class AnalyzeCandidatesResponse:
    signals: list[CandidateSignal] = field(default_factory=list)


@dataclass(slots=True)
class BatchGetMediaMetadataRequest:
    external_ids: list[common_v1.ExternalId] = field(default_factory=list)
    preferred_languages: list[str] = field(default_factory=list)


@dataclass(slots=True)
class BatchGetMediaMetadataResponse:
    items: list[MediaMetadata] = field(default_factory=list)


@dataclass(slots=True)
class BatchResolveIdsRequest:
    sources: list[common_v1.ExternalId] = field(default_factory=list)
    target_providers: list[str] = field(default_factory=list)


@dataclass(slots=True)
class BatchResolveIdsResponse:
    results: list[IdMappingResult] = field(default_factory=list)


@dataclass(slots=True)
class CandidateAvailability:
    candidate_id: str = ""
    state: AvailabilityState = AvailabilityState.UNSPECIFIED
    matched_file_names: list[str] = field(default_factory=list)
    matched_file_size_bytes: int | None = None
    cache_progress: common_v1.CacheProgress | None = None


@dataclass(slots=True)
class CandidateSignal:
    candidate_id: str = ""
    signal_key: str = ""
    tier: str = ""
    score_delta_hint: int = 0
    badges: list[str] = field(default_factory=list)
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class CatalogDescriptor:
    catalog_id: str = ""
    title: str = ""
    domain: common_v1.MediaDomain = common_v1.MediaDomain.UNSPECIFIED
    filter_keys: list[str] = field(default_factory=list)
    recommended_ttl_seconds: int = 0


@dataclass(slots=True)
class CatalogEntry:
    external_id: common_v1.ExternalId | None = None
    score_hint: float | None = None
    reason: str = ""


@dataclass(slots=True)
class ChapterMark:
    title: str = ""
    start_seconds: float = 0.0
    end_seconds: float = 0.0


@dataclass(slots=True)
class CheckAvailabilityRequest:
    candidates: list[ReleaseCandidate] = field(default_factory=list)
    episode: common_v1.EpisodeRef | None = None


@dataclass(slots=True)
class CheckAvailabilityResponse:
    items: list[CandidateAvailability] = field(default_factory=list)


@dataclass(slots=True)
class ClearPresenceRequest:
    profile_id: str = ""


@dataclass(slots=True)
class ClearPresenceResponse:
    pass


@dataclass(slots=True)
class CompleteAuthorizationRequest:
    code: str = ""
    redirect_uri: str = ""
    code_verifier: str = ""
    expected_nonce: str = ""


@dataclass(slots=True)
class CompleteAuthorizationResponse:
    principal: IdentityPrincipal | None = None
    access_token: str = ""
    refresh_token: str = ""
    expires_at: str | None = None


@dataclass(slots=True)
class DeleteRemoteEntriesRequest:
    auth: TrackerAuthContext | None = None
    external_ids: list[common_v1.ExternalId] = field(default_factory=list)


@dataclass(slots=True)
class DeleteRemoteEntriesResponse:
    deleted_external_ids: list[str] = field(default_factory=list)


@dataclass(slots=True)
class EnrichmentCapabilities:
    supported_domains: list[common_v1.MediaDomain] = field(default_factory=list)
    supported_segment_kinds: list[MediaSegmentKind] = field(default_factory=list)
    supports_segments: bool = False
    supports_chapters: bool = False
    supports_trickplay: bool = False


@dataclass(slots=True)
class EpisodeMetadata:
    episode_ref: common_v1.EpisodeRef | None = None
    titles: list[common_v1.LocalizedText] = field(default_factory=list)
    synopses: list[common_v1.LocalizedText] = field(default_factory=list)
    aired_at: str | None = None
    runtime_seconds: int | None = None
    artwork: list[common_v1.Artwork] = field(default_factory=list)
    still_url: str | None = None
    is_filler: bool | None = None
    is_recap: bool | None = None


@dataclass(slots=True)
class EpisodeOffsetRule:
    target_external_id: common_v1.ExternalId | None = None
    target_season: int | None = None
    source_episode_start: int = 0
    source_episode_end: int | None = None
    episode_offset: int = 0


@dataclass(slots=True)
class ExchangeTrackerOAuthRequest:
    code: str = ""
    redirect_uri: str = ""
    flow_context: bytes = b""


@dataclass(slots=True)
class ExchangeTrackerOAuthResponse:
    auth: TrackerAuthContext | None = None


@dataclass(slots=True)
class FetchCatalogRequest:
    catalog_id: str = ""
    filters: dict[str, str] = field(default_factory=dict)
    page: common_v1.PageRequest | None = None


@dataclass(slots=True)
class FetchCatalogResponse:
    entries: list[CatalogEntry] = field(default_factory=list)
    page: common_v1.PageResponse | None = None


@dataclass(slots=True)
class FetchReleasePayloadRequest:
    candidate_id: str = ""
    payload_uri: str = ""


@dataclass(slots=True)
class FetchReleasePayloadResponse:
    content_type: str = ""
    payload: bytes = b""
    filename: str = ""


@dataclass(slots=True)
class FetchRulePackRequest:
    pack_id: str = ""


@dataclass(slots=True)
class FetchRulePackResponse:
    descriptor: RulePackDescriptor | None = None
    format: str = ""
    content: bytes = b""


@dataclass(slots=True)
class FetchSubtitleRequest:
    track_id: str = ""


@dataclass(slots=True)
class FetchSubtitleResponse:
    format: str = ""
    content_type: str = ""
    payload: bytes = b""


@dataclass(slots=True)
class GenerateTrickplayRequest:
    source_stream: MediaStreamDescriptor | None = None
    interval_seconds: int | None = None
    tile_width: int | None = None
    tile_height: int | None = None


@dataclass(slots=True)
class GenerateTrickplayResponse:
    transform_session_id: str = ""
    trickplay: TrickplaySheet | None = None
    expires_at: str | None = None


@dataclass(slots=True)
class GetActivityWatermarkRequest:
    auth: TrackerAuthContext | None = None
    domains: list[common_v1.MediaDomain] = field(default_factory=list)


@dataclass(slots=True)
class GetActivityWatermarkResponse:
    watermark: str = ""
    checked_at: str | None = None


@dataclass(slots=True)
class GetChaptersRequest:
    media: common_v1.CanonicalRef | None = None
    episode: common_v1.EpisodeRef | None = None
    stream_url: str = ""
    required_headers: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class GetChaptersResponse:
    chapters: list[ChapterMark] = field(default_factory=list)


@dataclass(slots=True)
class GetDatasetRevisionRequest:
    pass


@dataclass(slots=True)
class GetDatasetRevisionResponse:
    revision: str = ""
    total_mappings: int = 0


@dataclass(slots=True)
class GetEnrichmentCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetEnrichmentCapabilitiesResponse:
    capabilities: EnrichmentCapabilities | None = None


@dataclass(slots=True)
class GetEpisodesMetadataRequest:
    external_id: common_v1.ExternalId | None = None
    season_number: int | None = None
    preferred_languages: list[str] = field(default_factory=list)


@dataclass(slots=True)
class GetEpisodesMetadataResponse:
    episodes: list[EpisodeMetadata] = field(default_factory=list)


@dataclass(slots=True)
class GetIdentityCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetIdentityCapabilitiesResponse:
    capabilities: IdentityCapabilities | None = None


@dataclass(slots=True)
class GetImportExportCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetImportExportCapabilitiesResponse:
    capabilities: ImportExportCapabilities | None = None


@dataclass(slots=True)
class GetIndexerCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetIndexerCapabilitiesResponse:
    capabilities: IndexerCapabilities | None = None


@dataclass(slots=True)
class GetLibraryCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetLibraryCapabilitiesResponse:
    capabilities: LibraryCapabilities | None = None


@dataclass(slots=True)
class GetManifestRequest:
    pass


@dataclass(slots=True)
class GetManifestResponse:
    manifest: PluginManifest | None = None


@dataclass(slots=True)
class GetMappingCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetMappingCapabilitiesResponse:
    capabilities: MappingCapabilities | None = None


@dataclass(slots=True)
class GetMediaMetadataRequest:
    external_id: common_v1.ExternalId | None = None
    preferred_languages: list[str] = field(default_factory=list)


@dataclass(slots=True)
class GetMediaMetadataResponse:
    metadata: MediaMetadata | None = None


@dataclass(slots=True)
class GetMetadataCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetMetadataCapabilitiesResponse:
    capabilities: MetadataCapabilities | None = None


@dataclass(slots=True)
class GetNotificationCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetNotificationCapabilitiesResponse:
    capabilities: NotificationCapabilities | None = None


@dataclass(slots=True)
class GetPlaybackSegmentsRequest:
    media: common_v1.CanonicalRef | None = None
    episode: common_v1.EpisodeRef | None = None
    duration_seconds: float | None = None


@dataclass(slots=True)
class GetPlaybackSegmentsResponse:
    segments: list[MediaSegment] = field(default_factory=list)


@dataclass(slots=True)
class GetPresenceCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetPresenceCapabilitiesResponse:
    capabilities: PresenceCapabilities | None = None


@dataclass(slots=True)
class GetRateLimitStatusRequest:
    pass


@dataclass(slots=True)
class GetRateLimitStatusResponse:
    buckets: list[RateLimitBucket] = field(default_factory=list)


@dataclass(slots=True)
class GetRecommendationCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetRecommendationCapabilitiesResponse:
    capabilities: RecommendationCapabilities | None = None


@dataclass(slots=True)
class GetRecommendationsRequest:
    domain: common_v1.MediaDomain = common_v1.MediaDomain.UNSPECIFIED
    seeds: list[RecommendationSeed] = field(default_factory=list)
    page: common_v1.PageRequest | None = None


@dataclass(slots=True)
class GetRecommendationsResponse:
    recommendations: list[CatalogEntry] = field(default_factory=list)
    page: common_v1.PageResponse | None = None


@dataclass(slots=True)
class GetReleaseIntelligenceCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetReleaseIntelligenceCapabilitiesResponse:
    capabilities: ReleaseIntelligenceCapabilities | None = None


@dataclass(slots=True)
class GetSourceCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetSourceCapabilitiesResponse:
    capabilities: SourceCapabilities | None = None


@dataclass(slots=True)
class GetStorageCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetStorageCapabilitiesResponse:
    capabilities: StorageCapabilities | None = None


@dataclass(slots=True)
class GetStorageDirectUrlRequest:
    item_id: str = ""
    ttl_seconds: int = 0


@dataclass(slots=True)
class GetStorageDirectUrlResponse:
    url: str = ""
    headers: dict[str, str] = field(default_factory=dict)
    expires_at: str | None = None


@dataclass(slots=True)
class GetSubtitleCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetSubtitleCapabilitiesResponse:
    capabilities: SubtitleCapabilities | None = None


@dataclass(slots=True)
class GetTransformCapabilitiesRequest:
    pass


@dataclass(slots=True)
class GetTransformCapabilitiesResponse:
    capabilities: TransformCapabilities | None = None


@dataclass(slots=True)
class GetTrickplayRequest:
    media: common_v1.CanonicalRef | None = None
    episode: common_v1.EpisodeRef | None = None
    stream_url: str = ""
    required_headers: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class GetTrickplayResponse:
    sheet: TrickplaySheet | None = None


@dataclass(slots=True)
class HandleScimRequest:
    method: str = ""
    path: str = ""
    body: bytes = b""
    headers: dict[str, str] = field(default_factory=dict)
    query_string: str = ""


@dataclass(slots=True)
class HandleScimResponse:
    status_code: int = 0
    body: bytes = b""
    upserted_principals: list[IdentityPrincipal] = field(default_factory=list)
    deactivated_subjects: list[str] = field(default_factory=list)
    headers: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class HealthCheckRequest:
    pass


@dataclass(slots=True)
class HealthCheckResponse:
    state: common_v1.HealthState = common_v1.HealthState.UNSPECIFIED
    message: str = ""
    checked_at: str | None = None
    details: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class IdMappingResult:
    source: common_v1.ExternalId | None = None
    resolved: list[common_v1.ExternalId] = field(default_factory=list)
    episode_rules: list[EpisodeOffsetRule] = field(default_factory=list)


@dataclass(slots=True)
class IdentityCapabilities:
    supports_oidc_pkce: bool = False
    supports_device_flow: bool = False
    supports_inbound_scim: bool = False
    supports_trusted_headers: bool = False
    supports_personal_access_tokens: bool = False
    supports_group_claims: bool = False


@dataclass(slots=True)
class IdentityPrincipal:
    external_subject: str = ""
    username: str = ""
    display_name: str = ""
    email: str = ""
    active: bool = False
    groups: list[str] = field(default_factory=list)
    claims: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class ImportExportCapabilities:
    import_formats: list[str] = field(default_factory=list)
    export_formats: list[str] = field(default_factory=list)


@dataclass(slots=True)
class IndexerCapabilities:
    supported_domains: list[common_v1.MediaDomain] = field(default_factory=list)
    supported_protocols: list[ReleaseProtocol] = field(default_factory=list)
    supported_id_providers: list[str] = field(default_factory=list)
    supports_episode_filter: bool = False
    supports_season_packs: bool = False


@dataclass(slots=True)
class LibraryCapabilities:
    supported_domains: list[common_v1.MediaDomain] = field(default_factory=list)
    supported_statuses: list[common_v1.WatchStatus] = field(default_factory=list)
    supports_pull: bool = False
    supports_push: bool = False
    supports_delete: bool = False
    supports_delta_cursor: bool = False
    supports_activity_watermark: bool = False
    supports_episode_granularity: bool = False
    supports_rewatch_count: bool = False
    supports_notes: bool = False
    supports_custom_lists: bool = False
    supports_private_flag: bool = False
    supports_oauth_linking: bool = False
    score_max: int = 0
    score_step: float = 0.0
    native_id_provider: str = ""
    supported_id_providers: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ListCatalogDefinitionsRequest:
    pass


@dataclass(slots=True)
class ListCatalogDefinitionsResponse:
    catalogs: list[CatalogDescriptor] = field(default_factory=list)


@dataclass(slots=True)
class ListRemoteDeltaRequest:
    auth: TrackerAuthContext | None = None
    domain: common_v1.MediaDomain = common_v1.MediaDomain.UNSPECIFIED
    since_cursor: str = ""
    page_token: str = ""


@dataclass(slots=True)
class ListRemoteDeltaResponse:
    upserted: list[RemoteLibraryEntry] = field(default_factory=list)
    deleted: list[common_v1.ExternalId] = field(default_factory=list)
    next_cursor: str = ""
    is_full_snapshot: bool = False
    next_page_token: str = ""


@dataclass(slots=True)
class ListRemoteEntriesRequest:
    auth: TrackerAuthContext | None = None
    domain: common_v1.MediaDomain = common_v1.MediaDomain.UNSPECIFIED
    page: common_v1.PageRequest | None = None


@dataclass(slots=True)
class ListRemoteEntriesResponse:
    entries: list[RemoteLibraryEntry] = field(default_factory=list)
    page: common_v1.PageResponse | None = None
    watermark: str = ""


@dataclass(slots=True)
class ListRulePacksRequest:
    pass


@dataclass(slots=True)
class ListRulePacksResponse:
    packs: list[RulePackDescriptor] = field(default_factory=list)


@dataclass(slots=True)
class ListStorageItemsRequest:
    prefix: str = ""
    page: common_v1.PageRequest | None = None


@dataclass(slots=True)
class ListStorageItemsResponse:
    items: list[StorageItem] = field(default_factory=list)
    page: common_v1.PageResponse | None = None


@dataclass(slots=True)
class MappingCapabilities:
    supported_domains: list[common_v1.MediaDomain] = field(default_factory=list)
    providers: list[str] = field(default_factory=list)
    supports_episode_offsets: bool = False
    max_batch_size: int = 0


@dataclass(slots=True)
class MediaMetadata:
    domain: common_v1.MediaDomain = common_v1.MediaDomain.UNSPECIFIED
    external_ids: list[common_v1.ExternalId] = field(default_factory=list)
    anime_format: common_v1.AnimeFormat = common_v1.AnimeFormat.UNSPECIFIED
    release_status: common_v1.ReleaseStatus = common_v1.ReleaseStatus.UNSPECIFIED
    titles: list[common_v1.LocalizedText] = field(default_factory=list)
    synopses: list[common_v1.LocalizedText] = field(default_factory=list)
    release_year: int | None = None
    started_at: str | None = None
    ended_at: str | None = None
    total_episodes: int | None = None
    runtime_seconds: int | None = None
    genres: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    studios: list[str] = field(default_factory=list)
    community_score: float | None = None
    artwork: list[common_v1.Artwork] = field(default_factory=list)
    relations: list[MediaRelation] = field(default_factory=list)
    is_adult: bool = False
    backdrop_url: str | None = None
    next_airing_episode: int | None = None
    next_airing_at: str | None = None


@dataclass(slots=True)
class MediaRelation:
    relation_type: common_v1.RelationType = common_v1.RelationType.UNSPECIFIED
    target_external_id: common_v1.ExternalId | None = None


@dataclass(slots=True)
class MediaSegment:
    kind: MediaSegmentKind = MediaSegmentKind.UNSPECIFIED
    start_seconds: float = 0.0
    end_seconds: float = 0.0
    source_plugin_id: str = ""


@dataclass(slots=True)
class MediaStreamDescriptor:
    session_id: str = ""
    delivery_mode: common_v1.DeliveryMode = common_v1.DeliveryMode.UNSPECIFIED
    stream_url: str = ""
    required_headers: dict[str, str] = field(default_factory=dict)
    container: str = ""
    video_codec: str = ""
    audio_codec: str = ""
    hdr_profile: common_v1.HdrProfile = common_v1.HdrProfile.UNSPECIFIED
    width: int = 0
    height: int = 0
    size_bytes: int = 0
    supports_byte_range: bool = False
    expires_at: str | None = None


@dataclass(slots=True)
class MetadataCapabilities:
    supported_domains: list[common_v1.MediaDomain] = field(default_factory=list)
    supported_id_providers: list[str] = field(default_factory=list)
    supports_episodes: bool = False
    supports_relations: bool = False
    supports_artwork: bool = False
    supports_search: bool = False
    max_batch_size: int = 0
    native_id_provider: str = ""


@dataclass(slots=True)
class NotificationCapabilities:
    supported_event_types: list[str] = field(default_factory=list)
    supports_markdown: bool = False
    supports_images: bool = False


@dataclass(slots=True)
class ParseImportPayloadRequest:
    format: str = ""
    payload: bytes = b""


@dataclass(slots=True)
class ParseImportPayloadResponse:
    canonical_ndjson: bytes = b""
    warnings: list[str] = field(default_factory=list)


@dataclass(slots=True)
class PlanTransformRequest:
    source_stream: MediaStreamDescriptor | None = None
    client: common_v1.ClientCapabilities | None = None
    limits: TransformPolicyLimits | None = None


@dataclass(slots=True)
class PlanTransformResponse:
    feasible: bool = False
    planned_mode: common_v1.DeliveryMode = common_v1.DeliveryMode.UNSPECIFIED
    planned_hw_accel: common_v1.HardwareAccelKind = common_v1.HardwareAccelKind.UNSPECIFIED
    reason: str = ""


@dataclass(slots=True)
class PluginManifest:
    id: str = ""
    name: str = ""
    version: str = ""
    contract_version: str = ""
    license_spdx: str = ""
    categories: list[PluginCategory] = field(default_factory=list)
    supported_domains: list[common_v1.MediaDomain] = field(default_factory=list)
    egress_hosts_hint: list[str] = field(default_factory=list)
    supports_batching: bool = False


@dataclass(slots=True)
class PollDeviceFlowRequest:
    device_code: str = ""


@dataclass(slots=True)
class PollDeviceFlowResponse:
    authorized: bool = False
    pending: bool = False
    principal: IdentityPrincipal | None = None
    access_token: str = ""
    refresh_token: str = ""
    expires_at: str | None = None


@dataclass(slots=True)
class PresenceCapabilities:
    supports_playback_progress: bool = False
    supports_party_state: bool = False
    bound_profile_id: str | None = None


@dataclass(slots=True)
class PrewarmCandidateRequest:
    candidate: ReleaseCandidate | None = None
    episode: common_v1.EpisodeRef | None = None
    allow_uncached: bool = False
    raw_payload: bytes = b""


@dataclass(slots=True)
class PrewarmCandidateResponse:
    accepted: bool = False
    session_id: str | None = None
    expires_at: str | None = None


@dataclass(slots=True)
class ProbeMediaRequest:
    source_stream: MediaStreamDescriptor | None = None


@dataclass(slots=True)
class ProbeMediaResponse:
    container: str = ""
    duration_seconds: float | None = None
    video_codec: str | None = None
    width: int | None = None
    height: int | None = None
    bit_depth: int | None = None
    hdr_profile: common_v1.HdrProfile | None = None
    dolby_vision_profile: common_v1.DolbyVisionProfile | None = None
    audio_tracks: list[ProbedAudioTrack] = field(default_factory=list)
    subtitle_tracks: list[ProbedSubtitleTrack] = field(default_factory=list)
    attachment_count: int = 0
    embedded_font_count: int = 0


@dataclass(slots=True)
class ProbedAudioTrack:
    stream_index: int = 0
    codec: str = ""
    channels: int | None = None
    language: str | None = None
    title: str | None = None
    is_default: bool = False


@dataclass(slots=True)
class ProbedSubtitleTrack:
    stream_index: int = 0
    codec: str = ""
    language: str | None = None
    title: str | None = None
    forced: bool = False
    is_default: bool = False
    hearing_impaired: bool = False


@dataclass(slots=True)
class RateLimitBucket:
    bucket_name: str = ""
    limit: int = 0
    remaining: int = 0
    reset_at: str | None = None


@dataclass(slots=True)
class RecommendationCapabilities:
    supported_domains: list[common_v1.MediaDomain] = field(default_factory=list)
    supports_seed_media: bool = False
    supports_profile_history: bool = False
    supported_seed_id_providers: list[str] = field(default_factory=list)


@dataclass(slots=True)
class RecommendationSeed:
    external_id: common_v1.ExternalId | None = None
    score_normalized: int | None = None
    status: common_v1.WatchStatus = common_v1.WatchStatus.UNSPECIFIED


@dataclass(slots=True)
class RefreshTokenRequest:
    refresh_token: str = ""


@dataclass(slots=True)
class RefreshTokenResponse:
    principal: IdentityPrincipal | None = None
    access_token: str = ""
    refresh_token: str = ""
    expires_at: str | None = None


@dataclass(slots=True)
class RefreshTrackerOAuthRequest:
    refresh_token: str = ""
    redirect_uri: str = ""


@dataclass(slots=True)
class RefreshTrackerOAuthResponse:
    auth: TrackerAuthContext | None = None


@dataclass(slots=True)
class ReleaseCandidate:
    candidate_id: str = ""
    title: str = ""
    protocol: ReleaseProtocol = ReleaseProtocol.UNSPECIFIED
    indexer_name: str = ""
    size_bytes: int = 0
    published_at: str | None = None
    info_hash: str = ""
    payload_uri: str = ""
    seeders: int | None = None
    leechers: int | None = None
    grabs: int | None = None
    languages: list[str] = field(default_factory=list)
    attributes: dict[str, str] = field(default_factory=dict)
    audio_languages: list[str] = field(default_factory=list)
    subtitle_languages: list[str] = field(default_factory=list)
    release_group: str | None = None
    revision_tag: str | None = None
    dolby_vision_profile: common_v1.DolbyVisionProfile | None = None
    per_episode_size_bytes: int | None = None
    is_season_pack: bool | None = None
    merged_indexer_ids: list[str] = field(default_factory=list)
    content_identity: str | None = None
    bit_depth: int | None = None
    source_tier: str | None = None
    bitrate_kbps: int | None = None
    tags: list[str] = field(default_factory=list)
    hdr_profile: common_v1.HdrProfile | None = None


@dataclass(slots=True)
class ReleaseIntelligenceCapabilities:
    supported_domains: list[common_v1.MediaDomain] = field(default_factory=list)
    supports_candidate_annotations: bool = False
    supports_rule_packs: bool = False
    supports_file_hash_verification: bool = False


@dataclass(slots=True)
class ReleaseSourceSessionRequest:
    session_id: str = ""


@dataclass(slots=True)
class ReleaseSourceSessionResponse:
    pass


@dataclass(slots=True)
class RemoteLibraryEntry:
    external_id: common_v1.ExternalId | None = None
    status: common_v1.WatchStatus = common_v1.WatchStatus.UNSPECIFIED
    progress_count: int = 0
    watched_episodes: list[common_v1.EpisodeRef] = field(default_factory=list)
    rewatch_count: int = 0
    score_normalized: int | None = None
    started_at: str | None = None
    completed_at: str | None = None
    updated_at: str | None = None
    notes: str = ""
    is_private: bool = False
    custom_lists: list[str] = field(default_factory=list)
    remote_entry_id: str = ""
    clear_score: bool = False
    clear_notes: bool = False
    clear_custom_lists: bool = False
    clear_started_at: bool = False
    clear_completed_at: bool = False


@dataclass(slots=True)
class RenderExportPayloadRequest:
    format: str = ""
    canonical_ndjson: bytes = b""


@dataclass(slots=True)
class RenderExportPayloadResponse:
    content_type: str = ""
    suggested_filename: str = ""
    payload: bytes = b""


@dataclass(slots=True)
class ResolveIdsRequest:
    source: common_v1.ExternalId | None = None
    target_providers: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ResolveIdsResponse:
    result: IdMappingResult | None = None


@dataclass(slots=True)
class ResolveStreamRequest:
    candidate: ReleaseCandidate | None = None
    episode: common_v1.EpisodeRef | None = None
    allow_uncached: bool = False
    prefer_direct_redirect: bool = False
    raw_payload: bytes = b""
    acquisition_key: str | None = None
    acquisition_session_id: str | None = None


@dataclass(slots=True)
class ResolveStreamResponse:
    stream: MediaStreamDescriptor | None = None
    cache_progress: common_v1.CacheProgress | None = None
    acquisition_session_id: str | None = None
    acquisition_expires_at: str | None = None


@dataclass(slots=True)
class RulePackDescriptor:
    pack_id: str = ""
    name: str = ""
    revision: str = ""
    domain: common_v1.MediaDomain = common_v1.MediaDomain.UNSPECIFIED


@dataclass(slots=True)
class SearchByIdsRequest:
    media: common_v1.CanonicalRef | None = None
    episode: common_v1.EpisodeRef | None = None
    include_season_packs: bool = False
    max_results: int = 0
    search_title: str = ""


@dataclass(slots=True)
class SearchByIdsResponse:
    candidates: list[ReleaseCandidate] = field(default_factory=list)


@dataclass(slots=True)
class SearchMediaMetadataRequest:
    domain: common_v1.MediaDomain = common_v1.MediaDomain.UNSPECIFIED
    query: str = ""
    release_year: int | None = None
    page: common_v1.PageRequest | None = None


@dataclass(slots=True)
class SearchMediaMetadataResponse:
    items: list[MediaMetadata] = field(default_factory=list)
    page: common_v1.PageResponse | None = None


@dataclass(slots=True)
class SearchSubtitlesRequest:
    media: common_v1.CanonicalRef | None = None
    episode: common_v1.EpisodeRef | None = None
    languages: list[str] = field(default_factory=list)
    file_hash: str = ""
    release_title: str = ""
    file_name: str | None = None
    file_hashes: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class SearchSubtitlesResponse:
    tracks: list[SubtitleTrack] = field(default_factory=list)


@dataclass(slots=True)
class SendNotificationRequest:
    event_id: str = ""
    event_type: str = ""
    title: str = ""
    body: str = ""
    image_url: str = ""
    target_channel: str = ""
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class SendNotificationResponse:
    delivered: bool = False
    provider_message_id: str = ""


@dataclass(slots=True)
class SourceCapabilities:
    supported_protocols: list[ReleaseProtocol] = field(default_factory=list)
    supports_instant_cache_check: bool = False
    supports_direct_redirect: bool = False
    supports_byte_range_stream: bool = False
    supports_uncached_acquisition: bool = False
    supports_prewarm: bool = False
    supports_async_acquisition: bool = False


@dataclass(slots=True)
class StartAuthorizationRequest:
    redirect_uri: str = ""
    state: str = ""
    code_challenge: str = ""
    code_challenge_method: str = ""
    scopes: list[str] = field(default_factory=list)
    nonce: str = ""


@dataclass(slots=True)
class StartAuthorizationResponse:
    authorization_url: str = ""


@dataclass(slots=True)
class StartDeviceFlowRequest:
    scopes: list[str] = field(default_factory=list)


@dataclass(slots=True)
class StartDeviceFlowResponse:
    device_code: str = ""
    user_code: str = ""
    verification_uri: str = ""
    verification_uri_complete: str = ""
    expires_in_seconds: int = 0
    poll_interval_seconds: int = 0


@dataclass(slots=True)
class StartTrackerOAuthRequest:
    redirect_uri: str = ""
    state: str = ""


@dataclass(slots=True)
class StartTrackerOAuthResponse:
    authorization_url: str = ""
    flow_context: bytes = b""


@dataclass(slots=True)
class StartTransformSessionRequest:
    source_stream: MediaStreamDescriptor | None = None
    client: common_v1.ClientCapabilities | None = None
    limits: TransformPolicyLimits | None = None
    start_position_seconds: float = 0.0


@dataclass(slots=True)
class StartTransformSessionResponse:
    transform_session_id: str = ""
    active_mode: common_v1.DeliveryMode = common_v1.DeliveryMode.UNSPECIFIED
    playlist_or_stream_url: str = ""
    headers: dict[str, str] = field(default_factory=dict)
    embedded_subtitles: list[SubtitleTrack] = field(default_factory=list)
    chapters: list[ChapterMark] = field(default_factory=list)
    trickplay: TrickplaySheet | None = None
    output_stream: MediaStreamDescriptor | None = None


@dataclass(slots=True)
class StatStorageItemRequest:
    item_id: str = ""


@dataclass(slots=True)
class StatStorageItemResponse:
    item: StorageItem | None = None


@dataclass(slots=True)
class StopTransformSessionRequest:
    transform_session_id: str = ""


@dataclass(slots=True)
class StopTransformSessionResponse:
    pass


@dataclass(slots=True)
class StorageCapabilities:
    read_only: bool = False
    supports_direct_url: bool = False
    supports_byte_range: bool = False
    supports_file_hashing: bool = False
    hash_algorithms: list[str] = field(default_factory=list)


@dataclass(slots=True)
class StorageItem:
    item_id: str = ""
    path: str = ""
    size_bytes: int = 0
    modified_at: str | None = None
    hashes: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class SubtitleCapabilities:
    supported_domains: list[common_v1.MediaDomain] = field(default_factory=list)
    supported_formats: list[str] = field(default_factory=list)
    supports_file_hash_search: bool = False
    supports_release_title_search: bool = False
    supports_hearing_impaired_filter: bool = False
    supports_forced_filter: bool = False
    supported_hash_algorithms: list[str] = field(default_factory=list)


@dataclass(slots=True)
class SubtitleTrack:
    track_id: str = ""
    language: str = ""
    label: str = ""
    format: str = ""
    hearing_impaired: bool = False
    forced: bool = False
    source_plugin_id: str = ""
    match_confidence: float | None = None
    font_urls: list[str] = field(default_factory=list)
    url: str | None = None


@dataclass(slots=True)
class TrackerAuthContext:
    account_handle: str = ""
    access_token: str = ""
    refresh_token: str = ""
    expires_at: str | None = None


@dataclass(slots=True)
class TransformCapabilities:
    supported_modes: list[common_v1.DeliveryMode] = field(default_factory=list)
    hardware_accel: list[common_v1.HardwareAccelKind] = field(default_factory=list)
    preserves_ass_subtitles: bool = False
    preserves_embedded_fonts: bool = False
    preserves_chapters: bool = False
    preserves_hdr_metadata: bool = False
    max_concurrent_sessions: int = 0
    active_sessions: int = 0
    supports_probe_media: bool = False
    supports_generate_trickplay: bool = False


@dataclass(slots=True)
class TransformPolicyLimits:
    allow_lossless_remux: bool = False
    allow_audio_transcode: bool = False
    allow_video_transcode: bool = False
    preserve_ass_subtitles: bool = False
    preserve_hdr_metadata: bool = False
    max_video_bitrate_kbps: int | None = None


@dataclass(slots=True)
class TrickplaySheet:
    interval_seconds: int = 0
    tile_width: int = 0
    tile_height: int = 0
    columns: int = 0
    rows: int = 0
    sprite_urls: list[str] = field(default_factory=list)
    vtt_url: str | None = None


@dataclass(slots=True)
class UpdatePresenceRequest:
    profile_id: str = ""
    media: common_v1.CanonicalRef | None = None
    episode: common_v1.EpisodeRef | None = None
    title: str = ""
    subtitle: str = ""
    paused: bool = False
    position_seconds: float = 0.0
    duration_seconds: float = 0.0
    watch_together_room_id: str = ""
    updated_at: str | None = None


@dataclass(slots=True)
class UpdatePresenceResponse:
    pass


@dataclass(slots=True)
class UpsertRemoteEntriesRequest:
    auth: TrackerAuthContext | None = None
    entries: list[RemoteLibraryEntry] = field(default_factory=list)


@dataclass(slots=True)
class UpsertRemoteEntriesResponse:
    saved: list[RemoteLibraryEntry] = field(default_factory=list)
    failed_external_ids: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ValidateConfigRequest:
    config: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ValidateConfigResponse:
    valid: bool = False
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ValidateCredentialRequest:
    bearer_token: str = ""
    headers: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class ValidateCredentialResponse:
    valid: bool = False
    principal: IdentityPrincipal | None = None
    expires_at: str | None = None
