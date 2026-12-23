"""Generated Proto3 models for ``suyori.api.v1``.

Source commit: fd0e4a07cb4e943094840082f6550bc8bb3d1f28
Do not edit by hand; regenerate via ``python3 scripts/generate.py``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from . import common_v1
from . import plugin_v1


class ImportMergePolicy(StrEnum):
    UNSPECIFIED = "IMPORT_MERGE_POLICY_UNSPECIFIED"
    KEEP_EXISTING = "IMPORT_MERGE_POLICY_KEEP_EXISTING"
    PREFER_ARCHIVE = "IMPORT_MERGE_POLICY_PREFER_ARCHIVE"
    FAIL_ON_CONFLICT = "IMPORT_MERGE_POLICY_FAIL_ON_CONFLICT"


class PlaybackFailureReason(StrEnum):
    UNSPECIFIED = "PLAYBACK_FAILURE_REASON_UNSPECIFIED"
    TRANSPORT = "PLAYBACK_FAILURE_REASON_TRANSPORT"
    DECODE = "PLAYBACK_FAILURE_REASON_DECODE"
    UNSUPPORTED = "PLAYBACK_FAILURE_REASON_UNSUPPORTED"
    TIMEOUT = "PLAYBACK_FAILURE_REASON_TIMEOUT"


class StreamSelectionMode(StrEnum):
    UNSPECIFIED = "STREAM_SELECTION_MODE_UNSPECIFIED"
    AUTO_BEST = "STREAM_SELECTION_MODE_AUTO_BEST"
    ALWAYS_CHOOSE = "STREAM_SELECTION_MODE_ALWAYS_CHOOSE"


class WatchTogetherEventKind(StrEnum):
    UNSPECIFIED = "WATCH_TOGETHER_EVENT_KIND_UNSPECIFIED"
    SNAPSHOT = "WATCH_TOGETHER_EVENT_KIND_SNAPSHOT"
    PLAY = "WATCH_TOGETHER_EVENT_KIND_PLAY"
    PAUSE = "WATCH_TOGETHER_EVENT_KIND_PAUSE"
    SEEK = "WATCH_TOGETHER_EVENT_KIND_SEEK"
    RATE_CHANGE = "WATCH_TOGETHER_EVENT_KIND_RATE_CHANGE"
    PARTICIPANTS_CHANGED = "WATCH_TOGETHER_EVENT_KIND_PARTICIPANTS_CHANGED"
    ROOM_CLOSED = "WATCH_TOGETHER_EVENT_KIND_ROOM_CLOSED"


@dataclass(slots=True)
class AiringScheduleEntry:
    media: CanonicalMedia | None = None
    episode: plugin_v1.EpisodeMetadata | None = None


@dataclass(slots=True)
class AuthProviderInfo:
    plugin_id: str = ""
    display_name: str = ""
    supports_oidc_pkce: bool = False
    supports_device_flow: bool = False


@dataclass(slots=True)
class BeginDeviceLoginRequest:
    plugin_id: str = ""


@dataclass(slots=True)
class BeginDeviceLoginResponse:
    device_code: str = ""
    user_code: str = ""
    verification_uri: str = ""
    verification_uri_complete: str = ""
    expires_in_seconds: int = 0
    poll_interval_seconds: int = 0


@dataclass(slots=True)
class BeginLoginRequest:
    plugin_id: str = ""
    redirect_uri: str = ""
    code_challenge: str = ""
    code_challenge_method: str = ""


@dataclass(slots=True)
class BeginLoginResponse:
    authorization_url: str = ""
    state: str = ""


@dataclass(slots=True)
class CanonicalMedia:
    ref: common_v1.CanonicalRef | None = None
    metadata: plugin_v1.MediaMetadata | None = None
    profile_entry: LibraryEntry | None = None


@dataclass(slots=True)
class CanonicalMediaRelation:
    relation_type: common_v1.RelationType = common_v1.RelationType.UNSPECIFIED
    target: common_v1.CanonicalRef | None = None
    titles: list[common_v1.LocalizedText] = field(default_factory=list)


@dataclass(slots=True)
class CompleteProfileTrackerOAuthRequest:
    profile_id: str = ""
    plugin_id: str = ""
    code: str = ""
    state: str = ""
    redirect_uri: str = ""


@dataclass(slots=True)
class CompleteProfileTrackerOAuthResponse:
    link: TrackerLinkSummary | None = None


@dataclass(slots=True)
class CreateProfileRequest:
    name: str = ""


@dataclass(slots=True)
class CreateProfileResponse:
    profile: Profile | None = None


@dataclass(slots=True)
class CreateWatchTogetherRoomRequest:
    profile_id: str = ""
    canonical_media_id: str = ""
    canonical_episode_id: str | None = None


@dataclass(slots=True)
class CreateWatchTogetherRoomResponse:
    room: WatchTogetherRoom | None = None


@dataclass(slots=True)
class DeleteLibraryEntryRequest:
    profile_id: str = ""
    canonical_media_id: str = ""


@dataclass(slots=True)
class DeleteLibraryEntryResponse:
    deleted: bool = False


@dataclass(slots=True)
class DeleteProfileRequest:
    profile_id: str = ""


@dataclass(slots=True)
class DeleteProfileResponse:
    pass


@dataclass(slots=True)
class EvaluateSmartViewRequest:
    profile_id: str = ""
    view_id: str = ""
    page: common_v1.PageRequest | None = None


@dataclass(slots=True)
class EvaluateSmartViewResponse:
    view_id: str = ""
    title: str = ""
    degraded: bool = False
    items: list[CanonicalMedia] = field(default_factory=list)
    page: common_v1.PageResponse | None = None


@dataclass(slots=True)
class ExportUserDataRequest:
    profile_id: str | None = None


@dataclass(slots=True)
class ExportUserDataResponse:
    archive_chunk: bytes = b""


@dataclass(slots=True)
class FetchSubtitleRequest:
    profile_id: str = ""
    source_plugin_id: str = ""
    track_id: str = ""


@dataclass(slots=True)
class FetchSubtitleResponse:
    format: str = ""
    content_type: str = ""
    payload: bytes = b""


@dataclass(slots=True)
class FinishLoginRequest:
    plugin_id: str = ""
    code: str = ""
    state: str = ""
    redirect_uri: str = ""
    code_verifier: str = ""


@dataclass(slots=True)
class FinishLoginResponse:
    tokens: SessionTokens | None = None
    user: UserAccount | None = None


@dataclass(slots=True)
class GetAiringScheduleRequest:
    start_at: str | None = None
    end_at: str | None = None
    domain: common_v1.MediaDomain | None = None
    profile_id: str | None = None
    page: common_v1.PageRequest | None = None


@dataclass(slots=True)
class GetAiringScheduleResponse:
    entries: list[AiringScheduleEntry] = field(default_factory=list)
    page: common_v1.PageResponse | None = None


@dataclass(slots=True)
class GetCurrentUserRequest:
    pass


@dataclass(slots=True)
class GetCurrentUserResponse:
    user: UserAccount | None = None


@dataclass(slots=True)
class GetLayoutRequest:
    profile_id: str = ""
    placement: str = ""
    items_per_shelf: int = 0


@dataclass(slots=True)
class GetLayoutResponse:
    shelves: list[RenderedShelf] = field(default_factory=list)
    profile_customization_allowed: bool = False


@dataclass(slots=True)
class GetLibraryEntryRequest:
    profile_id: str = ""
    canonical_media_id: str = ""


@dataclass(slots=True)
class GetLibraryEntryResponse:
    entry: LibraryEntry | None = None


@dataclass(slots=True)
class GetMediaRequest:
    profile_id: str = ""
    canonical_media_id: str = ""
    file_client: common_v1.ClientCapabilities | None = None


@dataclass(slots=True)
class GetMediaResponse:
    media: CanonicalMedia | None = None
    episodes: list[plugin_v1.EpisodeMetadata] = field(default_factory=list)
    relations: list[CanonicalMediaRelation] = field(default_factory=list)
    file_inventory: MediaFileInventory | None = None
    episode_progress: list[PlaybackResumeState] = field(default_factory=list)


@dataclass(slots=True)
class GetServerTimeRequest:
    pass


@dataclass(slots=True)
class GetServerTimeResponse:
    server_time: str | None = None


@dataclass(slots=True)
class ImportUserDataOptions:
    profile_id: str | None = None
    dry_run: bool = False
    merge_policy: ImportMergePolicy = ImportMergePolicy.UNSPECIFIED


@dataclass(slots=True)
class ImportUserDataRequest:
    options: ImportUserDataOptions | None = None
    archive_chunk: bytes | None = None


@dataclass(slots=True)
class ImportUserDataResponse:
    archive_id: str = ""
    dry_run: bool = False
    inserted_records: int = 0
    updated_records: int = 0
    skipped_records: int = 0


@dataclass(slots=True)
class JoinWatchTogetherRoomRequest:
    profile_id: str = ""
    room_id: str = ""


@dataclass(slots=True)
class JoinWatchTogetherRoomResponse:
    room: WatchTogetherRoom | None = None


@dataclass(slots=True)
class LeaveWatchTogetherRoomRequest:
    profile_id: str = ""
    room_id: str = ""


@dataclass(slots=True)
class LeaveWatchTogetherRoomResponse:
    pass


@dataclass(slots=True)
class LibraryEntry:
    profile_id: str = ""
    media: common_v1.CanonicalRef | None = None
    status: common_v1.WatchStatus = common_v1.WatchStatus.UNSPECIFIED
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
    resume: PlaybackResumeState | None = None


@dataclass(slots=True)
class ListAuthProvidersRequest:
    pass


@dataclass(slots=True)
class ListAuthProvidersResponse:
    providers: list[AuthProviderInfo] = field(default_factory=list)


@dataclass(slots=True)
class ListLibraryEntriesRequest:
    profile_id: str = ""
    domain: common_v1.MediaDomain | None = None
    statuses: list[common_v1.WatchStatus] = field(default_factory=list)
    page: common_v1.PageRequest | None = None
    include_media: bool = False


@dataclass(slots=True)
class ListLibraryEntriesResponse:
    entries: list[LibraryEntry] = field(default_factory=list)
    page: common_v1.PageResponse | None = None
    media: list[CanonicalMedia] = field(default_factory=list)


@dataclass(slots=True)
class ListPlaybackOptionsRequest:
    profile_id: str = ""
    canonical_media_id: str = ""
    canonical_episode_id: str | None = None
    client: common_v1.ClientCapabilities | None = None
    bypass_discovery_cache: bool = False


@dataclass(slots=True)
class ListPlaybackOptionsResponse:
    options: list[RankedStreamOption] = field(default_factory=list)
    trace: common_v1.FallbackTrace | None = None


@dataclass(slots=True)
class ListProfilesRequest:
    pass


@dataclass(slots=True)
class ListProfilesResponse:
    profiles: list[Profile] = field(default_factory=list)
    available_trackers: list[TrackerProvider] = field(default_factory=list)


@dataclass(slots=True)
class ListSyncConflictsRequest:
    profile_id: str = ""
    page: common_v1.PageRequest | None = None


@dataclass(slots=True)
class ListSyncConflictsResponse:
    conflicts: list[SyncConflict] = field(default_factory=list)
    page: common_v1.PageResponse | None = None


@dataclass(slots=True)
class LogoutRequest:
    pass


@dataclass(slots=True)
class LogoutResponse:
    pass


@dataclass(slots=True)
class MarkEpisodeWatchedRequest:
    profile_id: str = ""
    canonical_media_id: str = ""
    canonical_episode_id: str = ""
    watched: bool = False
    position_seconds: float | None = None
    duration_seconds: float | None = None
    idempotency_key: str = ""
    watched_at: str | None = None


@dataclass(slots=True)
class MarkEpisodeWatchedResponse:
    entry: LibraryEntry | None = None


@dataclass(slots=True)
class MediaFile:
    option_id: str = ""
    canonical_episode_id: str | None = None
    container: str = ""
    size_bytes: int = 0
    modified_at: str | None = None


@dataclass(slots=True)
class MediaFileInventory:
    files: list[MediaFile] = field(default_factory=list)


@dataclass(slots=True)
class PlaybackPreferences:
    preferred_audio_languages: list[str] = field(default_factory=list)
    preferred_subtitle_languages: list[str] = field(default_factory=list)
    auto_skip_intro: bool = False
    auto_skip_outro: bool = False
    prefer_original_audio: bool = False
    presence_plugin_id: str | None = None
    stream_selection_mode: StreamSelectionMode | None = None


@dataclass(slots=True)
class PlaybackResumeState:
    canonical_episode_id: str | None = None
    position_seconds: float = 0.0
    duration_seconds: float = 0.0
    updated_at: str | None = None


@dataclass(slots=True)
class PollDeviceLoginRequest:
    plugin_id: str = ""
    device_code: str = ""


@dataclass(slots=True)
class PollDeviceLoginResponse:
    pending: bool = False
    tokens: SessionTokens | None = None
    user: UserAccount | None = None


@dataclass(slots=True)
class Profile:
    profile_id: str = ""
    user_id: str = ""
    name: str = ""
    is_default: bool = False
    playback_preferences: PlaybackPreferences | None = None
    tracker_links: list[TrackerLinkSummary] = field(default_factory=list)
    default_domain: common_v1.MediaDomain | None = None
    available_presence_plugin_ids: list[str] = field(default_factory=list)


@dataclass(slots=True)
class RankedStreamOption:
    option_id: str = ""
    release_title: str = ""
    total_score: int = 0
    badges: list[str] = field(default_factory=list)
    availability: plugin_v1.AvailabilityState = plugin_v1.AvailabilityState.UNSPECIFIED
    predicted_mode: common_v1.DeliveryMode = common_v1.DeliveryMode.UNSPECIFIED
    size_bytes: int = 0
    height: int | None = None
    video_codec: str | None = None
    audio_codec: str | None = None
    hdr_profile: common_v1.HdrProfile | None = None
    audio_channels: int | None = None
    dual_audio: bool | None = None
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
    cache_progress: common_v1.CacheProgress | None = None
    acquisition_allowed: bool = False


@dataclass(slots=True)
class RefreshSessionRequest:
    refresh_token: str = ""


@dataclass(slots=True)
class RefreshSessionResponse:
    tokens: SessionTokens | None = None
    user: UserAccount | None = None


@dataclass(slots=True)
class RenderedShelf:
    shelf_id: str = ""
    title: str = ""
    placement: str = ""
    degraded: bool = False
    degradation_reason: str = ""
    items: list[CanonicalMedia] = field(default_factory=list)
    page: common_v1.PageResponse | None = None


@dataclass(slots=True)
class ReportPlaybackFailureRequest:
    profile_id: str = ""
    playback_session_id: str = ""
    reason: PlaybackFailureReason = PlaybackFailureReason.UNSPECIFIED
    exclude_option_ids: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ReportPlaybackFailureResponse:
    playback: ResolvePlaybackResponse | None = None


@dataclass(slots=True)
class ReportPlaybackProgressRequest:
    profile_id: str = ""
    canonical_media_id: str = ""
    canonical_episode_id: str | None = None
    position_seconds: float = 0.0
    duration_seconds: float = 0.0
    paused: bool = False
    playback_session_id: str = ""
    idempotency_key: str = ""
    recorded_at: str | None = None


@dataclass(slots=True)
class ReportPlaybackProgressResponse:
    auto_marked_watched: bool = False


@dataclass(slots=True)
class ResolvePlaybackRequest:
    profile_id: str = ""
    canonical_media_id: str = ""
    canonical_episode_id: str | None = None
    client: common_v1.ClientCapabilities | None = None
    preferred_option_id: str | None = None
    exclude_option_ids: list[str] = field(default_factory=list)
    bypass_discovery_cache: bool = False
    acquire_uncached: bool = False
    acquisition_session_id: str | None = None


@dataclass(slots=True)
class ResolvePlaybackResponse:
    primary_stream: plugin_v1.MediaStreamDescriptor | None = None
    fallback_options: list[RankedStreamOption] = field(default_factory=list)
    subtitles: list[plugin_v1.SubtitleTrack] = field(default_factory=list)
    segments: list[plugin_v1.MediaSegment] = field(default_factory=list)
    chapters: list[plugin_v1.ChapterMark] = field(default_factory=list)
    trickplay: plugin_v1.TrickplaySheet | None = None
    trace: common_v1.FallbackTrace | None = None
    font_urls: list[str] = field(default_factory=list)
    alternative_options: list[RankedStreamOption] = field(default_factory=list)
    selected_option_id: str = ""
    cache_progress: common_v1.CacheProgress | None = None
    acquisition_session_id: str | None = None
    acquisition_expires_at: str | None = None


@dataclass(slots=True)
class ResolveSyncConflictRequest:
    conflict_id: str = ""
    resolution: common_v1.ConflictPolicy = common_v1.ConflictPolicy.UNSPECIFIED
    profile_id: str = ""


@dataclass(slots=True)
class ResolveSyncConflictResponse:
    entry: LibraryEntry | None = None


@dataclass(slots=True)
class SearchMediaRequest:
    profile_id: str = ""
    domain: common_v1.MediaDomain | None = None
    query: str = ""
    page: common_v1.PageRequest | None = None


@dataclass(slots=True)
class SearchMediaResponse:
    items: list[CanonicalMedia] = field(default_factory=list)
    page: common_v1.PageResponse | None = None


@dataclass(slots=True)
class SessionTokens:
    access_token: str = ""
    refresh_token: str = ""
    expires_at: str | None = None


@dataclass(slots=True)
class StartProfileTrackerOAuthRequest:
    profile_id: str = ""
    plugin_id: str = ""
    redirect_uri: str = ""


@dataclass(slots=True)
class StartProfileTrackerOAuthResponse:
    authorization_url: str = ""
    state: str = ""


@dataclass(slots=True)
class StopPlaybackSessionRequest:
    profile_id: str = ""
    playback_session_id: str = ""


@dataclass(slots=True)
class StopPlaybackSessionResponse:
    released: bool = False


@dataclass(slots=True)
class SyncConflict:
    conflict_id: str = ""
    profile_id: str = ""
    media: common_v1.CanonicalRef | None = None
    plugin_id: str = ""
    field_name: str = ""
    local_value: str = ""
    remote_value: str = ""
    detected_at: str | None = None
    plugin_display_name: str = ""


@dataclass(slots=True)
class SyncWatchTogetherStateRequest:
    profile_id: str = ""
    room_id: str = ""
    playing: bool = False
    position_seconds: float = 0.0
    playback_rate: float = 0.0
    expected_revision: int = 0


@dataclass(slots=True)
class SyncWatchTogetherStateResponse:
    room: WatchTogetherRoom | None = None


@dataclass(slots=True)
class TrackerLinkSummary:
    plugin_id: str = ""
    account_handle: str = ""
    sync_role: common_v1.SyncRole = common_v1.SyncRole.UNSPECIFIED
    domains: list[common_v1.MediaDomain] = field(default_factory=list)
    declaratively_managed: bool = False
    last_synced_at: str | None = None
    plugin_display_name: str = ""


@dataclass(slots=True)
class TrackerProvider:
    plugin_id: str = ""
    display_name: str = ""
    domains: list[common_v1.MediaDomain] = field(default_factory=list)


@dataclass(slots=True)
class TriggerLibrarySyncRequest:
    profile_id: str = ""
    plugin_id: str | None = None
    pull_remote: bool = False
    push_local: bool = False


@dataclass(slots=True)
class TriggerLibrarySyncResponse:
    imported_entries: int = 0
    updated_entries: int = 0
    deleted_entries: int = 0
    pushed_entries: int = 0
    open_conflicts: int = 0
    synced_at: str | None = None


@dataclass(slots=True)
class UnlinkProfileTrackerRequest:
    profile_id: str = ""
    plugin_id: str = ""


@dataclass(slots=True)
class UnlinkProfileTrackerResponse:
    pass


@dataclass(slots=True)
class UpdateLibraryEntryRequest:
    profile_id: str = ""
    canonical_media_id: str = ""
    status: common_v1.WatchStatus | None = None
    score_normalized: int | None = None
    rewatch_count: int | None = None
    notes: str | None = None
    is_private: bool | None = None
    custom_lists: list[str] = field(default_factory=list)
    idempotency_key: str = ""
    update_mask: str = ""
    progress_count: int | None = None
    started_at: str | None = None
    completed_at: str | None = None


@dataclass(slots=True)
class UpdateLibraryEntryResponse:
    entry: LibraryEntry | None = None


@dataclass(slots=True)
class UpdatePlaybackPreferencesRequest:
    profile_id: str = ""
    preferences: PlaybackPreferences | None = None


@dataclass(slots=True)
class UpdatePlaybackPreferencesResponse:
    profile: Profile | None = None


@dataclass(slots=True)
class UpdateProfileRequest:
    profile_id: str = ""
    name: str | None = None
    make_default: bool = False
    playback_preferences: PlaybackPreferences | None = None
    default_domain: common_v1.MediaDomain | None = None


@dataclass(slots=True)
class UpdateProfileResponse:
    profile: Profile | None = None


@dataclass(slots=True)
class UserAccount:
    user_id: str = ""
    username: str = ""
    display_name: str = ""
    roles: list[str] = field(default_factory=list)
    can_manage_multiple_profiles: bool = False


@dataclass(slots=True)
class WatchTogetherEnvelope:
    sync: SyncWatchTogetherStateRequest | None = None
    event: WatchTogetherSyncEvent | None = None


@dataclass(slots=True)
class WatchTogetherRoom:
    room_id: str = ""
    host_profile_id: str = ""
    media: common_v1.CanonicalRef | None = None
    episode: common_v1.EpisodeRef | None = None
    playing: bool = False
    position_seconds: float = 0.0
    playback_rate: float = 0.0
    revision: int = 0
    state_timestamp: str | None = None
    participant_profile_ids: list[str] = field(default_factory=list)


@dataclass(slots=True)
class WatchTogetherSyncEvent:
    kind: WatchTogetherEventKind = WatchTogetherEventKind.UNSPECIFIED
    room: WatchTogetherRoom | None = None
