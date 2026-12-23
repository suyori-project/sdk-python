"""Generated Proto3 wire descriptors for suyori-project/contracts.

Source commit: a461333dfb12b923119cf985357db893158fee13
Do not edit by hand; regenerate via ``python3 scripts/generate.py``.
"""

from __future__ import annotations

from typing import Final, NamedTuple

GENERATED_CONTRACTS_COMMIT: Final[str] = "a461333dfb12b923119cf985357db893158fee13"


class FieldDescriptor(NamedTuple):
    number: int
    proto_name: str
    json_name: str
    kind: str
    type_name: str
    repeated: bool = False
    optional: bool = False
    oneof_group: str | None = None
    map_key_type: str | None = None
    map_val_kind: str | None = None
    map_val_type: str | None = None


class RpcDescriptor(NamedTuple):
    service: str
    method: str
    request_type: str
    response_type: str
    client_streaming: bool = False
    server_streaming: bool = False


ENUM_NAME_TO_NUMBER: Final[dict[str, dict[str, int]]] = {
    "suyori.api.v1.ImportMergePolicy": {
        "IMPORT_MERGE_POLICY_UNSPECIFIED": 0,
        "IMPORT_MERGE_POLICY_KEEP_EXISTING": 1,
        "IMPORT_MERGE_POLICY_PREFER_ARCHIVE": 2,
        "IMPORT_MERGE_POLICY_FAIL_ON_CONFLICT": 3,
    },
    "suyori.api.v1.PlaybackFailureReason": {
        "PLAYBACK_FAILURE_REASON_UNSPECIFIED": 0,
        "PLAYBACK_FAILURE_REASON_TRANSPORT": 1,
        "PLAYBACK_FAILURE_REASON_DECODE": 2,
        "PLAYBACK_FAILURE_REASON_UNSUPPORTED": 3,
        "PLAYBACK_FAILURE_REASON_TIMEOUT": 4,
    },
    "suyori.api.v1.StreamSelectionMode": {
        "STREAM_SELECTION_MODE_UNSPECIFIED": 0,
        "STREAM_SELECTION_MODE_AUTO_BEST": 1,
        "STREAM_SELECTION_MODE_ALWAYS_CHOOSE": 2,
    },
    "suyori.api.v1.WatchTogetherEventKind": {
        "WATCH_TOGETHER_EVENT_KIND_UNSPECIFIED": 0,
        "WATCH_TOGETHER_EVENT_KIND_SNAPSHOT": 1,
        "WATCH_TOGETHER_EVENT_KIND_PLAY": 2,
        "WATCH_TOGETHER_EVENT_KIND_PAUSE": 3,
        "WATCH_TOGETHER_EVENT_KIND_SEEK": 4,
        "WATCH_TOGETHER_EVENT_KIND_RATE_CHANGE": 5,
        "WATCH_TOGETHER_EVENT_KIND_PARTICIPANTS_CHANGED": 6,
        "WATCH_TOGETHER_EVENT_KIND_ROOM_CLOSED": 7,
    },
    "suyori.common.v1.AnimeFormat": {
        "ANIME_FORMAT_UNSPECIFIED": 0,
        "ANIME_FORMAT_TV": 1,
        "ANIME_FORMAT_MOVIE": 2,
        "ANIME_FORMAT_OVA": 3,
        "ANIME_FORMAT_ONA": 4,
        "ANIME_FORMAT_SPECIAL": 5,
        "ANIME_FORMAT_MUSIC": 6,
    },
    "suyori.common.v1.CacheState": {
        "CACHE_STATE_UNSPECIFIED": 0,
        "CACHE_STATE_QUEUED": 1,
        "CACHE_STATE_CACHING": 2,
        "CACHE_STATE_READY": 3,
        "CACHE_STATE_FAILED": 4,
    },
    "suyori.common.v1.CircuitBreakerState": {
        "CIRCUIT_BREAKER_STATE_UNSPECIFIED": 0,
        "CIRCUIT_BREAKER_STATE_CLOSED": 1,
        "CIRCUIT_BREAKER_STATE_HALF_OPEN": 2,
        "CIRCUIT_BREAKER_STATE_OPEN": 3,
    },
    "suyori.common.v1.ConflictPolicy": {
        "CONFLICT_POLICY_UNSPECIFIED": 0,
        "CONFLICT_POLICY_NON_REGRESSIVE_MERGE": 1,
        "CONFLICT_POLICY_PREFER_LOCAL": 2,
        "CONFLICT_POLICY_PREFER_REMOTE": 3,
        "CONFLICT_POLICY_MANUAL_REVIEW": 4,
    },
    "suyori.common.v1.DeliveryMode": {
        "DELIVERY_MODE_UNSPECIFIED": 0,
        "DELIVERY_MODE_DIRECT_REDIRECT": 1,
        "DELIVERY_MODE_DIRECT_STREAM": 2,
        "DELIVERY_MODE_LOSSLESS_REMUX": 3,
        "DELIVERY_MODE_AUDIO_TRANSCODE": 4,
        "DELIVERY_MODE_VIDEO_TRANSCODE": 5,
    },
    "suyori.common.v1.DolbyVisionProfile": {
        "DOLBY_VISION_PROFILE_UNSPECIFIED": 0,
        "DOLBY_VISION_PROFILE_DV_ONLY": 1,
        "DOLBY_VISION_PROFILE_DV_HDR10": 2,
    },
    "suyori.common.v1.EpisodeKind": {
        "EPISODE_KIND_UNSPECIFIED": 0,
        "EPISODE_KIND_REGULAR": 1,
        "EPISODE_KIND_SPECIAL": 2,
        "EPISODE_KIND_CREDIT": 3,
        "EPISODE_KIND_TRAILER": 4,
        "EPISODE_KIND_PARODY": 5,
        "EPISODE_KIND_OTHER": 6,
    },
    "suyori.common.v1.HardwareAccelKind": {
        "HARDWARE_ACCEL_KIND_UNSPECIFIED": 0,
        "HARDWARE_ACCEL_KIND_NONE": 1,
        "HARDWARE_ACCEL_KIND_QSV": 2,
        "HARDWARE_ACCEL_KIND_VAAPI": 3,
        "HARDWARE_ACCEL_KIND_NVENC": 4,
    },
    "suyori.common.v1.HdrProfile": {
        "HDR_PROFILE_UNSPECIFIED": 0,
        "HDR_PROFILE_SDR": 1,
        "HDR_PROFILE_HDR10": 2,
        "HDR_PROFILE_HDR10_PLUS": 3,
        "HDR_PROFILE_DOLBY_VISION": 4,
        "HDR_PROFILE_HLG": 5,
    },
    "suyori.common.v1.HealthState": {
        "HEALTH_STATE_UNSPECIFIED": 0,
        "HEALTH_STATE_HEALTHY": 1,
        "HEALTH_STATE_DEGRADED": 2,
        "HEALTH_STATE_UNHEALTHY": 3,
    },
    "suyori.common.v1.MediaDomain": {
        "MEDIA_DOMAIN_UNSPECIFIED": 0,
        "MEDIA_DOMAIN_ANIME": 1,
        "MEDIA_DOMAIN_SHOW": 2,
        "MEDIA_DOMAIN_MOVIE": 3,
    },
    "suyori.common.v1.RelationType": {
        "RELATION_TYPE_UNSPECIFIED": 0,
        "RELATION_TYPE_PREQUEL": 1,
        "RELATION_TYPE_SEQUEL": 2,
        "RELATION_TYPE_SIDE_STORY": 3,
        "RELATION_TYPE_SPIN_OFF": 4,
        "RELATION_TYPE_ADAPTATION": 5,
        "RELATION_TYPE_PARENT": 6,
        "RELATION_TYPE_SUMMARY": 7,
        "RELATION_TYPE_ALTERNATIVE": 8,
        "RELATION_TYPE_COLLECTION": 9,
    },
    "suyori.common.v1.ReleaseStatus": {
        "RELEASE_STATUS_UNSPECIFIED": 0,
        "RELEASE_STATUS_RELEASING": 1,
        "RELEASE_STATUS_FINISHED": 2,
        "RELEASE_STATUS_NOT_YET_RELEASED": 3,
        "RELEASE_STATUS_CANCELLED": 4,
        "RELEASE_STATUS_HIATUS": 5,
    },
    "suyori.common.v1.SyncRole": {
        "SYNC_ROLE_UNSPECIFIED": 0,
        "SYNC_ROLE_BIDIRECTIONAL": 1,
        "SYNC_ROLE_PUSH_ONLY": 2,
        "SYNC_ROLE_PULL_ONLY": 3,
    },
    "suyori.common.v1.WatchStatus": {
        "WATCH_STATUS_UNSPECIFIED": 0,
        "WATCH_STATUS_WATCHING": 1,
        "WATCH_STATUS_REWATCHING": 2,
        "WATCH_STATUS_PAUSED": 3,
        "WATCH_STATUS_COMPLETED": 4,
        "WATCH_STATUS_PLAN_TO_WATCH": 5,
        "WATCH_STATUS_DROPPED": 6,
    },
    "suyori.plugin.v1.AvailabilityState": {
        "AVAILABILITY_STATE_UNSPECIFIED": 0,
        "AVAILABILITY_STATE_INSTANT_CACHED": 1,
        "AVAILABILITY_STATE_ON_DEMAND_STREAMABLE": 2,
        "AVAILABILITY_STATE_UNCACHED_DOWNLOAD_REQUIRED": 3,
        "AVAILABILITY_STATE_UNAVAILABLE": 4,
    },
    "suyori.plugin.v1.MediaSegmentKind": {
        "MEDIA_SEGMENT_KIND_UNSPECIFIED": 0,
        "MEDIA_SEGMENT_KIND_INTRO": 1,
        "MEDIA_SEGMENT_KIND_OUTRO": 2,
        "MEDIA_SEGMENT_KIND_RECAP": 3,
        "MEDIA_SEGMENT_KIND_PREVIEW": 4,
        "MEDIA_SEGMENT_KIND_CREDITS": 5,
    },
    "suyori.plugin.v1.PluginCategory": {
        "PLUGIN_CATEGORY_UNSPECIFIED": 0,
        "PLUGIN_CATEGORY_IDENTITY": 1,
        "PLUGIN_CATEGORY_LIBRARY": 2,
        "PLUGIN_CATEGORY_METADATA": 3,
        "PLUGIN_CATEGORY_MAPPING": 4,
        "PLUGIN_CATEGORY_CATALOG": 5,
        "PLUGIN_CATEGORY_RECOMMENDATION": 6,
        "PLUGIN_CATEGORY_INDEXER": 7,
        "PLUGIN_CATEGORY_RELEASE_INTELLIGENCE": 8,
        "PLUGIN_CATEGORY_SOURCE": 9,
        "PLUGIN_CATEGORY_STORAGE": 10,
        "PLUGIN_CATEGORY_SUBTITLES": 11,
        "PLUGIN_CATEGORY_PLAYBACK_ENRICHMENT": 12,
        "PLUGIN_CATEGORY_PLAYBACK_TRANSFORM": 13,
        "PLUGIN_CATEGORY_NOTIFICATIONS": 14,
        "PLUGIN_CATEGORY_PRESENCE": 15,
        "PLUGIN_CATEGORY_IMPORT_EXPORT": 16,
    },
    "suyori.plugin.v1.ReleaseProtocol": {
        "RELEASE_PROTOCOL_UNSPECIFIED": 0,
        "RELEASE_PROTOCOL_BITTORRENT": 1,
        "RELEASE_PROTOCOL_USENET_NZB": 2,
        "RELEASE_PROTOCOL_HTTP_DIRECT": 3,
        "RELEASE_PROTOCOL_STORAGE_PATH": 4,
    },
}

ENUM_NUMBER_TO_NAME: Final[dict[str, dict[int, str]]] = {
    fqn: {num: name for name, num in mapping.items()} for fqn, mapping in ENUM_NAME_TO_NUMBER.items()
}

MESSAGE_DESCRIPTORS: Final[dict[str, tuple[FieldDescriptor, ...]]] = {
    "suyori.api.v1.AiringScheduleEntry": (
        FieldDescriptor(1, 'media', 'media', 'message', 'suyori.api.v1.CanonicalMedia'),
        FieldDescriptor(2, 'episode', 'episode', 'message', 'suyori.plugin.v1.EpisodeMetadata'),
    ),
    "suyori.api.v1.AuthProviderInfo": (
        FieldDescriptor(1, 'plugin_id', 'pluginId', 'scalar', 'string'),
        FieldDescriptor(2, 'display_name', 'displayName', 'scalar', 'string'),
        FieldDescriptor(3, 'supports_oidc_pkce', 'supportsOidcPkce', 'scalar', 'bool'),
        FieldDescriptor(4, 'supports_device_flow', 'supportsDeviceFlow', 'scalar', 'bool'),
    ),
    "suyori.api.v1.BeginDeviceLoginRequest": (
        FieldDescriptor(1, 'plugin_id', 'pluginId', 'scalar', 'string'),
    ),
    "suyori.api.v1.BeginDeviceLoginResponse": (
        FieldDescriptor(1, 'device_code', 'deviceCode', 'scalar', 'string'),
        FieldDescriptor(2, 'user_code', 'userCode', 'scalar', 'string'),
        FieldDescriptor(3, 'verification_uri', 'verificationUri', 'scalar', 'string'),
        FieldDescriptor(4, 'verification_uri_complete', 'verificationUriComplete', 'scalar', 'string'),
        FieldDescriptor(5, 'expires_in_seconds', 'expiresInSeconds', 'scalar', 'uint32'),
        FieldDescriptor(6, 'poll_interval_seconds', 'pollIntervalSeconds', 'scalar', 'uint32'),
    ),
    "suyori.api.v1.BeginLoginRequest": (
        FieldDescriptor(1, 'plugin_id', 'pluginId', 'scalar', 'string'),
        FieldDescriptor(2, 'redirect_uri', 'redirectUri', 'scalar', 'string'),
        FieldDescriptor(3, 'code_challenge', 'codeChallenge', 'scalar', 'string'),
        FieldDescriptor(4, 'code_challenge_method', 'codeChallengeMethod', 'scalar', 'string'),
    ),
    "suyori.api.v1.BeginLoginResponse": (
        FieldDescriptor(1, 'authorization_url', 'authorizationUrl', 'scalar', 'string'),
        FieldDescriptor(2, 'state', 'state', 'scalar', 'string'),
    ),
    "suyori.api.v1.CanonicalMedia": (
        FieldDescriptor(1, 'ref', 'ref', 'message', 'suyori.common.v1.CanonicalRef'),
        FieldDescriptor(2, 'metadata', 'metadata', 'message', 'suyori.plugin.v1.MediaMetadata'),
        FieldDescriptor(3, 'profile_entry', 'profileEntry', 'message', 'suyori.api.v1.LibraryEntry', optional=True),
    ),
    "suyori.api.v1.CanonicalMediaRelation": (
        FieldDescriptor(1, 'relation_type', 'relationType', 'enum', 'suyori.common.v1.RelationType'),
        FieldDescriptor(2, 'target', 'target', 'message', 'suyori.common.v1.CanonicalRef'),
        FieldDescriptor(3, 'titles', 'titles', 'message', 'suyori.common.v1.LocalizedText', repeated=True),
    ),
    "suyori.api.v1.CompleteProfileTrackerOAuthRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'plugin_id', 'pluginId', 'scalar', 'string'),
        FieldDescriptor(3, 'code', 'code', 'scalar', 'string'),
        FieldDescriptor(4, 'state', 'state', 'scalar', 'string'),
        FieldDescriptor(5, 'redirect_uri', 'redirectUri', 'scalar', 'string'),
    ),
    "suyori.api.v1.CompleteProfileTrackerOAuthResponse": (
        FieldDescriptor(1, 'link', 'link', 'message', 'suyori.api.v1.TrackerLinkSummary'),
    ),
    "suyori.api.v1.CreateProfileRequest": (
        FieldDescriptor(1, 'name', 'name', 'scalar', 'string'),
    ),
    "suyori.api.v1.CreateProfileResponse": (
        FieldDescriptor(1, 'profile', 'profile', 'message', 'suyori.api.v1.Profile'),
    ),
    "suyori.api.v1.CreateWatchTogetherRoomRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'canonical_media_id', 'canonicalMediaId', 'scalar', 'string'),
        FieldDescriptor(3, 'canonical_episode_id', 'canonicalEpisodeId', 'scalar', 'string', optional=True),
    ),
    "suyori.api.v1.CreateWatchTogetherRoomResponse": (
        FieldDescriptor(1, 'room', 'room', 'message', 'suyori.api.v1.WatchTogetherRoom'),
    ),
    "suyori.api.v1.DeleteLibraryEntryRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'canonical_media_id', 'canonicalMediaId', 'scalar', 'string'),
    ),
    "suyori.api.v1.DeleteLibraryEntryResponse": (
        FieldDescriptor(1, 'deleted', 'deleted', 'scalar', 'bool'),
    ),
    "suyori.api.v1.DeleteProfileRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
    ),
    "suyori.api.v1.DeleteProfileResponse": (
    ),
    "suyori.api.v1.EvaluateSmartViewRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'view_id', 'viewId', 'scalar', 'string'),
        FieldDescriptor(3, 'page', 'page', 'message', 'suyori.common.v1.PageRequest'),
    ),
    "suyori.api.v1.EvaluateSmartViewResponse": (
        FieldDescriptor(1, 'view_id', 'viewId', 'scalar', 'string'),
        FieldDescriptor(2, 'title', 'title', 'scalar', 'string'),
        FieldDescriptor(3, 'degraded', 'degraded', 'scalar', 'bool'),
        FieldDescriptor(4, 'items', 'items', 'message', 'suyori.api.v1.CanonicalMedia', repeated=True),
        FieldDescriptor(5, 'page', 'page', 'message', 'suyori.common.v1.PageResponse'),
    ),
    "suyori.api.v1.ExportUserDataRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string', optional=True),
    ),
    "suyori.api.v1.ExportUserDataResponse": (
        FieldDescriptor(1, 'archive_chunk', 'archiveChunk', 'scalar', 'bytes'),
    ),
    "suyori.api.v1.FetchSubtitleRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'source_plugin_id', 'sourcePluginId', 'scalar', 'string'),
        FieldDescriptor(3, 'track_id', 'trackId', 'scalar', 'string'),
    ),
    "suyori.api.v1.FetchSubtitleResponse": (
        FieldDescriptor(1, 'format', 'format', 'scalar', 'string'),
        FieldDescriptor(2, 'content_type', 'contentType', 'scalar', 'string'),
        FieldDescriptor(3, 'payload', 'payload', 'scalar', 'bytes'),
    ),
    "suyori.api.v1.FinishLoginRequest": (
        FieldDescriptor(1, 'plugin_id', 'pluginId', 'scalar', 'string'),
        FieldDescriptor(2, 'code', 'code', 'scalar', 'string'),
        FieldDescriptor(3, 'state', 'state', 'scalar', 'string'),
        FieldDescriptor(4, 'redirect_uri', 'redirectUri', 'scalar', 'string'),
        FieldDescriptor(5, 'code_verifier', 'codeVerifier', 'scalar', 'string'),
    ),
    "suyori.api.v1.FinishLoginResponse": (
        FieldDescriptor(1, 'tokens', 'tokens', 'message', 'suyori.api.v1.SessionTokens'),
        FieldDescriptor(2, 'user', 'user', 'message', 'suyori.api.v1.UserAccount'),
    ),
    "suyori.api.v1.GetAiringScheduleRequest": (
        FieldDescriptor(1, 'start_at', 'startAt', 'message', 'google.protobuf.Timestamp'),
        FieldDescriptor(2, 'end_at', 'endAt', 'message', 'google.protobuf.Timestamp'),
        FieldDescriptor(3, 'domain', 'domain', 'enum', 'suyori.common.v1.MediaDomain', optional=True),
        FieldDescriptor(4, 'profile_id', 'profileId', 'scalar', 'string', optional=True),
        FieldDescriptor(5, 'page', 'page', 'message', 'suyori.common.v1.PageRequest'),
    ),
    "suyori.api.v1.GetAiringScheduleResponse": (
        FieldDescriptor(1, 'entries', 'entries', 'message', 'suyori.api.v1.AiringScheduleEntry', repeated=True),
        FieldDescriptor(2, 'page', 'page', 'message', 'suyori.common.v1.PageResponse'),
    ),
    "suyori.api.v1.GetCurrentUserRequest": (
    ),
    "suyori.api.v1.GetCurrentUserResponse": (
        FieldDescriptor(1, 'user', 'user', 'message', 'suyori.api.v1.UserAccount'),
    ),
    "suyori.api.v1.GetLayoutRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'placement', 'placement', 'scalar', 'string'),
        FieldDescriptor(3, 'items_per_shelf', 'itemsPerShelf', 'scalar', 'uint32'),
    ),
    "suyori.api.v1.GetLayoutResponse": (
        FieldDescriptor(1, 'shelves', 'shelves', 'message', 'suyori.api.v1.RenderedShelf', repeated=True),
        FieldDescriptor(2, 'profile_customization_allowed', 'profileCustomizationAllowed', 'scalar', 'bool'),
    ),
    "suyori.api.v1.GetLibraryEntryRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'canonical_media_id', 'canonicalMediaId', 'scalar', 'string'),
    ),
    "suyori.api.v1.GetLibraryEntryResponse": (
        FieldDescriptor(1, 'entry', 'entry', 'message', 'suyori.api.v1.LibraryEntry', optional=True),
    ),
    "suyori.api.v1.GetMediaRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'canonical_media_id', 'canonicalMediaId', 'scalar', 'string'),
        FieldDescriptor(3, 'file_client', 'fileClient', 'message', 'suyori.common.v1.ClientCapabilities', optional=True),
    ),
    "suyori.api.v1.GetMediaResponse": (
        FieldDescriptor(1, 'media', 'media', 'message', 'suyori.api.v1.CanonicalMedia'),
        FieldDescriptor(2, 'episodes', 'episodes', 'message', 'suyori.plugin.v1.EpisodeMetadata', repeated=True),
        FieldDescriptor(3, 'relations', 'relations', 'message', 'suyori.api.v1.CanonicalMediaRelation', repeated=True),
        FieldDescriptor(4, 'file_inventory', 'fileInventory', 'message', 'suyori.api.v1.MediaFileInventory', optional=True),
        FieldDescriptor(5, 'episode_progress', 'episodeProgress', 'message', 'suyori.api.v1.PlaybackResumeState', repeated=True),
    ),
    "suyori.api.v1.GetServerTimeRequest": (
    ),
    "suyori.api.v1.GetServerTimeResponse": (
        FieldDescriptor(1, 'server_time', 'serverTime', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.api.v1.ImportUserDataOptions": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string', optional=True),
        FieldDescriptor(2, 'dry_run', 'dryRun', 'scalar', 'bool'),
        FieldDescriptor(3, 'merge_policy', 'mergePolicy', 'enum', 'suyori.api.v1.ImportMergePolicy'),
    ),
    "suyori.api.v1.ImportUserDataRequest": (
        FieldDescriptor(1, 'options', 'options', 'message', 'suyori.api.v1.ImportUserDataOptions', oneof_group='payload'),
        FieldDescriptor(2, 'archive_chunk', 'archiveChunk', 'scalar', 'bytes', oneof_group='payload'),
    ),
    "suyori.api.v1.ImportUserDataResponse": (
        FieldDescriptor(1, 'archive_id', 'archiveId', 'scalar', 'string'),
        FieldDescriptor(2, 'dry_run', 'dryRun', 'scalar', 'bool'),
        FieldDescriptor(3, 'inserted_records', 'insertedRecords', 'scalar', 'uint64'),
        FieldDescriptor(4, 'updated_records', 'updatedRecords', 'scalar', 'uint64'),
        FieldDescriptor(5, 'skipped_records', 'skippedRecords', 'scalar', 'uint64'),
    ),
    "suyori.api.v1.JoinWatchTogetherRoomRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'room_id', 'roomId', 'scalar', 'string'),
    ),
    "suyori.api.v1.JoinWatchTogetherRoomResponse": (
        FieldDescriptor(1, 'room', 'room', 'message', 'suyori.api.v1.WatchTogetherRoom'),
    ),
    "suyori.api.v1.LeaveWatchTogetherRoomRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'room_id', 'roomId', 'scalar', 'string'),
    ),
    "suyori.api.v1.LeaveWatchTogetherRoomResponse": (
    ),
    "suyori.api.v1.LibraryEntry": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'media', 'media', 'message', 'suyori.common.v1.CanonicalRef'),
        FieldDescriptor(3, 'status', 'status', 'enum', 'suyori.common.v1.WatchStatus'),
        FieldDescriptor(4, 'progress_count', 'progressCount', 'scalar', 'uint32'),
        FieldDescriptor(5, 'watched_episode_ids', 'watchedEpisodeIds', 'scalar', 'string', repeated=True),
        FieldDescriptor(6, 'rewatch_count', 'rewatchCount', 'scalar', 'uint32'),
        FieldDescriptor(7, 'score_normalized', 'scoreNormalized', 'scalar', 'uint32', optional=True),
        FieldDescriptor(8, 'started_at', 'startedAt', 'message', 'google.protobuf.Timestamp', optional=True),
        FieldDescriptor(9, 'completed_at', 'completedAt', 'message', 'google.protobuf.Timestamp', optional=True),
        FieldDescriptor(10, 'updated_at', 'updatedAt', 'message', 'google.protobuf.Timestamp'),
        FieldDescriptor(11, 'notes', 'notes', 'scalar', 'string'),
        FieldDescriptor(12, 'is_private', 'isPrivate', 'scalar', 'bool'),
        FieldDescriptor(13, 'custom_lists', 'customLists', 'scalar', 'string', repeated=True),
        FieldDescriptor(14, 'resume', 'resume', 'message', 'suyori.api.v1.PlaybackResumeState', optional=True),
    ),
    "suyori.api.v1.ListAuthProvidersRequest": (
    ),
    "suyori.api.v1.ListAuthProvidersResponse": (
        FieldDescriptor(1, 'providers', 'providers', 'message', 'suyori.api.v1.AuthProviderInfo', repeated=True),
    ),
    "suyori.api.v1.ListLibraryEntriesRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'domain', 'domain', 'enum', 'suyori.common.v1.MediaDomain', optional=True),
        FieldDescriptor(3, 'statuses', 'statuses', 'enum', 'suyori.common.v1.WatchStatus', repeated=True),
        FieldDescriptor(4, 'page', 'page', 'message', 'suyori.common.v1.PageRequest'),
        FieldDescriptor(5, 'include_media', 'includeMedia', 'scalar', 'bool'),
    ),
    "suyori.api.v1.ListLibraryEntriesResponse": (
        FieldDescriptor(1, 'entries', 'entries', 'message', 'suyori.api.v1.LibraryEntry', repeated=True),
        FieldDescriptor(2, 'page', 'page', 'message', 'suyori.common.v1.PageResponse'),
        FieldDescriptor(3, 'media', 'media', 'message', 'suyori.api.v1.CanonicalMedia', repeated=True),
    ),
    "suyori.api.v1.ListPlaybackOptionsRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'canonical_media_id', 'canonicalMediaId', 'scalar', 'string'),
        FieldDescriptor(3, 'canonical_episode_id', 'canonicalEpisodeId', 'scalar', 'string', optional=True),
        FieldDescriptor(4, 'client', 'client', 'message', 'suyori.common.v1.ClientCapabilities'),
        FieldDescriptor(5, 'bypass_discovery_cache', 'bypassDiscoveryCache', 'scalar', 'bool'),
    ),
    "suyori.api.v1.ListPlaybackOptionsResponse": (
        FieldDescriptor(1, 'options', 'options', 'message', 'suyori.api.v1.RankedStreamOption', repeated=True),
        FieldDescriptor(2, 'trace', 'trace', 'message', 'suyori.common.v1.FallbackTrace', optional=True),
    ),
    "suyori.api.v1.ListProfilesRequest": (
    ),
    "suyori.api.v1.ListProfilesResponse": (
        FieldDescriptor(1, 'profiles', 'profiles', 'message', 'suyori.api.v1.Profile', repeated=True),
        FieldDescriptor(2, 'available_trackers', 'availableTrackers', 'message', 'suyori.api.v1.TrackerProvider', repeated=True),
    ),
    "suyori.api.v1.ListSyncConflictsRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'page', 'page', 'message', 'suyori.common.v1.PageRequest'),
    ),
    "suyori.api.v1.ListSyncConflictsResponse": (
        FieldDescriptor(1, 'conflicts', 'conflicts', 'message', 'suyori.api.v1.SyncConflict', repeated=True),
        FieldDescriptor(2, 'page', 'page', 'message', 'suyori.common.v1.PageResponse'),
    ),
    "suyori.api.v1.LogoutRequest": (
    ),
    "suyori.api.v1.LogoutResponse": (
    ),
    "suyori.api.v1.MarkEpisodeWatchedRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'canonical_media_id', 'canonicalMediaId', 'scalar', 'string'),
        FieldDescriptor(3, 'canonical_episode_id', 'canonicalEpisodeId', 'scalar', 'string'),
        FieldDescriptor(4, 'watched', 'watched', 'scalar', 'bool'),
        FieldDescriptor(5, 'position_seconds', 'positionSeconds', 'scalar', 'double', optional=True),
        FieldDescriptor(6, 'duration_seconds', 'durationSeconds', 'scalar', 'double', optional=True),
        FieldDescriptor(7, 'idempotency_key', 'idempotencyKey', 'scalar', 'string'),
        FieldDescriptor(8, 'watched_at', 'watchedAt', 'message', 'google.protobuf.Timestamp', optional=True),
    ),
    "suyori.api.v1.MarkEpisodeWatchedResponse": (
        FieldDescriptor(1, 'entry', 'entry', 'message', 'suyori.api.v1.LibraryEntry'),
    ),
    "suyori.api.v1.MediaFile": (
        FieldDescriptor(1, 'option_id', 'optionId', 'scalar', 'string'),
        FieldDescriptor(2, 'canonical_episode_id', 'canonicalEpisodeId', 'scalar', 'string', optional=True),
        FieldDescriptor(3, 'container', 'container', 'scalar', 'string'),
        FieldDescriptor(4, 'size_bytes', 'sizeBytes', 'scalar', 'uint64'),
        FieldDescriptor(5, 'modified_at', 'modifiedAt', 'message', 'google.protobuf.Timestamp', optional=True),
    ),
    "suyori.api.v1.MediaFileInventory": (
        FieldDescriptor(1, 'files', 'files', 'message', 'suyori.api.v1.MediaFile', repeated=True),
    ),
    "suyori.api.v1.PlaybackPreferences": (
        FieldDescriptor(1, 'preferred_audio_languages', 'preferredAudioLanguages', 'scalar', 'string', repeated=True),
        FieldDescriptor(2, 'preferred_subtitle_languages', 'preferredSubtitleLanguages', 'scalar', 'string', repeated=True),
        FieldDescriptor(3, 'auto_skip_intro', 'autoSkipIntro', 'scalar', 'bool'),
        FieldDescriptor(4, 'auto_skip_outro', 'autoSkipOutro', 'scalar', 'bool'),
        FieldDescriptor(5, 'prefer_original_audio', 'preferOriginalAudio', 'scalar', 'bool'),
        FieldDescriptor(6, 'presence_plugin_id', 'presencePluginId', 'scalar', 'string', optional=True),
        FieldDescriptor(7, 'stream_selection_mode', 'streamSelectionMode', 'enum', 'suyori.api.v1.StreamSelectionMode', optional=True),
    ),
    "suyori.api.v1.PlaybackResumeState": (
        FieldDescriptor(1, 'canonical_episode_id', 'canonicalEpisodeId', 'scalar', 'string', optional=True),
        FieldDescriptor(2, 'position_seconds', 'positionSeconds', 'scalar', 'double'),
        FieldDescriptor(3, 'duration_seconds', 'durationSeconds', 'scalar', 'double'),
        FieldDescriptor(4, 'updated_at', 'updatedAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.api.v1.PollDeviceLoginRequest": (
        FieldDescriptor(1, 'plugin_id', 'pluginId', 'scalar', 'string'),
        FieldDescriptor(2, 'device_code', 'deviceCode', 'scalar', 'string'),
    ),
    "suyori.api.v1.PollDeviceLoginResponse": (
        FieldDescriptor(1, 'pending', 'pending', 'scalar', 'bool'),
        FieldDescriptor(2, 'tokens', 'tokens', 'message', 'suyori.api.v1.SessionTokens', optional=True),
        FieldDescriptor(3, 'user', 'user', 'message', 'suyori.api.v1.UserAccount', optional=True),
    ),
    "suyori.api.v1.Profile": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'user_id', 'userId', 'scalar', 'string'),
        FieldDescriptor(3, 'name', 'name', 'scalar', 'string'),
        FieldDescriptor(4, 'is_default', 'isDefault', 'scalar', 'bool'),
        FieldDescriptor(5, 'playback_preferences', 'playbackPreferences', 'message', 'suyori.api.v1.PlaybackPreferences'),
        FieldDescriptor(6, 'tracker_links', 'trackerLinks', 'message', 'suyori.api.v1.TrackerLinkSummary', repeated=True),
        FieldDescriptor(7, 'default_domain', 'defaultDomain', 'enum', 'suyori.common.v1.MediaDomain', optional=True),
        FieldDescriptor(8, 'available_presence_plugin_ids', 'availablePresencePluginIds', 'scalar', 'string', repeated=True),
    ),
    "suyori.api.v1.RankedStreamOption": (
        FieldDescriptor(1, 'option_id', 'optionId', 'scalar', 'string'),
        FieldDescriptor(2, 'release_title', 'releaseTitle', 'scalar', 'string'),
        FieldDescriptor(3, 'total_score', 'totalScore', 'scalar', 'int32'),
        FieldDescriptor(4, 'badges', 'badges', 'scalar', 'string', repeated=True),
        FieldDescriptor(5, 'availability', 'availability', 'enum', 'suyori.plugin.v1.AvailabilityState'),
        FieldDescriptor(6, 'predicted_mode', 'predictedMode', 'enum', 'suyori.common.v1.DeliveryMode'),
        FieldDescriptor(7, 'size_bytes', 'sizeBytes', 'scalar', 'uint64'),
        FieldDescriptor(8, 'height', 'height', 'scalar', 'uint32', optional=True),
        FieldDescriptor(9, 'video_codec', 'videoCodec', 'scalar', 'string', optional=True),
        FieldDescriptor(10, 'audio_codec', 'audioCodec', 'scalar', 'string', optional=True),
        FieldDescriptor(11, 'hdr_profile', 'hdrProfile', 'enum', 'suyori.common.v1.HdrProfile', optional=True),
        FieldDescriptor(12, 'audio_channels', 'audioChannels', 'scalar', 'uint32', optional=True),
        FieldDescriptor(13, 'dual_audio', 'dualAudio', 'scalar', 'bool', optional=True),
        FieldDescriptor(14, 'audio_languages', 'audioLanguages', 'scalar', 'string', repeated=True),
        FieldDescriptor(15, 'subtitle_languages', 'subtitleLanguages', 'scalar', 'string', repeated=True),
        FieldDescriptor(16, 'release_group', 'releaseGroup', 'scalar', 'string', optional=True),
        FieldDescriptor(17, 'revision_tag', 'revisionTag', 'scalar', 'string', optional=True),
        FieldDescriptor(18, 'dolby_vision_profile', 'dolbyVisionProfile', 'enum', 'suyori.common.v1.DolbyVisionProfile', optional=True),
        FieldDescriptor(19, 'per_episode_size_bytes', 'perEpisodeSizeBytes', 'scalar', 'uint64', optional=True),
        FieldDescriptor(20, 'is_season_pack', 'isSeasonPack', 'scalar', 'bool', optional=True),
        FieldDescriptor(21, 'merged_indexer_ids', 'mergedIndexerIds', 'scalar', 'string', repeated=True),
        FieldDescriptor(22, 'content_identity', 'contentIdentity', 'scalar', 'string', optional=True),
        FieldDescriptor(23, 'bit_depth', 'bitDepth', 'scalar', 'uint32', optional=True),
        FieldDescriptor(24, 'source_tier', 'sourceTier', 'scalar', 'string', optional=True),
        FieldDescriptor(25, 'bitrate_kbps', 'bitrateKbps', 'scalar', 'uint32', optional=True),
        FieldDescriptor(26, 'tags', 'tags', 'scalar', 'string', repeated=True),
        FieldDescriptor(27, 'cache_progress', 'cacheProgress', 'message', 'suyori.common.v1.CacheProgress', optional=True),
        FieldDescriptor(28, 'acquisition_allowed', 'acquisitionAllowed', 'scalar', 'bool'),
    ),
    "suyori.api.v1.RefreshSessionRequest": (
        FieldDescriptor(1, 'refresh_token', 'refreshToken', 'scalar', 'string'),
    ),
    "suyori.api.v1.RefreshSessionResponse": (
        FieldDescriptor(1, 'tokens', 'tokens', 'message', 'suyori.api.v1.SessionTokens'),
        FieldDescriptor(2, 'user', 'user', 'message', 'suyori.api.v1.UserAccount'),
    ),
    "suyori.api.v1.RenderedShelf": (
        FieldDescriptor(1, 'shelf_id', 'shelfId', 'scalar', 'string'),
        FieldDescriptor(2, 'title', 'title', 'scalar', 'string'),
        FieldDescriptor(3, 'placement', 'placement', 'scalar', 'string'),
        FieldDescriptor(4, 'degraded', 'degraded', 'scalar', 'bool'),
        FieldDescriptor(5, 'degradation_reason', 'degradationReason', 'scalar', 'string'),
        FieldDescriptor(6, 'items', 'items', 'message', 'suyori.api.v1.CanonicalMedia', repeated=True),
        FieldDescriptor(7, 'page', 'page', 'message', 'suyori.common.v1.PageResponse'),
    ),
    "suyori.api.v1.ReportPlaybackFailureRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'playback_session_id', 'playbackSessionId', 'scalar', 'string'),
        FieldDescriptor(3, 'reason', 'reason', 'enum', 'suyori.api.v1.PlaybackFailureReason'),
        FieldDescriptor(4, 'exclude_option_ids', 'excludeOptionIds', 'scalar', 'string', repeated=True),
    ),
    "suyori.api.v1.ReportPlaybackFailureResponse": (
        FieldDescriptor(1, 'playback', 'playback', 'message', 'suyori.api.v1.ResolvePlaybackResponse'),
    ),
    "suyori.api.v1.ReportPlaybackProgressRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'canonical_media_id', 'canonicalMediaId', 'scalar', 'string'),
        FieldDescriptor(3, 'canonical_episode_id', 'canonicalEpisodeId', 'scalar', 'string', optional=True),
        FieldDescriptor(4, 'position_seconds', 'positionSeconds', 'scalar', 'double'),
        FieldDescriptor(5, 'duration_seconds', 'durationSeconds', 'scalar', 'double'),
        FieldDescriptor(6, 'paused', 'paused', 'scalar', 'bool'),
        FieldDescriptor(7, 'playback_session_id', 'playbackSessionId', 'scalar', 'string'),
        FieldDescriptor(8, 'idempotency_key', 'idempotencyKey', 'scalar', 'string'),
        FieldDescriptor(9, 'recorded_at', 'recordedAt', 'message', 'google.protobuf.Timestamp', optional=True),
    ),
    "suyori.api.v1.ReportPlaybackProgressResponse": (
        FieldDescriptor(1, 'auto_marked_watched', 'autoMarkedWatched', 'scalar', 'bool'),
    ),
    "suyori.api.v1.ResolvePlaybackRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'canonical_media_id', 'canonicalMediaId', 'scalar', 'string'),
        FieldDescriptor(3, 'canonical_episode_id', 'canonicalEpisodeId', 'scalar', 'string', optional=True),
        FieldDescriptor(4, 'client', 'client', 'message', 'suyori.common.v1.ClientCapabilities'),
        FieldDescriptor(5, 'preferred_option_id', 'preferredOptionId', 'scalar', 'string', optional=True),
        FieldDescriptor(6, 'exclude_option_ids', 'excludeOptionIds', 'scalar', 'string', repeated=True),
        FieldDescriptor(7, 'bypass_discovery_cache', 'bypassDiscoveryCache', 'scalar', 'bool'),
        FieldDescriptor(8, 'acquire_uncached', 'acquireUncached', 'scalar', 'bool'),
        FieldDescriptor(9, 'acquisition_session_id', 'acquisitionSessionId', 'scalar', 'string', optional=True),
    ),
    "suyori.api.v1.ResolvePlaybackResponse": (
        FieldDescriptor(1, 'primary_stream', 'primaryStream', 'message', 'suyori.plugin.v1.MediaStreamDescriptor'),
        FieldDescriptor(2, 'fallback_options', 'fallbackOptions', 'message', 'suyori.api.v1.RankedStreamOption', repeated=True),
        FieldDescriptor(3, 'subtitles', 'subtitles', 'message', 'suyori.plugin.v1.SubtitleTrack', repeated=True),
        FieldDescriptor(4, 'segments', 'segments', 'message', 'suyori.plugin.v1.MediaSegment', repeated=True),
        FieldDescriptor(5, 'chapters', 'chapters', 'message', 'suyori.plugin.v1.ChapterMark', repeated=True),
        FieldDescriptor(6, 'trickplay', 'trickplay', 'message', 'suyori.plugin.v1.TrickplaySheet', optional=True),
        FieldDescriptor(7, 'trace', 'trace', 'message', 'suyori.common.v1.FallbackTrace'),
        FieldDescriptor(8, 'font_urls', 'fontUrls', 'scalar', 'string', repeated=True),
        FieldDescriptor(9, 'alternative_options', 'alternativeOptions', 'message', 'suyori.api.v1.RankedStreamOption', repeated=True),
        FieldDescriptor(10, 'selected_option_id', 'selectedOptionId', 'scalar', 'string'),
        FieldDescriptor(11, 'cache_progress', 'cacheProgress', 'message', 'suyori.common.v1.CacheProgress', optional=True),
        FieldDescriptor(12, 'acquisition_session_id', 'acquisitionSessionId', 'scalar', 'string', optional=True),
        FieldDescriptor(13, 'acquisition_expires_at', 'acquisitionExpiresAt', 'message', 'google.protobuf.Timestamp', optional=True),
    ),
    "suyori.api.v1.ResolveSyncConflictRequest": (
        FieldDescriptor(1, 'conflict_id', 'conflictId', 'scalar', 'string'),
        FieldDescriptor(2, 'resolution', 'resolution', 'enum', 'suyori.common.v1.ConflictPolicy'),
        FieldDescriptor(3, 'profile_id', 'profileId', 'scalar', 'string'),
    ),
    "suyori.api.v1.ResolveSyncConflictResponse": (
        FieldDescriptor(1, 'entry', 'entry', 'message', 'suyori.api.v1.LibraryEntry'),
    ),
    "suyori.api.v1.SearchMediaRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'domain', 'domain', 'enum', 'suyori.common.v1.MediaDomain', optional=True),
        FieldDescriptor(3, 'query', 'query', 'scalar', 'string'),
        FieldDescriptor(4, 'page', 'page', 'message', 'suyori.common.v1.PageRequest'),
    ),
    "suyori.api.v1.SearchMediaResponse": (
        FieldDescriptor(1, 'items', 'items', 'message', 'suyori.api.v1.CanonicalMedia', repeated=True),
        FieldDescriptor(2, 'page', 'page', 'message', 'suyori.common.v1.PageResponse'),
    ),
    "suyori.api.v1.SessionTokens": (
        FieldDescriptor(1, 'access_token', 'accessToken', 'scalar', 'string'),
        FieldDescriptor(2, 'refresh_token', 'refreshToken', 'scalar', 'string'),
        FieldDescriptor(3, 'expires_at', 'expiresAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.api.v1.StartProfileTrackerOAuthRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'plugin_id', 'pluginId', 'scalar', 'string'),
        FieldDescriptor(3, 'redirect_uri', 'redirectUri', 'scalar', 'string'),
    ),
    "suyori.api.v1.StartProfileTrackerOAuthResponse": (
        FieldDescriptor(1, 'authorization_url', 'authorizationUrl', 'scalar', 'string'),
        FieldDescriptor(2, 'state', 'state', 'scalar', 'string'),
    ),
    "suyori.api.v1.StopPlaybackSessionRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'playback_session_id', 'playbackSessionId', 'scalar', 'string'),
    ),
    "suyori.api.v1.StopPlaybackSessionResponse": (
        FieldDescriptor(1, 'released', 'released', 'scalar', 'bool'),
    ),
    "suyori.api.v1.SyncConflict": (
        FieldDescriptor(1, 'conflict_id', 'conflictId', 'scalar', 'string'),
        FieldDescriptor(2, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(3, 'media', 'media', 'message', 'suyori.common.v1.CanonicalRef'),
        FieldDescriptor(4, 'plugin_id', 'pluginId', 'scalar', 'string'),
        FieldDescriptor(5, 'field_name', 'fieldName', 'scalar', 'string'),
        FieldDescriptor(6, 'local_value', 'localValue', 'scalar', 'string'),
        FieldDescriptor(7, 'remote_value', 'remoteValue', 'scalar', 'string'),
        FieldDescriptor(8, 'detected_at', 'detectedAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.api.v1.SyncWatchTogetherStateRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'room_id', 'roomId', 'scalar', 'string'),
        FieldDescriptor(3, 'playing', 'playing', 'scalar', 'bool'),
        FieldDescriptor(4, 'position_seconds', 'positionSeconds', 'scalar', 'double'),
        FieldDescriptor(5, 'playback_rate', 'playbackRate', 'scalar', 'double'),
        FieldDescriptor(6, 'expected_revision', 'expectedRevision', 'scalar', 'uint64'),
    ),
    "suyori.api.v1.SyncWatchTogetherStateResponse": (
        FieldDescriptor(1, 'room', 'room', 'message', 'suyori.api.v1.WatchTogetherRoom'),
    ),
    "suyori.api.v1.TrackerLinkSummary": (
        FieldDescriptor(1, 'plugin_id', 'pluginId', 'scalar', 'string'),
        FieldDescriptor(2, 'account_handle', 'accountHandle', 'scalar', 'string'),
        FieldDescriptor(3, 'sync_role', 'syncRole', 'enum', 'suyori.common.v1.SyncRole'),
        FieldDescriptor(4, 'domains', 'domains', 'enum', 'suyori.common.v1.MediaDomain', repeated=True),
        FieldDescriptor(5, 'declaratively_managed', 'declarativelyManaged', 'scalar', 'bool'),
        FieldDescriptor(6, 'last_synced_at', 'lastSyncedAt', 'message', 'google.protobuf.Timestamp', optional=True),
    ),
    "suyori.api.v1.TrackerProvider": (
        FieldDescriptor(1, 'plugin_id', 'pluginId', 'scalar', 'string'),
        FieldDescriptor(2, 'display_name', 'displayName', 'scalar', 'string'),
        FieldDescriptor(3, 'domains', 'domains', 'enum', 'suyori.common.v1.MediaDomain', repeated=True),
    ),
    "suyori.api.v1.TriggerLibrarySyncRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'plugin_id', 'pluginId', 'scalar', 'string', optional=True),
        FieldDescriptor(3, 'pull_remote', 'pullRemote', 'scalar', 'bool'),
        FieldDescriptor(4, 'push_local', 'pushLocal', 'scalar', 'bool'),
    ),
    "suyori.api.v1.TriggerLibrarySyncResponse": (
        FieldDescriptor(1, 'imported_entries', 'importedEntries', 'scalar', 'uint32'),
        FieldDescriptor(2, 'updated_entries', 'updatedEntries', 'scalar', 'uint32'),
        FieldDescriptor(3, 'deleted_entries', 'deletedEntries', 'scalar', 'uint32'),
        FieldDescriptor(4, 'pushed_entries', 'pushedEntries', 'scalar', 'uint32'),
        FieldDescriptor(5, 'open_conflicts', 'openConflicts', 'scalar', 'uint32'),
        FieldDescriptor(6, 'synced_at', 'syncedAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.api.v1.UnlinkProfileTrackerRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'plugin_id', 'pluginId', 'scalar', 'string'),
    ),
    "suyori.api.v1.UnlinkProfileTrackerResponse": (
    ),
    "suyori.api.v1.UpdateLibraryEntryRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'canonical_media_id', 'canonicalMediaId', 'scalar', 'string'),
        FieldDescriptor(3, 'status', 'status', 'enum', 'suyori.common.v1.WatchStatus', optional=True),
        FieldDescriptor(4, 'score_normalized', 'scoreNormalized', 'scalar', 'uint32', optional=True),
        FieldDescriptor(5, 'rewatch_count', 'rewatchCount', 'scalar', 'uint32', optional=True),
        FieldDescriptor(6, 'notes', 'notes', 'scalar', 'string', optional=True),
        FieldDescriptor(7, 'is_private', 'isPrivate', 'scalar', 'bool', optional=True),
        FieldDescriptor(8, 'custom_lists', 'customLists', 'scalar', 'string', repeated=True),
        FieldDescriptor(9, 'idempotency_key', 'idempotencyKey', 'scalar', 'string'),
        FieldDescriptor(10, 'update_mask', 'updateMask', 'message', 'google.protobuf.FieldMask'),
        FieldDescriptor(11, 'progress_count', 'progressCount', 'scalar', 'uint32', optional=True),
        FieldDescriptor(12, 'started_at', 'startedAt', 'message', 'google.protobuf.Timestamp', optional=True),
        FieldDescriptor(13, 'completed_at', 'completedAt', 'message', 'google.protobuf.Timestamp', optional=True),
    ),
    "suyori.api.v1.UpdateLibraryEntryResponse": (
        FieldDescriptor(1, 'entry', 'entry', 'message', 'suyori.api.v1.LibraryEntry'),
    ),
    "suyori.api.v1.UpdatePlaybackPreferencesRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'preferences', 'preferences', 'message', 'suyori.api.v1.PlaybackPreferences'),
    ),
    "suyori.api.v1.UpdatePlaybackPreferencesResponse": (
        FieldDescriptor(1, 'profile', 'profile', 'message', 'suyori.api.v1.Profile'),
    ),
    "suyori.api.v1.UpdateProfileRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'name', 'name', 'scalar', 'string', optional=True),
        FieldDescriptor(3, 'make_default', 'makeDefault', 'scalar', 'bool'),
        FieldDescriptor(4, 'playback_preferences', 'playbackPreferences', 'message', 'suyori.api.v1.PlaybackPreferences', optional=True),
        FieldDescriptor(5, 'default_domain', 'defaultDomain', 'enum', 'suyori.common.v1.MediaDomain', optional=True),
    ),
    "suyori.api.v1.UpdateProfileResponse": (
        FieldDescriptor(1, 'profile', 'profile', 'message', 'suyori.api.v1.Profile'),
    ),
    "suyori.api.v1.UserAccount": (
        FieldDescriptor(1, 'user_id', 'userId', 'scalar', 'string'),
        FieldDescriptor(2, 'username', 'username', 'scalar', 'string'),
        FieldDescriptor(3, 'display_name', 'displayName', 'scalar', 'string'),
        FieldDescriptor(4, 'roles', 'roles', 'scalar', 'string', repeated=True),
        FieldDescriptor(5, 'can_manage_multiple_profiles', 'canManageMultipleProfiles', 'scalar', 'bool'),
    ),
    "suyori.api.v1.WatchTogetherEnvelope": (
        FieldDescriptor(1, 'sync', 'sync', 'message', 'suyori.api.v1.SyncWatchTogetherStateRequest', oneof_group='payload'),
        FieldDescriptor(2, 'event', 'event', 'message', 'suyori.api.v1.WatchTogetherSyncEvent', oneof_group='payload'),
    ),
    "suyori.api.v1.WatchTogetherRoom": (
        FieldDescriptor(1, 'room_id', 'roomId', 'scalar', 'string'),
        FieldDescriptor(2, 'host_profile_id', 'hostProfileId', 'scalar', 'string'),
        FieldDescriptor(3, 'media', 'media', 'message', 'suyori.common.v1.CanonicalRef'),
        FieldDescriptor(4, 'episode', 'episode', 'message', 'suyori.common.v1.EpisodeRef', optional=True),
        FieldDescriptor(5, 'playing', 'playing', 'scalar', 'bool'),
        FieldDescriptor(6, 'position_seconds', 'positionSeconds', 'scalar', 'double'),
        FieldDescriptor(7, 'playback_rate', 'playbackRate', 'scalar', 'double'),
        FieldDescriptor(8, 'revision', 'revision', 'scalar', 'uint64'),
        FieldDescriptor(9, 'state_timestamp', 'stateTimestamp', 'message', 'google.protobuf.Timestamp'),
        FieldDescriptor(10, 'participant_profile_ids', 'participantProfileIds', 'scalar', 'string', repeated=True),
    ),
    "suyori.api.v1.WatchTogetherSyncEvent": (
        FieldDescriptor(1, 'kind', 'kind', 'enum', 'suyori.api.v1.WatchTogetherEventKind'),
        FieldDescriptor(2, 'room', 'room', 'message', 'suyori.api.v1.WatchTogetherRoom'),
    ),
    "suyori.common.v1.Artwork": (
        FieldDescriptor(1, 'kind', 'kind', 'scalar', 'string'),
        FieldDescriptor(2, 'url', 'url', 'scalar', 'string'),
        FieldDescriptor(3, 'width', 'width', 'scalar', 'uint32', optional=True),
        FieldDescriptor(4, 'height', 'height', 'scalar', 'uint32', optional=True),
        FieldDescriptor(5, 'language', 'language', 'scalar', 'string'),
        FieldDescriptor(6, 'source_plugin_id', 'sourcePluginId', 'scalar', 'string'),
    ),
    "suyori.common.v1.CacheProgress": (
        FieldDescriptor(1, 'state', 'state', 'enum', 'suyori.common.v1.CacheState'),
        FieldDescriptor(2, 'progress_percent', 'progressPercent', 'scalar', 'uint32', optional=True),
        FieldDescriptor(3, 'retry_after_seconds', 'retryAfterSeconds', 'scalar', 'uint32'),
    ),
    "suyori.common.v1.CanonicalRef": (
        FieldDescriptor(1, 'canonical_id', 'canonicalId', 'scalar', 'string'),
        FieldDescriptor(2, 'domain', 'domain', 'enum', 'suyori.common.v1.MediaDomain'),
        FieldDescriptor(3, 'external_ids', 'externalIds', 'message', 'suyori.common.v1.ExternalId', repeated=True),
    ),
    "suyori.common.v1.ClientCapabilities": (
        FieldDescriptor(1, 'client_id', 'clientId', 'scalar', 'string'),
        FieldDescriptor(2, 'platform', 'platform', 'scalar', 'string'),
        FieldDescriptor(3, 'player_engine', 'playerEngine', 'scalar', 'string'),
        FieldDescriptor(4, 'direct_containers', 'directContainers', 'scalar', 'string', repeated=True),
        FieldDescriptor(5, 'video_codecs', 'videoCodecs', 'scalar', 'string', repeated=True),
        FieldDescriptor(6, 'audio_codecs', 'audioCodecs', 'scalar', 'string', repeated=True),
        FieldDescriptor(7, 'subtitle_formats', 'subtitleFormats', 'scalar', 'string', repeated=True),
        FieldDescriptor(8, 'hdr_profiles', 'hdrProfiles', 'enum', 'suyori.common.v1.HdrProfile', repeated=True),
        FieldDescriptor(9, 'max_height', 'maxHeight', 'scalar', 'uint32'),
        FieldDescriptor(10, 'max_audio_channels', 'maxAudioChannels', 'scalar', 'uint32'),
        FieldDescriptor(11, 'supports_embedded_fonts', 'supportsEmbeddedFonts', 'scalar', 'bool'),
        FieldDescriptor(12, 'supports_chapters', 'supportsChapters', 'scalar', 'bool'),
        FieldDescriptor(13, 'supports_direct_redirect', 'supportsDirectRedirect', 'scalar', 'bool'),
        FieldDescriptor(14, 'supports_custom_headers', 'supportsCustomHeaders', 'scalar', 'bool'),
        FieldDescriptor(15, 'max_bit_depth', 'maxBitDepth', 'scalar', 'uint32'),
    ),
    "suyori.common.v1.EpisodeRef": (
        FieldDescriptor(1, 'canonical_episode_id', 'canonicalEpisodeId', 'scalar', 'string'),
        FieldDescriptor(2, 'canonical_media_id', 'canonicalMediaId', 'scalar', 'string'),
        FieldDescriptor(3, 'kind', 'kind', 'enum', 'suyori.common.v1.EpisodeKind'),
        FieldDescriptor(4, 'season_number', 'seasonNumber', 'scalar', 'uint32', optional=True),
        FieldDescriptor(5, 'episode_number', 'episodeNumber', 'scalar', 'uint32', optional=True),
        FieldDescriptor(6, 'absolute_number', 'absoluteNumber', 'scalar', 'uint32', optional=True),
        FieldDescriptor(7, 'external_ids', 'externalIds', 'message', 'suyori.common.v1.ExternalId', repeated=True),
    ),
    "suyori.common.v1.ExternalId": (
        FieldDescriptor(1, 'provider', 'provider', 'scalar', 'string'),
        FieldDescriptor(2, 'domain', 'domain', 'enum', 'suyori.common.v1.MediaDomain'),
        FieldDescriptor(3, 'value', 'value', 'scalar', 'string'),
        FieldDescriptor(4, 'confidence', 'confidence', 'scalar', 'float'),
        FieldDescriptor(5, 'source_plugin_id', 'sourcePluginId', 'scalar', 'string'),
    ),
    "suyori.common.v1.FallbackDecision": (
        FieldDescriptor(1, 'step', 'step', 'scalar', 'string'),
        FieldDescriptor(2, 'candidate_id', 'candidateId', 'scalar', 'string'),
        FieldDescriptor(3, 'outcome', 'outcome', 'scalar', 'string'),
        FieldDescriptor(4, 'reason', 'reason', 'scalar', 'string'),
    ),
    "suyori.common.v1.FallbackTrace": (
        FieldDescriptor(1, 'trace_id', 'traceId', 'scalar', 'string'),
        FieldDescriptor(2, 'selected_mode', 'selectedMode', 'enum', 'suyori.common.v1.DeliveryMode'),
        FieldDescriptor(3, 'selected_source_plugin_id', 'selectedSourcePluginId', 'scalar', 'string'),
        FieldDescriptor(4, 'transform_worker_plugin_id', 'transformWorkerPluginId', 'scalar', 'string'),
        FieldDescriptor(5, 'decisions', 'decisions', 'message', 'suyori.common.v1.FallbackDecision', repeated=True),
        FieldDescriptor(6, 'evaluated_at', 'evaluatedAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.common.v1.LocalizedText": (
        FieldDescriptor(1, 'language', 'language', 'scalar', 'string'),
        FieldDescriptor(2, 'value', 'value', 'scalar', 'string'),
    ),
    "suyori.common.v1.PageRequest": (
        FieldDescriptor(1, 'page_size', 'pageSize', 'scalar', 'uint32'),
        FieldDescriptor(2, 'page_token', 'pageToken', 'scalar', 'string'),
    ),
    "suyori.common.v1.PageResponse": (
        FieldDescriptor(1, 'next_page_token', 'nextPageToken', 'scalar', 'string'),
        FieldDescriptor(2, 'total_size', 'totalSize', 'scalar', 'uint64', optional=True),
    ),
    "suyori.ops.v1.GetEffectiveConfigRequest": (
    ),
    "suyori.ops.v1.GetEffectiveConfigResponse": (
        FieldDescriptor(1, 'schema_version', 'schemaVersion', 'scalar', 'string'),
        FieldDescriptor(2, 'config_sha256', 'configSha256', 'scalar', 'string'),
        FieldDescriptor(3, 'redacted_yaml', 'redactedYaml', 'scalar', 'string'),
        FieldDescriptor(4, 'loaded_at', 'loadedAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.ops.v1.GetInfrastructureStatusRequest": (
    ),
    "suyori.ops.v1.GetInfrastructureStatusResponse": (
        FieldDescriptor(1, 'backends', 'backends', 'message', 'suyori.ops.v1.InfrastructureBackendStatus', repeated=True),
    ),
    "suyori.ops.v1.GetSystemOverviewRequest": (
    ),
    "suyori.ops.v1.GetSystemOverviewResponse": (
        FieldDescriptor(1, 'server_version', 'serverVersion', 'scalar', 'string'),
        FieldDescriptor(2, 'contract_version', 'contractVersion', 'scalar', 'string'),
        FieldDescriptor(3, 'ha_mode', 'haMode', 'scalar', 'bool'),
        FieldDescriptor(4, 'overall_health', 'overallHealth', 'enum', 'suyori.common.v1.HealthState'),
        FieldDescriptor(5, 'plugins_total', 'pluginsTotal', 'scalar', 'uint32'),
        FieldDescriptor(6, 'plugins_degraded', 'pluginsDegraded', 'scalar', 'uint32'),
        FieldDescriptor(7, 'plugins_unhealthy', 'pluginsUnhealthy', 'scalar', 'uint32'),
        FieldDescriptor(8, 'open_sync_conflicts', 'openSyncConflicts', 'scalar', 'uint64'),
        FieldDescriptor(9, 'active_playback_sessions', 'activePlaybackSessions', 'scalar', 'uint64'),
        FieldDescriptor(10, 'active_watch_together_rooms', 'activeWatchTogetherRooms', 'scalar', 'uint64'),
        FieldDescriptor(11, 'started_at', 'startedAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.ops.v1.InfrastructureBackendStatus": (
        FieldDescriptor(1, 'subsystem', 'subsystem', 'scalar', 'string'),
        FieldDescriptor(2, 'implementation', 'implementation', 'scalar', 'string'),
        FieldDescriptor(3, 'supports_ha', 'supportsHa', 'scalar', 'bool'),
        FieldDescriptor(4, 'state', 'state', 'enum', 'suyori.common.v1.HealthState'),
        FieldDescriptor(5, 'detail', 'detail', 'scalar', 'string'),
    ),
    "suyori.ops.v1.ListAllSyncConflictsRequest": (
        FieldDescriptor(1, 'page', 'page', 'message', 'suyori.common.v1.PageRequest'),
    ),
    "suyori.ops.v1.ListAllSyncConflictsResponse": (
        FieldDescriptor(1, 'conflicts', 'conflicts', 'message', 'suyori.api.v1.SyncConflict', repeated=True),
        FieldDescriptor(2, 'page', 'page', 'message', 'suyori.common.v1.PageResponse'),
    ),
    "suyori.ops.v1.ListPlaybackTracesRequest": (
        FieldDescriptor(1, 'page', 'page', 'message', 'suyori.common.v1.PageRequest'),
    ),
    "suyori.ops.v1.ListPlaybackTracesResponse": (
        FieldDescriptor(1, 'traces', 'traces', 'message', 'suyori.common.v1.FallbackTrace', repeated=True),
        FieldDescriptor(2, 'page', 'page', 'message', 'suyori.common.v1.PageResponse'),
    ),
    "suyori.ops.v1.ListPluginStatusesRequest": (
    ),
    "suyori.ops.v1.ListPluginStatusesResponse": (
        FieldDescriptor(1, 'plugins', 'plugins', 'message', 'suyori.ops.v1.PluginStatusRecord', repeated=True),
    ),
    "suyori.ops.v1.ListSyncStatusesRequest": (
    ),
    "suyori.ops.v1.ListSyncStatusesResponse": (
        FieldDescriptor(1, 'trackers', 'trackers', 'message', 'suyori.ops.v1.SyncQueueSummary', repeated=True),
    ),
    "suyori.ops.v1.PluginStatusRecord": (
        FieldDescriptor(1, 'manifest', 'manifest', 'message', 'suyori.plugin.v1.PluginManifest'),
        FieldDescriptor(2, 'endpoint', 'endpoint', 'scalar', 'string'),
        FieldDescriptor(3, 'health', 'health', 'enum', 'suyori.common.v1.HealthState'),
        FieldDescriptor(4, 'circuit_breaker', 'circuitBreaker', 'enum', 'suyori.common.v1.CircuitBreakerState'),
        FieldDescriptor(5, 'rate_limits', 'rateLimits', 'message', 'suyori.plugin.v1.RateLimitBucket', repeated=True),
        FieldDescriptor(6, 'total_requests', 'totalRequests', 'scalar', 'uint64'),
        FieldDescriptor(7, 'total_errors', 'totalErrors', 'scalar', 'uint64'),
        FieldDescriptor(8, 'last_checked_at', 'lastCheckedAt', 'message', 'google.protobuf.Timestamp', optional=True),
        FieldDescriptor(9, 'last_error', 'lastError', 'scalar', 'string'),
    ),
    "suyori.ops.v1.SyncQueueSummary": (
        FieldDescriptor(1, 'plugin_id', 'pluginId', 'scalar', 'string'),
        FieldDescriptor(2, 'pending_outbox_items', 'pendingOutboxItems', 'scalar', 'uint64'),
        FieldDescriptor(3, 'failed_outbox_items', 'failedOutboxItems', 'scalar', 'uint64'),
        FieldDescriptor(4, 'open_conflicts', 'openConflicts', 'scalar', 'uint64'),
        FieldDescriptor(5, 'last_successful_sync_at', 'lastSuccessfulSyncAt', 'message', 'google.protobuf.Timestamp', optional=True),
    ),
    "suyori.plugin.v1.AnalyzeCandidatesRequest": (
        FieldDescriptor(1, 'media', 'media', 'message', 'suyori.common.v1.CanonicalRef'),
        FieldDescriptor(2, 'episode', 'episode', 'message', 'suyori.common.v1.EpisodeRef', optional=True),
        FieldDescriptor(3, 'candidates', 'candidates', 'message', 'suyori.plugin.v1.ReleaseCandidate', repeated=True),
    ),
    "suyori.plugin.v1.AnalyzeCandidatesResponse": (
        FieldDescriptor(1, 'signals', 'signals', 'message', 'suyori.plugin.v1.CandidateSignal', repeated=True),
    ),
    "suyori.plugin.v1.BatchGetMediaMetadataRequest": (
        FieldDescriptor(1, 'external_ids', 'externalIds', 'message', 'suyori.common.v1.ExternalId', repeated=True),
        FieldDescriptor(2, 'preferred_languages', 'preferredLanguages', 'scalar', 'string', repeated=True),
    ),
    "suyori.plugin.v1.BatchGetMediaMetadataResponse": (
        FieldDescriptor(1, 'items', 'items', 'message', 'suyori.plugin.v1.MediaMetadata', repeated=True),
    ),
    "suyori.plugin.v1.BatchResolveIdsRequest": (
        FieldDescriptor(1, 'sources', 'sources', 'message', 'suyori.common.v1.ExternalId', repeated=True),
        FieldDescriptor(2, 'target_providers', 'targetProviders', 'scalar', 'string', repeated=True),
    ),
    "suyori.plugin.v1.BatchResolveIdsResponse": (
        FieldDescriptor(1, 'results', 'results', 'message', 'suyori.plugin.v1.IdMappingResult', repeated=True),
    ),
    "suyori.plugin.v1.CandidateAvailability": (
        FieldDescriptor(1, 'candidate_id', 'candidateId', 'scalar', 'string'),
        FieldDescriptor(2, 'state', 'state', 'enum', 'suyori.plugin.v1.AvailabilityState'),
        FieldDescriptor(3, 'matched_file_names', 'matchedFileNames', 'scalar', 'string', repeated=True),
        FieldDescriptor(4, 'matched_file_size_bytes', 'matchedFileSizeBytes', 'scalar', 'uint64', optional=True),
        FieldDescriptor(5, 'cache_progress', 'cacheProgress', 'message', 'suyori.common.v1.CacheProgress', optional=True),
    ),
    "suyori.plugin.v1.CandidateSignal": (
        FieldDescriptor(1, 'candidate_id', 'candidateId', 'scalar', 'string'),
        FieldDescriptor(2, 'signal_key', 'signalKey', 'scalar', 'string'),
        FieldDescriptor(3, 'tier', 'tier', 'scalar', 'string'),
        FieldDescriptor(4, 'score_delta_hint', 'scoreDeltaHint', 'scalar', 'int32'),
        FieldDescriptor(5, 'badges', 'badges', 'scalar', 'string', repeated=True),
        FieldDescriptor(6, 'metadata', 'metadata', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
    ),
    "suyori.plugin.v1.CatalogDescriptor": (
        FieldDescriptor(1, 'catalog_id', 'catalogId', 'scalar', 'string'),
        FieldDescriptor(2, 'title', 'title', 'scalar', 'string'),
        FieldDescriptor(3, 'domain', 'domain', 'enum', 'suyori.common.v1.MediaDomain'),
        FieldDescriptor(4, 'filter_keys', 'filterKeys', 'scalar', 'string', repeated=True),
        FieldDescriptor(5, 'recommended_ttl_seconds', 'recommendedTtlSeconds', 'scalar', 'uint32'),
    ),
    "suyori.plugin.v1.CatalogEntry": (
        FieldDescriptor(1, 'external_id', 'externalId', 'message', 'suyori.common.v1.ExternalId'),
        FieldDescriptor(2, 'score_hint', 'scoreHint', 'scalar', 'float', optional=True),
        FieldDescriptor(3, 'reason', 'reason', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.ChapterMark": (
        FieldDescriptor(1, 'title', 'title', 'scalar', 'string'),
        FieldDescriptor(2, 'start_seconds', 'startSeconds', 'scalar', 'double'),
        FieldDescriptor(3, 'end_seconds', 'endSeconds', 'scalar', 'double'),
    ),
    "suyori.plugin.v1.CheckAvailabilityRequest": (
        FieldDescriptor(1, 'candidates', 'candidates', 'message', 'suyori.plugin.v1.ReleaseCandidate', repeated=True),
        FieldDescriptor(2, 'episode', 'episode', 'message', 'suyori.common.v1.EpisodeRef', optional=True),
    ),
    "suyori.plugin.v1.CheckAvailabilityResponse": (
        FieldDescriptor(1, 'items', 'items', 'message', 'suyori.plugin.v1.CandidateAvailability', repeated=True),
    ),
    "suyori.plugin.v1.ClearPresenceRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.ClearPresenceResponse": (
    ),
    "suyori.plugin.v1.CompleteAuthorizationRequest": (
        FieldDescriptor(1, 'code', 'code', 'scalar', 'string'),
        FieldDescriptor(2, 'redirect_uri', 'redirectUri', 'scalar', 'string'),
        FieldDescriptor(3, 'code_verifier', 'codeVerifier', 'scalar', 'string'),
        FieldDescriptor(4, 'expected_nonce', 'expectedNonce', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.CompleteAuthorizationResponse": (
        FieldDescriptor(1, 'principal', 'principal', 'message', 'suyori.plugin.v1.IdentityPrincipal'),
        FieldDescriptor(2, 'access_token', 'accessToken', 'scalar', 'string'),
        FieldDescriptor(3, 'refresh_token', 'refreshToken', 'scalar', 'string'),
        FieldDescriptor(4, 'expires_at', 'expiresAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.plugin.v1.DeleteRemoteEntriesRequest": (
        FieldDescriptor(1, 'auth', 'auth', 'message', 'suyori.plugin.v1.TrackerAuthContext'),
        FieldDescriptor(2, 'external_ids', 'externalIds', 'message', 'suyori.common.v1.ExternalId', repeated=True),
    ),
    "suyori.plugin.v1.DeleteRemoteEntriesResponse": (
        FieldDescriptor(1, 'deleted_external_ids', 'deletedExternalIds', 'scalar', 'string', repeated=True),
    ),
    "suyori.plugin.v1.EnrichmentCapabilities": (
        FieldDescriptor(1, 'supported_domains', 'supportedDomains', 'enum', 'suyori.common.v1.MediaDomain', repeated=True),
        FieldDescriptor(2, 'supported_segment_kinds', 'supportedSegmentKinds', 'enum', 'suyori.plugin.v1.MediaSegmentKind', repeated=True),
        FieldDescriptor(3, 'supports_segments', 'supportsSegments', 'scalar', 'bool'),
        FieldDescriptor(4, 'supports_chapters', 'supportsChapters', 'scalar', 'bool'),
        FieldDescriptor(5, 'supports_trickplay', 'supportsTrickplay', 'scalar', 'bool'),
    ),
    "suyori.plugin.v1.EpisodeMetadata": (
        FieldDescriptor(1, 'episode_ref', 'episodeRef', 'message', 'suyori.common.v1.EpisodeRef'),
        FieldDescriptor(2, 'titles', 'titles', 'message', 'suyori.common.v1.LocalizedText', repeated=True),
        FieldDescriptor(3, 'synopses', 'synopses', 'message', 'suyori.common.v1.LocalizedText', repeated=True),
        FieldDescriptor(4, 'aired_at', 'airedAt', 'message', 'google.protobuf.Timestamp', optional=True),
        FieldDescriptor(5, 'runtime_seconds', 'runtimeSeconds', 'scalar', 'uint32', optional=True),
        FieldDescriptor(6, 'artwork', 'artwork', 'message', 'suyori.common.v1.Artwork', repeated=True),
        FieldDescriptor(7, 'still_url', 'stillUrl', 'scalar', 'string', optional=True),
        FieldDescriptor(8, 'is_filler', 'isFiller', 'scalar', 'bool', optional=True),
        FieldDescriptor(9, 'is_recap', 'isRecap', 'scalar', 'bool', optional=True),
    ),
    "suyori.plugin.v1.EpisodeOffsetRule": (
        FieldDescriptor(1, 'target_external_id', 'targetExternalId', 'message', 'suyori.common.v1.ExternalId'),
        FieldDescriptor(2, 'target_season', 'targetSeason', 'scalar', 'uint32', optional=True),
        FieldDescriptor(3, 'source_episode_start', 'sourceEpisodeStart', 'scalar', 'uint32'),
        FieldDescriptor(4, 'source_episode_end', 'sourceEpisodeEnd', 'scalar', 'uint32', optional=True),
        FieldDescriptor(5, 'episode_offset', 'episodeOffset', 'scalar', 'int32'),
    ),
    "suyori.plugin.v1.ExchangeTrackerOAuthRequest": (
        FieldDescriptor(1, 'code', 'code', 'scalar', 'string'),
        FieldDescriptor(2, 'redirect_uri', 'redirectUri', 'scalar', 'string'),
        FieldDescriptor(3, 'flow_context', 'flowContext', 'scalar', 'bytes'),
    ),
    "suyori.plugin.v1.ExchangeTrackerOAuthResponse": (
        FieldDescriptor(1, 'auth', 'auth', 'message', 'suyori.plugin.v1.TrackerAuthContext'),
    ),
    "suyori.plugin.v1.FetchCatalogRequest": (
        FieldDescriptor(1, 'catalog_id', 'catalogId', 'scalar', 'string'),
        FieldDescriptor(2, 'filters', 'filters', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
        FieldDescriptor(3, 'page', 'page', 'message', 'suyori.common.v1.PageRequest'),
    ),
    "suyori.plugin.v1.FetchCatalogResponse": (
        FieldDescriptor(1, 'entries', 'entries', 'message', 'suyori.plugin.v1.CatalogEntry', repeated=True),
        FieldDescriptor(2, 'page', 'page', 'message', 'suyori.common.v1.PageResponse'),
    ),
    "suyori.plugin.v1.FetchReleasePayloadRequest": (
        FieldDescriptor(1, 'candidate_id', 'candidateId', 'scalar', 'string'),
        FieldDescriptor(2, 'payload_uri', 'payloadUri', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.FetchReleasePayloadResponse": (
        FieldDescriptor(1, 'content_type', 'contentType', 'scalar', 'string'),
        FieldDescriptor(2, 'payload', 'payload', 'scalar', 'bytes'),
        FieldDescriptor(3, 'filename', 'filename', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.FetchRulePackRequest": (
        FieldDescriptor(1, 'pack_id', 'packId', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.FetchRulePackResponse": (
        FieldDescriptor(1, 'descriptor', 'descriptor', 'message', 'suyori.plugin.v1.RulePackDescriptor'),
        FieldDescriptor(2, 'format', 'format', 'scalar', 'string'),
        FieldDescriptor(3, 'content', 'content', 'scalar', 'bytes'),
    ),
    "suyori.plugin.v1.FetchSubtitleRequest": (
        FieldDescriptor(1, 'track_id', 'trackId', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.FetchSubtitleResponse": (
        FieldDescriptor(1, 'format', 'format', 'scalar', 'string'),
        FieldDescriptor(2, 'content_type', 'contentType', 'scalar', 'string'),
        FieldDescriptor(3, 'payload', 'payload', 'scalar', 'bytes'),
    ),
    "suyori.plugin.v1.GenerateTrickplayRequest": (
        FieldDescriptor(1, 'source_stream', 'sourceStream', 'message', 'suyori.plugin.v1.MediaStreamDescriptor'),
        FieldDescriptor(2, 'interval_seconds', 'intervalSeconds', 'scalar', 'uint32', optional=True),
        FieldDescriptor(3, 'tile_width', 'tileWidth', 'scalar', 'uint32', optional=True),
        FieldDescriptor(4, 'tile_height', 'tileHeight', 'scalar', 'uint32', optional=True),
    ),
    "suyori.plugin.v1.GenerateTrickplayResponse": (
        FieldDescriptor(1, 'transform_session_id', 'transformSessionId', 'scalar', 'string'),
        FieldDescriptor(2, 'trickplay', 'trickplay', 'message', 'suyori.plugin.v1.TrickplaySheet'),
        FieldDescriptor(3, 'expires_at', 'expiresAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.plugin.v1.GetActivityWatermarkRequest": (
        FieldDescriptor(1, 'auth', 'auth', 'message', 'suyori.plugin.v1.TrackerAuthContext'),
        FieldDescriptor(2, 'domains', 'domains', 'enum', 'suyori.common.v1.MediaDomain', repeated=True),
    ),
    "suyori.plugin.v1.GetActivityWatermarkResponse": (
        FieldDescriptor(1, 'watermark', 'watermark', 'scalar', 'string'),
        FieldDescriptor(2, 'checked_at', 'checkedAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.plugin.v1.GetChaptersRequest": (
        FieldDescriptor(1, 'media', 'media', 'message', 'suyori.common.v1.CanonicalRef'),
        FieldDescriptor(2, 'episode', 'episode', 'message', 'suyori.common.v1.EpisodeRef', optional=True),
        FieldDescriptor(3, 'stream_url', 'streamUrl', 'scalar', 'string'),
        FieldDescriptor(4, 'required_headers', 'requiredHeaders', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
    ),
    "suyori.plugin.v1.GetChaptersResponse": (
        FieldDescriptor(1, 'chapters', 'chapters', 'message', 'suyori.plugin.v1.ChapterMark', repeated=True),
    ),
    "suyori.plugin.v1.GetDatasetRevisionRequest": (
    ),
    "suyori.plugin.v1.GetDatasetRevisionResponse": (
        FieldDescriptor(1, 'revision', 'revision', 'scalar', 'string'),
        FieldDescriptor(2, 'total_mappings', 'totalMappings', 'scalar', 'uint64'),
    ),
    "suyori.plugin.v1.GetEnrichmentCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetEnrichmentCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.EnrichmentCapabilities'),
    ),
    "suyori.plugin.v1.GetEpisodesMetadataRequest": (
        FieldDescriptor(1, 'external_id', 'externalId', 'message', 'suyori.common.v1.ExternalId'),
        FieldDescriptor(2, 'season_number', 'seasonNumber', 'scalar', 'uint32', optional=True),
        FieldDescriptor(3, 'preferred_languages', 'preferredLanguages', 'scalar', 'string', repeated=True),
    ),
    "suyori.plugin.v1.GetEpisodesMetadataResponse": (
        FieldDescriptor(1, 'episodes', 'episodes', 'message', 'suyori.plugin.v1.EpisodeMetadata', repeated=True),
    ),
    "suyori.plugin.v1.GetIdentityCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetIdentityCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.IdentityCapabilities'),
    ),
    "suyori.plugin.v1.GetImportExportCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetImportExportCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.ImportExportCapabilities'),
    ),
    "suyori.plugin.v1.GetIndexerCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetIndexerCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.IndexerCapabilities'),
    ),
    "suyori.plugin.v1.GetLibraryCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetLibraryCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.LibraryCapabilities'),
    ),
    "suyori.plugin.v1.GetManifestRequest": (
    ),
    "suyori.plugin.v1.GetManifestResponse": (
        FieldDescriptor(1, 'manifest', 'manifest', 'message', 'suyori.plugin.v1.PluginManifest'),
    ),
    "suyori.plugin.v1.GetMappingCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetMappingCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.MappingCapabilities'),
    ),
    "suyori.plugin.v1.GetMediaMetadataRequest": (
        FieldDescriptor(1, 'external_id', 'externalId', 'message', 'suyori.common.v1.ExternalId'),
        FieldDescriptor(2, 'preferred_languages', 'preferredLanguages', 'scalar', 'string', repeated=True),
    ),
    "suyori.plugin.v1.GetMediaMetadataResponse": (
        FieldDescriptor(1, 'metadata', 'metadata', 'message', 'suyori.plugin.v1.MediaMetadata'),
    ),
    "suyori.plugin.v1.GetMetadataCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetMetadataCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.MetadataCapabilities'),
    ),
    "suyori.plugin.v1.GetNotificationCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetNotificationCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.NotificationCapabilities'),
    ),
    "suyori.plugin.v1.GetPlaybackSegmentsRequest": (
        FieldDescriptor(1, 'media', 'media', 'message', 'suyori.common.v1.CanonicalRef'),
        FieldDescriptor(2, 'episode', 'episode', 'message', 'suyori.common.v1.EpisodeRef', optional=True),
        FieldDescriptor(3, 'duration_seconds', 'durationSeconds', 'scalar', 'double', optional=True),
    ),
    "suyori.plugin.v1.GetPlaybackSegmentsResponse": (
        FieldDescriptor(1, 'segments', 'segments', 'message', 'suyori.plugin.v1.MediaSegment', repeated=True),
    ),
    "suyori.plugin.v1.GetPresenceCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetPresenceCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.PresenceCapabilities'),
    ),
    "suyori.plugin.v1.GetRateLimitStatusRequest": (
    ),
    "suyori.plugin.v1.GetRateLimitStatusResponse": (
        FieldDescriptor(1, 'buckets', 'buckets', 'message', 'suyori.plugin.v1.RateLimitBucket', repeated=True),
    ),
    "suyori.plugin.v1.GetRecommendationCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetRecommendationCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.RecommendationCapabilities'),
    ),
    "suyori.plugin.v1.GetRecommendationsRequest": (
        FieldDescriptor(1, 'domain', 'domain', 'enum', 'suyori.common.v1.MediaDomain'),
        FieldDescriptor(2, 'seeds', 'seeds', 'message', 'suyori.plugin.v1.RecommendationSeed', repeated=True),
        FieldDescriptor(3, 'page', 'page', 'message', 'suyori.common.v1.PageRequest'),
    ),
    "suyori.plugin.v1.GetRecommendationsResponse": (
        FieldDescriptor(1, 'recommendations', 'recommendations', 'message', 'suyori.plugin.v1.CatalogEntry', repeated=True),
        FieldDescriptor(2, 'page', 'page', 'message', 'suyori.common.v1.PageResponse'),
    ),
    "suyori.plugin.v1.GetReleaseIntelligenceCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetReleaseIntelligenceCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.ReleaseIntelligenceCapabilities'),
    ),
    "suyori.plugin.v1.GetSourceCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetSourceCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.SourceCapabilities'),
    ),
    "suyori.plugin.v1.GetStorageCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetStorageCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.StorageCapabilities'),
    ),
    "suyori.plugin.v1.GetStorageDirectUrlRequest": (
        FieldDescriptor(1, 'item_id', 'itemId', 'scalar', 'string'),
        FieldDescriptor(2, 'ttl_seconds', 'ttlSeconds', 'scalar', 'uint32'),
    ),
    "suyori.plugin.v1.GetStorageDirectUrlResponse": (
        FieldDescriptor(1, 'url', 'url', 'scalar', 'string'),
        FieldDescriptor(2, 'headers', 'headers', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
        FieldDescriptor(3, 'expires_at', 'expiresAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.plugin.v1.GetSubtitleCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetSubtitleCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.SubtitleCapabilities'),
    ),
    "suyori.plugin.v1.GetTransformCapabilitiesRequest": (
    ),
    "suyori.plugin.v1.GetTransformCapabilitiesResponse": (
        FieldDescriptor(1, 'capabilities', 'capabilities', 'message', 'suyori.plugin.v1.TransformCapabilities'),
    ),
    "suyori.plugin.v1.GetTrickplayRequest": (
        FieldDescriptor(1, 'media', 'media', 'message', 'suyori.common.v1.CanonicalRef'),
        FieldDescriptor(2, 'episode', 'episode', 'message', 'suyori.common.v1.EpisodeRef', optional=True),
        FieldDescriptor(3, 'stream_url', 'streamUrl', 'scalar', 'string'),
        FieldDescriptor(4, 'required_headers', 'requiredHeaders', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
    ),
    "suyori.plugin.v1.GetTrickplayResponse": (
        FieldDescriptor(1, 'sheet', 'sheet', 'message', 'suyori.plugin.v1.TrickplaySheet', optional=True),
    ),
    "suyori.plugin.v1.HandleScimRequest": (
        FieldDescriptor(1, 'method', 'method', 'scalar', 'string'),
        FieldDescriptor(2, 'path', 'path', 'scalar', 'string'),
        FieldDescriptor(3, 'body', 'body', 'scalar', 'bytes'),
        FieldDescriptor(4, 'headers', 'headers', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
        FieldDescriptor(5, 'query_string', 'queryString', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.HandleScimResponse": (
        FieldDescriptor(1, 'status_code', 'statusCode', 'scalar', 'uint32'),
        FieldDescriptor(2, 'body', 'body', 'scalar', 'bytes'),
        FieldDescriptor(3, 'upserted_principals', 'upsertedPrincipals', 'message', 'suyori.plugin.v1.IdentityPrincipal', repeated=True),
        FieldDescriptor(4, 'deactivated_subjects', 'deactivatedSubjects', 'scalar', 'string', repeated=True),
        FieldDescriptor(5, 'headers', 'headers', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
    ),
    "suyori.plugin.v1.HealthCheckRequest": (
    ),
    "suyori.plugin.v1.HealthCheckResponse": (
        FieldDescriptor(1, 'state', 'state', 'enum', 'suyori.common.v1.HealthState'),
        FieldDescriptor(2, 'message', 'message', 'scalar', 'string'),
        FieldDescriptor(3, 'checked_at', 'checkedAt', 'message', 'google.protobuf.Timestamp'),
        FieldDescriptor(4, 'details', 'details', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
    ),
    "suyori.plugin.v1.IdMappingResult": (
        FieldDescriptor(1, 'source', 'source', 'message', 'suyori.common.v1.ExternalId'),
        FieldDescriptor(2, 'resolved', 'resolved', 'message', 'suyori.common.v1.ExternalId', repeated=True),
        FieldDescriptor(3, 'episode_rules', 'episodeRules', 'message', 'suyori.plugin.v1.EpisodeOffsetRule', repeated=True),
    ),
    "suyori.plugin.v1.IdentityCapabilities": (
        FieldDescriptor(1, 'supports_oidc_pkce', 'supportsOidcPkce', 'scalar', 'bool'),
        FieldDescriptor(2, 'supports_device_flow', 'supportsDeviceFlow', 'scalar', 'bool'),
        FieldDescriptor(3, 'supports_inbound_scim', 'supportsInboundScim', 'scalar', 'bool'),
        FieldDescriptor(4, 'supports_trusted_headers', 'supportsTrustedHeaders', 'scalar', 'bool'),
        FieldDescriptor(5, 'supports_personal_access_tokens', 'supportsPersonalAccessTokens', 'scalar', 'bool'),
        FieldDescriptor(6, 'supports_group_claims', 'supportsGroupClaims', 'scalar', 'bool'),
    ),
    "suyori.plugin.v1.IdentityPrincipal": (
        FieldDescriptor(1, 'external_subject', 'externalSubject', 'scalar', 'string'),
        FieldDescriptor(2, 'username', 'username', 'scalar', 'string'),
        FieldDescriptor(3, 'display_name', 'displayName', 'scalar', 'string'),
        FieldDescriptor(4, 'email', 'email', 'scalar', 'string'),
        FieldDescriptor(5, 'active', 'active', 'scalar', 'bool'),
        FieldDescriptor(6, 'groups', 'groups', 'scalar', 'string', repeated=True),
        FieldDescriptor(7, 'claims', 'claims', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
    ),
    "suyori.plugin.v1.ImportExportCapabilities": (
        FieldDescriptor(1, 'import_formats', 'importFormats', 'scalar', 'string', repeated=True),
        FieldDescriptor(2, 'export_formats', 'exportFormats', 'scalar', 'string', repeated=True),
    ),
    "suyori.plugin.v1.IndexerCapabilities": (
        FieldDescriptor(1, 'supported_domains', 'supportedDomains', 'enum', 'suyori.common.v1.MediaDomain', repeated=True),
        FieldDescriptor(2, 'supported_protocols', 'supportedProtocols', 'enum', 'suyori.plugin.v1.ReleaseProtocol', repeated=True),
        FieldDescriptor(3, 'supported_id_providers', 'supportedIdProviders', 'scalar', 'string', repeated=True),
        FieldDescriptor(4, 'supports_episode_filter', 'supportsEpisodeFilter', 'scalar', 'bool'),
        FieldDescriptor(5, 'supports_season_packs', 'supportsSeasonPacks', 'scalar', 'bool'),
    ),
    "suyori.plugin.v1.LibraryCapabilities": (
        FieldDescriptor(1, 'supported_domains', 'supportedDomains', 'enum', 'suyori.common.v1.MediaDomain', repeated=True),
        FieldDescriptor(2, 'supported_statuses', 'supportedStatuses', 'enum', 'suyori.common.v1.WatchStatus', repeated=True),
        FieldDescriptor(3, 'supports_pull', 'supportsPull', 'scalar', 'bool'),
        FieldDescriptor(4, 'supports_push', 'supportsPush', 'scalar', 'bool'),
        FieldDescriptor(5, 'supports_delete', 'supportsDelete', 'scalar', 'bool'),
        FieldDescriptor(6, 'supports_delta_cursor', 'supportsDeltaCursor', 'scalar', 'bool'),
        FieldDescriptor(7, 'supports_activity_watermark', 'supportsActivityWatermark', 'scalar', 'bool'),
        FieldDescriptor(8, 'supports_episode_granularity', 'supportsEpisodeGranularity', 'scalar', 'bool'),
        FieldDescriptor(9, 'supports_rewatch_count', 'supportsRewatchCount', 'scalar', 'bool'),
        FieldDescriptor(10, 'supports_notes', 'supportsNotes', 'scalar', 'bool'),
        FieldDescriptor(11, 'supports_custom_lists', 'supportsCustomLists', 'scalar', 'bool'),
        FieldDescriptor(12, 'supports_private_flag', 'supportsPrivateFlag', 'scalar', 'bool'),
        FieldDescriptor(13, 'supports_oauth_linking', 'supportsOauthLinking', 'scalar', 'bool'),
        FieldDescriptor(14, 'score_max', 'scoreMax', 'scalar', 'uint32'),
        FieldDescriptor(15, 'score_step', 'scoreStep', 'scalar', 'float'),
    ),
    "suyori.plugin.v1.ListCatalogDefinitionsRequest": (
    ),
    "suyori.plugin.v1.ListCatalogDefinitionsResponse": (
        FieldDescriptor(1, 'catalogs', 'catalogs', 'message', 'suyori.plugin.v1.CatalogDescriptor', repeated=True),
    ),
    "suyori.plugin.v1.ListRemoteDeltaRequest": (
        FieldDescriptor(1, 'auth', 'auth', 'message', 'suyori.plugin.v1.TrackerAuthContext'),
        FieldDescriptor(2, 'domain', 'domain', 'enum', 'suyori.common.v1.MediaDomain'),
        FieldDescriptor(3, 'since_cursor', 'sinceCursor', 'scalar', 'string'),
        FieldDescriptor(4, 'page_token', 'pageToken', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.ListRemoteDeltaResponse": (
        FieldDescriptor(1, 'upserted', 'upserted', 'message', 'suyori.plugin.v1.RemoteLibraryEntry', repeated=True),
        FieldDescriptor(2, 'deleted', 'deleted', 'message', 'suyori.common.v1.ExternalId', repeated=True),
        FieldDescriptor(3, 'next_cursor', 'nextCursor', 'scalar', 'string'),
        FieldDescriptor(4, 'is_full_snapshot', 'isFullSnapshot', 'scalar', 'bool'),
        FieldDescriptor(5, 'next_page_token', 'nextPageToken', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.ListRemoteEntriesRequest": (
        FieldDescriptor(1, 'auth', 'auth', 'message', 'suyori.plugin.v1.TrackerAuthContext'),
        FieldDescriptor(2, 'domain', 'domain', 'enum', 'suyori.common.v1.MediaDomain'),
        FieldDescriptor(3, 'page', 'page', 'message', 'suyori.common.v1.PageRequest'),
    ),
    "suyori.plugin.v1.ListRemoteEntriesResponse": (
        FieldDescriptor(1, 'entries', 'entries', 'message', 'suyori.plugin.v1.RemoteLibraryEntry', repeated=True),
        FieldDescriptor(2, 'page', 'page', 'message', 'suyori.common.v1.PageResponse'),
        FieldDescriptor(3, 'watermark', 'watermark', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.ListRulePacksRequest": (
    ),
    "suyori.plugin.v1.ListRulePacksResponse": (
        FieldDescriptor(1, 'packs', 'packs', 'message', 'suyori.plugin.v1.RulePackDescriptor', repeated=True),
    ),
    "suyori.plugin.v1.ListStorageItemsRequest": (
        FieldDescriptor(1, 'prefix', 'prefix', 'scalar', 'string'),
        FieldDescriptor(2, 'page', 'page', 'message', 'suyori.common.v1.PageRequest'),
    ),
    "suyori.plugin.v1.ListStorageItemsResponse": (
        FieldDescriptor(1, 'items', 'items', 'message', 'suyori.plugin.v1.StorageItem', repeated=True),
        FieldDescriptor(2, 'page', 'page', 'message', 'suyori.common.v1.PageResponse'),
    ),
    "suyori.plugin.v1.MappingCapabilities": (
        FieldDescriptor(1, 'supported_domains', 'supportedDomains', 'enum', 'suyori.common.v1.MediaDomain', repeated=True),
        FieldDescriptor(2, 'providers', 'providers', 'scalar', 'string', repeated=True),
        FieldDescriptor(3, 'supports_episode_offsets', 'supportsEpisodeOffsets', 'scalar', 'bool'),
        FieldDescriptor(4, 'max_batch_size', 'maxBatchSize', 'scalar', 'uint32'),
    ),
    "suyori.plugin.v1.MediaMetadata": (
        FieldDescriptor(1, 'domain', 'domain', 'enum', 'suyori.common.v1.MediaDomain'),
        FieldDescriptor(2, 'external_ids', 'externalIds', 'message', 'suyori.common.v1.ExternalId', repeated=True),
        FieldDescriptor(3, 'anime_format', 'animeFormat', 'enum', 'suyori.common.v1.AnimeFormat'),
        FieldDescriptor(4, 'release_status', 'releaseStatus', 'enum', 'suyori.common.v1.ReleaseStatus'),
        FieldDescriptor(5, 'titles', 'titles', 'message', 'suyori.common.v1.LocalizedText', repeated=True),
        FieldDescriptor(6, 'synopses', 'synopses', 'message', 'suyori.common.v1.LocalizedText', repeated=True),
        FieldDescriptor(7, 'release_year', 'releaseYear', 'scalar', 'uint32', optional=True),
        FieldDescriptor(8, 'started_at', 'startedAt', 'message', 'google.protobuf.Timestamp', optional=True),
        FieldDescriptor(9, 'ended_at', 'endedAt', 'message', 'google.protobuf.Timestamp', optional=True),
        FieldDescriptor(10, 'total_episodes', 'totalEpisodes', 'scalar', 'uint32', optional=True),
        FieldDescriptor(11, 'runtime_seconds', 'runtimeSeconds', 'scalar', 'uint32', optional=True),
        FieldDescriptor(12, 'genres', 'genres', 'scalar', 'string', repeated=True),
        FieldDescriptor(13, 'tags', 'tags', 'scalar', 'string', repeated=True),
        FieldDescriptor(14, 'studios', 'studios', 'scalar', 'string', repeated=True),
        FieldDescriptor(15, 'community_score', 'communityScore', 'scalar', 'float', optional=True),
        FieldDescriptor(16, 'artwork', 'artwork', 'message', 'suyori.common.v1.Artwork', repeated=True),
        FieldDescriptor(17, 'relations', 'relations', 'message', 'suyori.plugin.v1.MediaRelation', repeated=True),
        FieldDescriptor(18, 'is_adult', 'isAdult', 'scalar', 'bool'),
        FieldDescriptor(19, 'backdrop_url', 'backdropUrl', 'scalar', 'string', optional=True),
        FieldDescriptor(20, 'next_airing_episode', 'nextAiringEpisode', 'scalar', 'uint32', optional=True),
        FieldDescriptor(21, 'next_airing_at', 'nextAiringAt', 'message', 'google.protobuf.Timestamp', optional=True),
    ),
    "suyori.plugin.v1.MediaRelation": (
        FieldDescriptor(1, 'relation_type', 'relationType', 'enum', 'suyori.common.v1.RelationType'),
        FieldDescriptor(2, 'target_external_id', 'targetExternalId', 'message', 'suyori.common.v1.ExternalId'),
    ),
    "suyori.plugin.v1.MediaSegment": (
        FieldDescriptor(1, 'kind', 'kind', 'enum', 'suyori.plugin.v1.MediaSegmentKind'),
        FieldDescriptor(2, 'start_seconds', 'startSeconds', 'scalar', 'double'),
        FieldDescriptor(3, 'end_seconds', 'endSeconds', 'scalar', 'double'),
        FieldDescriptor(4, 'source_plugin_id', 'sourcePluginId', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.MediaStreamDescriptor": (
        FieldDescriptor(1, 'session_id', 'sessionId', 'scalar', 'string'),
        FieldDescriptor(2, 'delivery_mode', 'deliveryMode', 'enum', 'suyori.common.v1.DeliveryMode'),
        FieldDescriptor(3, 'stream_url', 'streamUrl', 'scalar', 'string'),
        FieldDescriptor(4, 'required_headers', 'requiredHeaders', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
        FieldDescriptor(5, 'container', 'container', 'scalar', 'string'),
        FieldDescriptor(6, 'video_codec', 'videoCodec', 'scalar', 'string'),
        FieldDescriptor(7, 'audio_codec', 'audioCodec', 'scalar', 'string'),
        FieldDescriptor(8, 'hdr_profile', 'hdrProfile', 'enum', 'suyori.common.v1.HdrProfile'),
        FieldDescriptor(9, 'width', 'width', 'scalar', 'uint32'),
        FieldDescriptor(10, 'height', 'height', 'scalar', 'uint32'),
        FieldDescriptor(11, 'size_bytes', 'sizeBytes', 'scalar', 'uint64'),
        FieldDescriptor(12, 'supports_byte_range', 'supportsByteRange', 'scalar', 'bool'),
        FieldDescriptor(13, 'expires_at', 'expiresAt', 'message', 'google.protobuf.Timestamp', optional=True),
    ),
    "suyori.plugin.v1.MetadataCapabilities": (
        FieldDescriptor(1, 'supported_domains', 'supportedDomains', 'enum', 'suyori.common.v1.MediaDomain', repeated=True),
        FieldDescriptor(2, 'supported_id_providers', 'supportedIdProviders', 'scalar', 'string', repeated=True),
        FieldDescriptor(3, 'supports_episodes', 'supportsEpisodes', 'scalar', 'bool'),
        FieldDescriptor(4, 'supports_relations', 'supportsRelations', 'scalar', 'bool'),
        FieldDescriptor(5, 'supports_artwork', 'supportsArtwork', 'scalar', 'bool'),
        FieldDescriptor(6, 'supports_search', 'supportsSearch', 'scalar', 'bool'),
        FieldDescriptor(7, 'max_batch_size', 'maxBatchSize', 'scalar', 'uint32'),
    ),
    "suyori.plugin.v1.NotificationCapabilities": (
        FieldDescriptor(1, 'supported_event_types', 'supportedEventTypes', 'scalar', 'string', repeated=True),
        FieldDescriptor(2, 'supports_markdown', 'supportsMarkdown', 'scalar', 'bool'),
        FieldDescriptor(3, 'supports_images', 'supportsImages', 'scalar', 'bool'),
    ),
    "suyori.plugin.v1.ParseImportPayloadRequest": (
        FieldDescriptor(1, 'format', 'format', 'scalar', 'string'),
        FieldDescriptor(2, 'payload', 'payload', 'scalar', 'bytes'),
    ),
    "suyori.plugin.v1.ParseImportPayloadResponse": (
        FieldDescriptor(1, 'canonical_ndjson', 'canonicalNdjson', 'scalar', 'bytes'),
        FieldDescriptor(2, 'warnings', 'warnings', 'scalar', 'string', repeated=True),
    ),
    "suyori.plugin.v1.PlanTransformRequest": (
        FieldDescriptor(1, 'source_stream', 'sourceStream', 'message', 'suyori.plugin.v1.MediaStreamDescriptor'),
        FieldDescriptor(2, 'client', 'client', 'message', 'suyori.common.v1.ClientCapabilities'),
        FieldDescriptor(3, 'limits', 'limits', 'message', 'suyori.plugin.v1.TransformPolicyLimits'),
    ),
    "suyori.plugin.v1.PlanTransformResponse": (
        FieldDescriptor(1, 'feasible', 'feasible', 'scalar', 'bool'),
        FieldDescriptor(2, 'planned_mode', 'plannedMode', 'enum', 'suyori.common.v1.DeliveryMode'),
        FieldDescriptor(3, 'planned_hw_accel', 'plannedHwAccel', 'enum', 'suyori.common.v1.HardwareAccelKind'),
        FieldDescriptor(4, 'reason', 'reason', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.PluginManifest": (
        FieldDescriptor(1, 'id', 'id', 'scalar', 'string'),
        FieldDescriptor(2, 'name', 'name', 'scalar', 'string'),
        FieldDescriptor(3, 'version', 'version', 'scalar', 'string'),
        FieldDescriptor(4, 'contract_version', 'contractVersion', 'scalar', 'string'),
        FieldDescriptor(5, 'license_spdx', 'licenseSpdx', 'scalar', 'string'),
        FieldDescriptor(6, 'categories', 'categories', 'enum', 'suyori.plugin.v1.PluginCategory', repeated=True),
        FieldDescriptor(7, 'supported_domains', 'supportedDomains', 'enum', 'suyori.common.v1.MediaDomain', repeated=True),
        FieldDescriptor(8, 'egress_hosts_hint', 'egressHostsHint', 'scalar', 'string', repeated=True),
        FieldDescriptor(9, 'supports_batching', 'supportsBatching', 'scalar', 'bool'),
    ),
    "suyori.plugin.v1.PollDeviceFlowRequest": (
        FieldDescriptor(1, 'device_code', 'deviceCode', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.PollDeviceFlowResponse": (
        FieldDescriptor(1, 'authorized', 'authorized', 'scalar', 'bool'),
        FieldDescriptor(2, 'pending', 'pending', 'scalar', 'bool'),
        FieldDescriptor(3, 'principal', 'principal', 'message', 'suyori.plugin.v1.IdentityPrincipal'),
        FieldDescriptor(4, 'access_token', 'accessToken', 'scalar', 'string'),
        FieldDescriptor(5, 'refresh_token', 'refreshToken', 'scalar', 'string'),
        FieldDescriptor(6, 'expires_at', 'expiresAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.plugin.v1.PresenceCapabilities": (
        FieldDescriptor(1, 'supports_playback_progress', 'supportsPlaybackProgress', 'scalar', 'bool'),
        FieldDescriptor(2, 'supports_party_state', 'supportsPartyState', 'scalar', 'bool'),
        FieldDescriptor(3, 'bound_profile_id', 'boundProfileId', 'scalar', 'string', optional=True),
    ),
    "suyori.plugin.v1.PrewarmCandidateRequest": (
        FieldDescriptor(1, 'candidate', 'candidate', 'message', 'suyori.plugin.v1.ReleaseCandidate'),
        FieldDescriptor(2, 'episode', 'episode', 'message', 'suyori.common.v1.EpisodeRef', optional=True),
        FieldDescriptor(3, 'allow_uncached', 'allowUncached', 'scalar', 'bool'),
        FieldDescriptor(4, 'raw_payload', 'rawPayload', 'scalar', 'bytes'),
    ),
    "suyori.plugin.v1.PrewarmCandidateResponse": (
        FieldDescriptor(1, 'accepted', 'accepted', 'scalar', 'bool'),
        FieldDescriptor(2, 'session_id', 'sessionId', 'scalar', 'string', optional=True),
        FieldDescriptor(3, 'expires_at', 'expiresAt', 'message', 'google.protobuf.Timestamp', optional=True),
    ),
    "suyori.plugin.v1.ProbeMediaRequest": (
        FieldDescriptor(1, 'source_stream', 'sourceStream', 'message', 'suyori.plugin.v1.MediaStreamDescriptor'),
    ),
    "suyori.plugin.v1.ProbeMediaResponse": (
        FieldDescriptor(1, 'container', 'container', 'scalar', 'string'),
        FieldDescriptor(2, 'duration_seconds', 'durationSeconds', 'scalar', 'double', optional=True),
        FieldDescriptor(3, 'video_codec', 'videoCodec', 'scalar', 'string', optional=True),
        FieldDescriptor(4, 'width', 'width', 'scalar', 'uint32', optional=True),
        FieldDescriptor(5, 'height', 'height', 'scalar', 'uint32', optional=True),
        FieldDescriptor(6, 'bit_depth', 'bitDepth', 'scalar', 'uint32', optional=True),
        FieldDescriptor(7, 'hdr_profile', 'hdrProfile', 'enum', 'suyori.common.v1.HdrProfile', optional=True),
        FieldDescriptor(8, 'dolby_vision_profile', 'dolbyVisionProfile', 'enum', 'suyori.common.v1.DolbyVisionProfile', optional=True),
        FieldDescriptor(9, 'audio_tracks', 'audioTracks', 'message', 'suyori.plugin.v1.ProbedAudioTrack', repeated=True),
        FieldDescriptor(10, 'subtitle_tracks', 'subtitleTracks', 'message', 'suyori.plugin.v1.ProbedSubtitleTrack', repeated=True),
        FieldDescriptor(11, 'attachment_count', 'attachmentCount', 'scalar', 'uint32'),
        FieldDescriptor(12, 'embedded_font_count', 'embeddedFontCount', 'scalar', 'uint32'),
    ),
    "suyori.plugin.v1.ProbedAudioTrack": (
        FieldDescriptor(1, 'stream_index', 'streamIndex', 'scalar', 'uint32'),
        FieldDescriptor(2, 'codec', 'codec', 'scalar', 'string'),
        FieldDescriptor(3, 'channels', 'channels', 'scalar', 'uint32', optional=True),
        FieldDescriptor(4, 'language', 'language', 'scalar', 'string', optional=True),
        FieldDescriptor(5, 'title', 'title', 'scalar', 'string', optional=True),
        FieldDescriptor(6, 'is_default', 'isDefault', 'scalar', 'bool'),
    ),
    "suyori.plugin.v1.ProbedSubtitleTrack": (
        FieldDescriptor(1, 'stream_index', 'streamIndex', 'scalar', 'uint32'),
        FieldDescriptor(2, 'codec', 'codec', 'scalar', 'string'),
        FieldDescriptor(3, 'language', 'language', 'scalar', 'string', optional=True),
        FieldDescriptor(4, 'title', 'title', 'scalar', 'string', optional=True),
        FieldDescriptor(5, 'forced', 'forced', 'scalar', 'bool'),
        FieldDescriptor(6, 'is_default', 'isDefault', 'scalar', 'bool'),
        FieldDescriptor(7, 'hearing_impaired', 'hearingImpaired', 'scalar', 'bool'),
    ),
    "suyori.plugin.v1.RateLimitBucket": (
        FieldDescriptor(1, 'bucket_name', 'bucketName', 'scalar', 'string'),
        FieldDescriptor(2, 'limit', 'limit', 'scalar', 'uint32'),
        FieldDescriptor(3, 'remaining', 'remaining', 'scalar', 'uint32'),
        FieldDescriptor(4, 'reset_at', 'resetAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.plugin.v1.RecommendationCapabilities": (
        FieldDescriptor(1, 'supported_domains', 'supportedDomains', 'enum', 'suyori.common.v1.MediaDomain', repeated=True),
        FieldDescriptor(2, 'supports_seed_media', 'supportsSeedMedia', 'scalar', 'bool'),
        FieldDescriptor(3, 'supports_profile_history', 'supportsProfileHistory', 'scalar', 'bool'),
    ),
    "suyori.plugin.v1.RecommendationSeed": (
        FieldDescriptor(1, 'external_id', 'externalId', 'message', 'suyori.common.v1.ExternalId'),
        FieldDescriptor(2, 'score_normalized', 'scoreNormalized', 'scalar', 'uint32', optional=True),
        FieldDescriptor(3, 'status', 'status', 'enum', 'suyori.common.v1.WatchStatus'),
    ),
    "suyori.plugin.v1.RefreshTokenRequest": (
        FieldDescriptor(1, 'refresh_token', 'refreshToken', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.RefreshTokenResponse": (
        FieldDescriptor(1, 'principal', 'principal', 'message', 'suyori.plugin.v1.IdentityPrincipal'),
        FieldDescriptor(2, 'access_token', 'accessToken', 'scalar', 'string'),
        FieldDescriptor(3, 'refresh_token', 'refreshToken', 'scalar', 'string'),
        FieldDescriptor(4, 'expires_at', 'expiresAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.plugin.v1.RefreshTrackerOAuthRequest": (
        FieldDescriptor(1, 'refresh_token', 'refreshToken', 'scalar', 'string'),
        FieldDescriptor(2, 'redirect_uri', 'redirectUri', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.RefreshTrackerOAuthResponse": (
        FieldDescriptor(1, 'auth', 'auth', 'message', 'suyori.plugin.v1.TrackerAuthContext'),
    ),
    "suyori.plugin.v1.ReleaseCandidate": (
        FieldDescriptor(1, 'candidate_id', 'candidateId', 'scalar', 'string'),
        FieldDescriptor(2, 'title', 'title', 'scalar', 'string'),
        FieldDescriptor(3, 'protocol', 'protocol', 'enum', 'suyori.plugin.v1.ReleaseProtocol'),
        FieldDescriptor(4, 'indexer_name', 'indexerName', 'scalar', 'string'),
        FieldDescriptor(5, 'size_bytes', 'sizeBytes', 'scalar', 'uint64'),
        FieldDescriptor(6, 'published_at', 'publishedAt', 'message', 'google.protobuf.Timestamp', optional=True),
        FieldDescriptor(7, 'info_hash', 'infoHash', 'scalar', 'string'),
        FieldDescriptor(8, 'payload_uri', 'payloadUri', 'scalar', 'string'),
        FieldDescriptor(9, 'seeders', 'seeders', 'scalar', 'uint32', optional=True),
        FieldDescriptor(10, 'leechers', 'leechers', 'scalar', 'uint32', optional=True),
        FieldDescriptor(11, 'grabs', 'grabs', 'scalar', 'uint32', optional=True),
        FieldDescriptor(12, 'languages', 'languages', 'scalar', 'string', repeated=True),
        FieldDescriptor(13, 'attributes', 'attributes', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
        FieldDescriptor(14, 'audio_languages', 'audioLanguages', 'scalar', 'string', repeated=True),
        FieldDescriptor(15, 'subtitle_languages', 'subtitleLanguages', 'scalar', 'string', repeated=True),
        FieldDescriptor(16, 'release_group', 'releaseGroup', 'scalar', 'string', optional=True),
        FieldDescriptor(17, 'revision_tag', 'revisionTag', 'scalar', 'string', optional=True),
        FieldDescriptor(18, 'dolby_vision_profile', 'dolbyVisionProfile', 'enum', 'suyori.common.v1.DolbyVisionProfile', optional=True),
        FieldDescriptor(19, 'per_episode_size_bytes', 'perEpisodeSizeBytes', 'scalar', 'uint64', optional=True),
        FieldDescriptor(20, 'is_season_pack', 'isSeasonPack', 'scalar', 'bool', optional=True),
        FieldDescriptor(21, 'merged_indexer_ids', 'mergedIndexerIds', 'scalar', 'string', repeated=True),
        FieldDescriptor(22, 'content_identity', 'contentIdentity', 'scalar', 'string', optional=True),
        FieldDescriptor(23, 'bit_depth', 'bitDepth', 'scalar', 'uint32', optional=True),
        FieldDescriptor(24, 'source_tier', 'sourceTier', 'scalar', 'string', optional=True),
        FieldDescriptor(25, 'bitrate_kbps', 'bitrateKbps', 'scalar', 'uint32', optional=True),
        FieldDescriptor(26, 'tags', 'tags', 'scalar', 'string', repeated=True),
        FieldDescriptor(27, 'hdr_profile', 'hdrProfile', 'enum', 'suyori.common.v1.HdrProfile', optional=True),
    ),
    "suyori.plugin.v1.ReleaseIntelligenceCapabilities": (
        FieldDescriptor(1, 'supported_domains', 'supportedDomains', 'enum', 'suyori.common.v1.MediaDomain', repeated=True),
        FieldDescriptor(2, 'supports_candidate_annotations', 'supportsCandidateAnnotations', 'scalar', 'bool'),
        FieldDescriptor(3, 'supports_rule_packs', 'supportsRulePacks', 'scalar', 'bool'),
        FieldDescriptor(4, 'supports_file_hash_verification', 'supportsFileHashVerification', 'scalar', 'bool'),
    ),
    "suyori.plugin.v1.ReleaseSourceSessionRequest": (
        FieldDescriptor(1, 'session_id', 'sessionId', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.ReleaseSourceSessionResponse": (
    ),
    "suyori.plugin.v1.RemoteLibraryEntry": (
        FieldDescriptor(1, 'external_id', 'externalId', 'message', 'suyori.common.v1.ExternalId'),
        FieldDescriptor(2, 'status', 'status', 'enum', 'suyori.common.v1.WatchStatus'),
        FieldDescriptor(3, 'progress_count', 'progressCount', 'scalar', 'uint32'),
        FieldDescriptor(4, 'watched_episodes', 'watchedEpisodes', 'message', 'suyori.common.v1.EpisodeRef', repeated=True),
        FieldDescriptor(5, 'rewatch_count', 'rewatchCount', 'scalar', 'uint32'),
        FieldDescriptor(6, 'score_normalized', 'scoreNormalized', 'scalar', 'uint32', optional=True),
        FieldDescriptor(7, 'started_at', 'startedAt', 'message', 'google.protobuf.Timestamp', optional=True),
        FieldDescriptor(8, 'completed_at', 'completedAt', 'message', 'google.protobuf.Timestamp', optional=True),
        FieldDescriptor(9, 'updated_at', 'updatedAt', 'message', 'google.protobuf.Timestamp', optional=True),
        FieldDescriptor(10, 'notes', 'notes', 'scalar', 'string'),
        FieldDescriptor(11, 'is_private', 'isPrivate', 'scalar', 'bool'),
        FieldDescriptor(12, 'custom_lists', 'customLists', 'scalar', 'string', repeated=True),
        FieldDescriptor(13, 'remote_entry_id', 'remoteEntryId', 'scalar', 'string'),
        FieldDescriptor(14, 'clear_score', 'clearScore', 'scalar', 'bool'),
        FieldDescriptor(15, 'clear_notes', 'clearNotes', 'scalar', 'bool'),
        FieldDescriptor(16, 'clear_custom_lists', 'clearCustomLists', 'scalar', 'bool'),
        FieldDescriptor(17, 'clear_started_at', 'clearStartedAt', 'scalar', 'bool'),
        FieldDescriptor(18, 'clear_completed_at', 'clearCompletedAt', 'scalar', 'bool'),
    ),
    "suyori.plugin.v1.RenderExportPayloadRequest": (
        FieldDescriptor(1, 'format', 'format', 'scalar', 'string'),
        FieldDescriptor(2, 'canonical_ndjson', 'canonicalNdjson', 'scalar', 'bytes'),
    ),
    "suyori.plugin.v1.RenderExportPayloadResponse": (
        FieldDescriptor(1, 'content_type', 'contentType', 'scalar', 'string'),
        FieldDescriptor(2, 'suggested_filename', 'suggestedFilename', 'scalar', 'string'),
        FieldDescriptor(3, 'payload', 'payload', 'scalar', 'bytes'),
    ),
    "suyori.plugin.v1.ResolveIdsRequest": (
        FieldDescriptor(1, 'source', 'source', 'message', 'suyori.common.v1.ExternalId'),
        FieldDescriptor(2, 'target_providers', 'targetProviders', 'scalar', 'string', repeated=True),
    ),
    "suyori.plugin.v1.ResolveIdsResponse": (
        FieldDescriptor(1, 'result', 'result', 'message', 'suyori.plugin.v1.IdMappingResult'),
    ),
    "suyori.plugin.v1.ResolveStreamRequest": (
        FieldDescriptor(1, 'candidate', 'candidate', 'message', 'suyori.plugin.v1.ReleaseCandidate'),
        FieldDescriptor(2, 'episode', 'episode', 'message', 'suyori.common.v1.EpisodeRef', optional=True),
        FieldDescriptor(3, 'allow_uncached', 'allowUncached', 'scalar', 'bool'),
        FieldDescriptor(4, 'prefer_direct_redirect', 'preferDirectRedirect', 'scalar', 'bool'),
        FieldDescriptor(5, 'raw_payload', 'rawPayload', 'scalar', 'bytes'),
        FieldDescriptor(6, 'acquisition_key', 'acquisitionKey', 'scalar', 'string', optional=True),
        FieldDescriptor(7, 'acquisition_session_id', 'acquisitionSessionId', 'scalar', 'string', optional=True),
    ),
    "suyori.plugin.v1.ResolveStreamResponse": (
        FieldDescriptor(1, 'stream', 'stream', 'message', 'suyori.plugin.v1.MediaStreamDescriptor'),
        FieldDescriptor(2, 'cache_progress', 'cacheProgress', 'message', 'suyori.common.v1.CacheProgress', optional=True),
        FieldDescriptor(3, 'acquisition_session_id', 'acquisitionSessionId', 'scalar', 'string', optional=True),
        FieldDescriptor(4, 'acquisition_expires_at', 'acquisitionExpiresAt', 'message', 'google.protobuf.Timestamp', optional=True),
    ),
    "suyori.plugin.v1.RulePackDescriptor": (
        FieldDescriptor(1, 'pack_id', 'packId', 'scalar', 'string'),
        FieldDescriptor(2, 'name', 'name', 'scalar', 'string'),
        FieldDescriptor(3, 'revision', 'revision', 'scalar', 'string'),
        FieldDescriptor(4, 'domain', 'domain', 'enum', 'suyori.common.v1.MediaDomain'),
    ),
    "suyori.plugin.v1.SearchByIdsRequest": (
        FieldDescriptor(1, 'media', 'media', 'message', 'suyori.common.v1.CanonicalRef'),
        FieldDescriptor(2, 'episode', 'episode', 'message', 'suyori.common.v1.EpisodeRef', optional=True),
        FieldDescriptor(3, 'include_season_packs', 'includeSeasonPacks', 'scalar', 'bool'),
        FieldDescriptor(4, 'max_results', 'maxResults', 'scalar', 'uint32'),
        FieldDescriptor(5, 'search_title', 'searchTitle', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.SearchByIdsResponse": (
        FieldDescriptor(1, 'candidates', 'candidates', 'message', 'suyori.plugin.v1.ReleaseCandidate', repeated=True),
    ),
    "suyori.plugin.v1.SearchMediaMetadataRequest": (
        FieldDescriptor(1, 'domain', 'domain', 'enum', 'suyori.common.v1.MediaDomain'),
        FieldDescriptor(2, 'query', 'query', 'scalar', 'string'),
        FieldDescriptor(3, 'release_year', 'releaseYear', 'scalar', 'uint32', optional=True),
        FieldDescriptor(4, 'page', 'page', 'message', 'suyori.common.v1.PageRequest'),
    ),
    "suyori.plugin.v1.SearchMediaMetadataResponse": (
        FieldDescriptor(1, 'items', 'items', 'message', 'suyori.plugin.v1.MediaMetadata', repeated=True),
        FieldDescriptor(2, 'page', 'page', 'message', 'suyori.common.v1.PageResponse'),
    ),
    "suyori.plugin.v1.SearchSubtitlesRequest": (
        FieldDescriptor(1, 'media', 'media', 'message', 'suyori.common.v1.CanonicalRef'),
        FieldDescriptor(2, 'episode', 'episode', 'message', 'suyori.common.v1.EpisodeRef', optional=True),
        FieldDescriptor(3, 'languages', 'languages', 'scalar', 'string', repeated=True),
        FieldDescriptor(4, 'file_hash', 'fileHash', 'scalar', 'string'),
        FieldDescriptor(5, 'release_title', 'releaseTitle', 'scalar', 'string'),
        FieldDescriptor(6, 'file_name', 'fileName', 'scalar', 'string', optional=True),
    ),
    "suyori.plugin.v1.SearchSubtitlesResponse": (
        FieldDescriptor(1, 'tracks', 'tracks', 'message', 'suyori.plugin.v1.SubtitleTrack', repeated=True),
    ),
    "suyori.plugin.v1.SendNotificationRequest": (
        FieldDescriptor(1, 'event_id', 'eventId', 'scalar', 'string'),
        FieldDescriptor(2, 'event_type', 'eventType', 'scalar', 'string'),
        FieldDescriptor(3, 'title', 'title', 'scalar', 'string'),
        FieldDescriptor(4, 'body', 'body', 'scalar', 'string'),
        FieldDescriptor(5, 'image_url', 'imageUrl', 'scalar', 'string'),
        FieldDescriptor(6, 'target_channel', 'targetChannel', 'scalar', 'string'),
        FieldDescriptor(7, 'metadata', 'metadata', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
    ),
    "suyori.plugin.v1.SendNotificationResponse": (
        FieldDescriptor(1, 'delivered', 'delivered', 'scalar', 'bool'),
        FieldDescriptor(2, 'provider_message_id', 'providerMessageId', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.SourceCapabilities": (
        FieldDescriptor(1, 'supported_protocols', 'supportedProtocols', 'enum', 'suyori.plugin.v1.ReleaseProtocol', repeated=True),
        FieldDescriptor(2, 'supports_instant_cache_check', 'supportsInstantCacheCheck', 'scalar', 'bool'),
        FieldDescriptor(3, 'supports_direct_redirect', 'supportsDirectRedirect', 'scalar', 'bool'),
        FieldDescriptor(4, 'supports_byte_range_stream', 'supportsByteRangeStream', 'scalar', 'bool'),
        FieldDescriptor(5, 'supports_uncached_acquisition', 'supportsUncachedAcquisition', 'scalar', 'bool'),
        FieldDescriptor(6, 'supports_prewarm', 'supportsPrewarm', 'scalar', 'bool'),
        FieldDescriptor(7, 'supports_async_acquisition', 'supportsAsyncAcquisition', 'scalar', 'bool'),
    ),
    "suyori.plugin.v1.StartAuthorizationRequest": (
        FieldDescriptor(1, 'redirect_uri', 'redirectUri', 'scalar', 'string'),
        FieldDescriptor(2, 'state', 'state', 'scalar', 'string'),
        FieldDescriptor(3, 'code_challenge', 'codeChallenge', 'scalar', 'string'),
        FieldDescriptor(4, 'code_challenge_method', 'codeChallengeMethod', 'scalar', 'string'),
        FieldDescriptor(5, 'scopes', 'scopes', 'scalar', 'string', repeated=True),
        FieldDescriptor(6, 'nonce', 'nonce', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.StartAuthorizationResponse": (
        FieldDescriptor(1, 'authorization_url', 'authorizationUrl', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.StartDeviceFlowRequest": (
        FieldDescriptor(1, 'scopes', 'scopes', 'scalar', 'string', repeated=True),
    ),
    "suyori.plugin.v1.StartDeviceFlowResponse": (
        FieldDescriptor(1, 'device_code', 'deviceCode', 'scalar', 'string'),
        FieldDescriptor(2, 'user_code', 'userCode', 'scalar', 'string'),
        FieldDescriptor(3, 'verification_uri', 'verificationUri', 'scalar', 'string'),
        FieldDescriptor(4, 'verification_uri_complete', 'verificationUriComplete', 'scalar', 'string'),
        FieldDescriptor(5, 'expires_in_seconds', 'expiresInSeconds', 'scalar', 'uint32'),
        FieldDescriptor(6, 'poll_interval_seconds', 'pollIntervalSeconds', 'scalar', 'uint32'),
    ),
    "suyori.plugin.v1.StartTrackerOAuthRequest": (
        FieldDescriptor(1, 'redirect_uri', 'redirectUri', 'scalar', 'string'),
        FieldDescriptor(2, 'state', 'state', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.StartTrackerOAuthResponse": (
        FieldDescriptor(1, 'authorization_url', 'authorizationUrl', 'scalar', 'string'),
        FieldDescriptor(2, 'flow_context', 'flowContext', 'scalar', 'bytes'),
    ),
    "suyori.plugin.v1.StartTransformSessionRequest": (
        FieldDescriptor(1, 'source_stream', 'sourceStream', 'message', 'suyori.plugin.v1.MediaStreamDescriptor'),
        FieldDescriptor(2, 'client', 'client', 'message', 'suyori.common.v1.ClientCapabilities'),
        FieldDescriptor(3, 'limits', 'limits', 'message', 'suyori.plugin.v1.TransformPolicyLimits'),
        FieldDescriptor(4, 'start_position_seconds', 'startPositionSeconds', 'scalar', 'double'),
    ),
    "suyori.plugin.v1.StartTransformSessionResponse": (
        FieldDescriptor(1, 'transform_session_id', 'transformSessionId', 'scalar', 'string'),
        FieldDescriptor(2, 'active_mode', 'activeMode', 'enum', 'suyori.common.v1.DeliveryMode'),
        FieldDescriptor(3, 'playlist_or_stream_url', 'playlistOrStreamUrl', 'scalar', 'string'),
        FieldDescriptor(4, 'headers', 'headers', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
        FieldDescriptor(5, 'embedded_subtitles', 'embeddedSubtitles', 'message', 'suyori.plugin.v1.SubtitleTrack', repeated=True),
        FieldDescriptor(6, 'chapters', 'chapters', 'message', 'suyori.plugin.v1.ChapterMark', repeated=True),
        FieldDescriptor(7, 'trickplay', 'trickplay', 'message', 'suyori.plugin.v1.TrickplaySheet', optional=True),
        FieldDescriptor(8, 'output_stream', 'outputStream', 'message', 'suyori.plugin.v1.MediaStreamDescriptor', optional=True),
    ),
    "suyori.plugin.v1.StatStorageItemRequest": (
        FieldDescriptor(1, 'item_id', 'itemId', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.StatStorageItemResponse": (
        FieldDescriptor(1, 'item', 'item', 'message', 'suyori.plugin.v1.StorageItem'),
    ),
    "suyori.plugin.v1.StopTransformSessionRequest": (
        FieldDescriptor(1, 'transform_session_id', 'transformSessionId', 'scalar', 'string'),
    ),
    "suyori.plugin.v1.StopTransformSessionResponse": (
    ),
    "suyori.plugin.v1.StorageCapabilities": (
        FieldDescriptor(1, 'read_only', 'readOnly', 'scalar', 'bool'),
        FieldDescriptor(2, 'supports_direct_url', 'supportsDirectUrl', 'scalar', 'bool'),
        FieldDescriptor(3, 'supports_byte_range', 'supportsByteRange', 'scalar', 'bool'),
        FieldDescriptor(4, 'supports_file_hashing', 'supportsFileHashing', 'scalar', 'bool'),
        FieldDescriptor(5, 'hash_algorithms', 'hashAlgorithms', 'scalar', 'string', repeated=True),
    ),
    "suyori.plugin.v1.StorageItem": (
        FieldDescriptor(1, 'item_id', 'itemId', 'scalar', 'string'),
        FieldDescriptor(2, 'path', 'path', 'scalar', 'string'),
        FieldDescriptor(3, 'size_bytes', 'sizeBytes', 'scalar', 'uint64'),
        FieldDescriptor(4, 'modified_at', 'modifiedAt', 'message', 'google.protobuf.Timestamp'),
        FieldDescriptor(5, 'hashes', 'hashes', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
    ),
    "suyori.plugin.v1.SubtitleCapabilities": (
        FieldDescriptor(1, 'supported_domains', 'supportedDomains', 'enum', 'suyori.common.v1.MediaDomain', repeated=True),
        FieldDescriptor(2, 'supported_formats', 'supportedFormats', 'scalar', 'string', repeated=True),
        FieldDescriptor(3, 'supports_file_hash_search', 'supportsFileHashSearch', 'scalar', 'bool'),
        FieldDescriptor(4, 'supports_release_title_search', 'supportsReleaseTitleSearch', 'scalar', 'bool'),
        FieldDescriptor(5, 'supports_hearing_impaired_filter', 'supportsHearingImpairedFilter', 'scalar', 'bool'),
        FieldDescriptor(6, 'supports_forced_filter', 'supportsForcedFilter', 'scalar', 'bool'),
    ),
    "suyori.plugin.v1.SubtitleTrack": (
        FieldDescriptor(1, 'track_id', 'trackId', 'scalar', 'string'),
        FieldDescriptor(2, 'language', 'language', 'scalar', 'string'),
        FieldDescriptor(3, 'label', 'label', 'scalar', 'string'),
        FieldDescriptor(4, 'format', 'format', 'scalar', 'string'),
        FieldDescriptor(5, 'hearing_impaired', 'hearingImpaired', 'scalar', 'bool'),
        FieldDescriptor(6, 'forced', 'forced', 'scalar', 'bool'),
        FieldDescriptor(7, 'source_plugin_id', 'sourcePluginId', 'scalar', 'string'),
        FieldDescriptor(8, 'match_confidence', 'matchConfidence', 'scalar', 'float', optional=True),
        FieldDescriptor(9, 'font_urls', 'fontUrls', 'scalar', 'string', repeated=True),
        FieldDescriptor(10, 'url', 'url', 'scalar', 'string', optional=True),
    ),
    "suyori.plugin.v1.TrackerAuthContext": (
        FieldDescriptor(1, 'account_handle', 'accountHandle', 'scalar', 'string'),
        FieldDescriptor(2, 'access_token', 'accessToken', 'scalar', 'string'),
        FieldDescriptor(3, 'refresh_token', 'refreshToken', 'scalar', 'string'),
        FieldDescriptor(4, 'expires_at', 'expiresAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.plugin.v1.TransformCapabilities": (
        FieldDescriptor(1, 'supported_modes', 'supportedModes', 'enum', 'suyori.common.v1.DeliveryMode', repeated=True),
        FieldDescriptor(2, 'hardware_accel', 'hardwareAccel', 'enum', 'suyori.common.v1.HardwareAccelKind', repeated=True),
        FieldDescriptor(3, 'preserves_ass_subtitles', 'preservesAssSubtitles', 'scalar', 'bool'),
        FieldDescriptor(4, 'preserves_embedded_fonts', 'preservesEmbeddedFonts', 'scalar', 'bool'),
        FieldDescriptor(5, 'preserves_chapters', 'preservesChapters', 'scalar', 'bool'),
        FieldDescriptor(6, 'preserves_hdr_metadata', 'preservesHdrMetadata', 'scalar', 'bool'),
        FieldDescriptor(7, 'max_concurrent_sessions', 'maxConcurrentSessions', 'scalar', 'uint32'),
        FieldDescriptor(8, 'active_sessions', 'activeSessions', 'scalar', 'uint32'),
        FieldDescriptor(9, 'supports_probe_media', 'supportsProbeMedia', 'scalar', 'bool'),
        FieldDescriptor(10, 'supports_generate_trickplay', 'supportsGenerateTrickplay', 'scalar', 'bool'),
    ),
    "suyori.plugin.v1.TransformPolicyLimits": (
        FieldDescriptor(1, 'allow_lossless_remux', 'allowLosslessRemux', 'scalar', 'bool'),
        FieldDescriptor(2, 'allow_audio_transcode', 'allowAudioTranscode', 'scalar', 'bool'),
        FieldDescriptor(3, 'allow_video_transcode', 'allowVideoTranscode', 'scalar', 'bool'),
        FieldDescriptor(4, 'preserve_ass_subtitles', 'preserveAssSubtitles', 'scalar', 'bool'),
        FieldDescriptor(5, 'preserve_hdr_metadata', 'preserveHdrMetadata', 'scalar', 'bool'),
        FieldDescriptor(6, 'max_video_bitrate_kbps', 'maxVideoBitrateKbps', 'scalar', 'uint32', optional=True),
    ),
    "suyori.plugin.v1.TrickplaySheet": (
        FieldDescriptor(1, 'interval_seconds', 'intervalSeconds', 'scalar', 'uint32'),
        FieldDescriptor(2, 'tile_width', 'tileWidth', 'scalar', 'uint32'),
        FieldDescriptor(3, 'tile_height', 'tileHeight', 'scalar', 'uint32'),
        FieldDescriptor(4, 'columns', 'columns', 'scalar', 'uint32'),
        FieldDescriptor(5, 'rows', 'rows', 'scalar', 'uint32'),
        FieldDescriptor(6, 'sprite_urls', 'spriteUrls', 'scalar', 'string', repeated=True),
        FieldDescriptor(7, 'vtt_url', 'vttUrl', 'scalar', 'string', optional=True),
    ),
    "suyori.plugin.v1.UpdatePresenceRequest": (
        FieldDescriptor(1, 'profile_id', 'profileId', 'scalar', 'string'),
        FieldDescriptor(2, 'media', 'media', 'message', 'suyori.common.v1.CanonicalRef'),
        FieldDescriptor(3, 'episode', 'episode', 'message', 'suyori.common.v1.EpisodeRef', optional=True),
        FieldDescriptor(4, 'title', 'title', 'scalar', 'string'),
        FieldDescriptor(5, 'subtitle', 'subtitle', 'scalar', 'string'),
        FieldDescriptor(6, 'paused', 'paused', 'scalar', 'bool'),
        FieldDescriptor(7, 'position_seconds', 'positionSeconds', 'scalar', 'double'),
        FieldDescriptor(8, 'duration_seconds', 'durationSeconds', 'scalar', 'double'),
        FieldDescriptor(9, 'watch_together_room_id', 'watchTogetherRoomId', 'scalar', 'string'),
        FieldDescriptor(10, 'updated_at', 'updatedAt', 'message', 'google.protobuf.Timestamp'),
    ),
    "suyori.plugin.v1.UpdatePresenceResponse": (
    ),
    "suyori.plugin.v1.UpsertRemoteEntriesRequest": (
        FieldDescriptor(1, 'auth', 'auth', 'message', 'suyori.plugin.v1.TrackerAuthContext'),
        FieldDescriptor(2, 'entries', 'entries', 'message', 'suyori.plugin.v1.RemoteLibraryEntry', repeated=True),
    ),
    "suyori.plugin.v1.UpsertRemoteEntriesResponse": (
        FieldDescriptor(1, 'saved', 'saved', 'message', 'suyori.plugin.v1.RemoteLibraryEntry', repeated=True),
        FieldDescriptor(2, 'failed_external_ids', 'failedExternalIds', 'scalar', 'string', repeated=True),
    ),
    "suyori.plugin.v1.ValidateConfigRequest": (
        FieldDescriptor(1, 'config', 'config', 'message', 'google.protobuf.Struct'),
    ),
    "suyori.plugin.v1.ValidateConfigResponse": (
        FieldDescriptor(1, 'valid', 'valid', 'scalar', 'bool'),
        FieldDescriptor(2, 'errors', 'errors', 'scalar', 'string', repeated=True),
        FieldDescriptor(3, 'warnings', 'warnings', 'scalar', 'string', repeated=True),
    ),
    "suyori.plugin.v1.ValidateCredentialRequest": (
        FieldDescriptor(1, 'bearer_token', 'bearerToken', 'scalar', 'string'),
        FieldDescriptor(2, 'headers', 'headers', 'map', 'map', map_key_type='string', map_val_kind='scalar', map_val_type='string'),
    ),
    "suyori.plugin.v1.ValidateCredentialResponse": (
        FieldDescriptor(1, 'valid', 'valid', 'scalar', 'bool'),
        FieldDescriptor(2, 'principal', 'principal', 'message', 'suyori.plugin.v1.IdentityPrincipal'),
        FieldDescriptor(3, 'expires_at', 'expiresAt', 'message', 'google.protobuf.Timestamp'),
    ),
}

SERVICE_DESCRIPTORS: Final[dict[str, tuple[RpcDescriptor, ...]]] = {
    "suyori.api.v1.AuthService": (
        RpcDescriptor('suyori.api.v1.AuthService', 'ListAuthProviders', 'suyori.api.v1.ListAuthProvidersRequest', 'suyori.api.v1.ListAuthProvidersResponse'),
        RpcDescriptor('suyori.api.v1.AuthService', 'BeginLogin', 'suyori.api.v1.BeginLoginRequest', 'suyori.api.v1.BeginLoginResponse'),
        RpcDescriptor('suyori.api.v1.AuthService', 'FinishLogin', 'suyori.api.v1.FinishLoginRequest', 'suyori.api.v1.FinishLoginResponse'),
        RpcDescriptor('suyori.api.v1.AuthService', 'BeginDeviceLogin', 'suyori.api.v1.BeginDeviceLoginRequest', 'suyori.api.v1.BeginDeviceLoginResponse'),
        RpcDescriptor('suyori.api.v1.AuthService', 'PollDeviceLogin', 'suyori.api.v1.PollDeviceLoginRequest', 'suyori.api.v1.PollDeviceLoginResponse'),
        RpcDescriptor('suyori.api.v1.AuthService', 'RefreshSession', 'suyori.api.v1.RefreshSessionRequest', 'suyori.api.v1.RefreshSessionResponse'),
        RpcDescriptor('suyori.api.v1.AuthService', 'Logout', 'suyori.api.v1.LogoutRequest', 'suyori.api.v1.LogoutResponse'),
        RpcDescriptor('suyori.api.v1.AuthService', 'GetCurrentUser', 'suyori.api.v1.GetCurrentUserRequest', 'suyori.api.v1.GetCurrentUserResponse'),
    ),
    "suyori.api.v1.DataPortabilityService": (
        RpcDescriptor('suyori.api.v1.DataPortabilityService', 'ExportUserData', 'suyori.api.v1.ExportUserDataRequest', 'suyori.api.v1.ExportUserDataResponse', server_streaming=True),
        RpcDescriptor('suyori.api.v1.DataPortabilityService', 'ImportUserData', 'suyori.api.v1.ImportUserDataRequest', 'suyori.api.v1.ImportUserDataResponse', client_streaming=True),
    ),
    "suyori.api.v1.LibraryService": (
        RpcDescriptor('suyori.api.v1.LibraryService', 'GetLibraryEntry', 'suyori.api.v1.GetLibraryEntryRequest', 'suyori.api.v1.GetLibraryEntryResponse'),
        RpcDescriptor('suyori.api.v1.LibraryService', 'ListLibraryEntries', 'suyori.api.v1.ListLibraryEntriesRequest', 'suyori.api.v1.ListLibraryEntriesResponse'),
        RpcDescriptor('suyori.api.v1.LibraryService', 'UpdateLibraryEntry', 'suyori.api.v1.UpdateLibraryEntryRequest', 'suyori.api.v1.UpdateLibraryEntryResponse'),
        RpcDescriptor('suyori.api.v1.LibraryService', 'DeleteLibraryEntry', 'suyori.api.v1.DeleteLibraryEntryRequest', 'suyori.api.v1.DeleteLibraryEntryResponse'),
        RpcDescriptor('suyori.api.v1.LibraryService', 'MarkEpisodeWatched', 'suyori.api.v1.MarkEpisodeWatchedRequest', 'suyori.api.v1.MarkEpisodeWatchedResponse'),
        RpcDescriptor('suyori.api.v1.LibraryService', 'ListSyncConflicts', 'suyori.api.v1.ListSyncConflictsRequest', 'suyori.api.v1.ListSyncConflictsResponse'),
        RpcDescriptor('suyori.api.v1.LibraryService', 'ResolveSyncConflict', 'suyori.api.v1.ResolveSyncConflictRequest', 'suyori.api.v1.ResolveSyncConflictResponse'),
        RpcDescriptor('suyori.api.v1.LibraryService', 'TriggerLibrarySync', 'suyori.api.v1.TriggerLibrarySyncRequest', 'suyori.api.v1.TriggerLibrarySyncResponse'),
    ),
    "suyori.api.v1.MediaService": (
        RpcDescriptor('suyori.api.v1.MediaService', 'GetAiringSchedule', 'suyori.api.v1.GetAiringScheduleRequest', 'suyori.api.v1.GetAiringScheduleResponse'),
        RpcDescriptor('suyori.api.v1.MediaService', 'GetMedia', 'suyori.api.v1.GetMediaRequest', 'suyori.api.v1.GetMediaResponse'),
        RpcDescriptor('suyori.api.v1.MediaService', 'SearchMedia', 'suyori.api.v1.SearchMediaRequest', 'suyori.api.v1.SearchMediaResponse'),
    ),
    "suyori.api.v1.PlaybackService": (
        RpcDescriptor('suyori.api.v1.PlaybackService', 'ListPlaybackOptions', 'suyori.api.v1.ListPlaybackOptionsRequest', 'suyori.api.v1.ListPlaybackOptionsResponse'),
        RpcDescriptor('suyori.api.v1.PlaybackService', 'ReportPlaybackFailure', 'suyori.api.v1.ReportPlaybackFailureRequest', 'suyori.api.v1.ReportPlaybackFailureResponse'),
        RpcDescriptor('suyori.api.v1.PlaybackService', 'ResolvePlayback', 'suyori.api.v1.ResolvePlaybackRequest', 'suyori.api.v1.ResolvePlaybackResponse'),
        RpcDescriptor('suyori.api.v1.PlaybackService', 'ReportPlaybackProgress', 'suyori.api.v1.ReportPlaybackProgressRequest', 'suyori.api.v1.ReportPlaybackProgressResponse'),
        RpcDescriptor('suyori.api.v1.PlaybackService', 'FetchSubtitle', 'suyori.api.v1.FetchSubtitleRequest', 'suyori.api.v1.FetchSubtitleResponse'),
        RpcDescriptor('suyori.api.v1.PlaybackService', 'StopPlaybackSession', 'suyori.api.v1.StopPlaybackSessionRequest', 'suyori.api.v1.StopPlaybackSessionResponse'),
    ),
    "suyori.api.v1.ProfileService": (
        RpcDescriptor('suyori.api.v1.ProfileService', 'ListProfiles', 'suyori.api.v1.ListProfilesRequest', 'suyori.api.v1.ListProfilesResponse'),
        RpcDescriptor('suyori.api.v1.ProfileService', 'CreateProfile', 'suyori.api.v1.CreateProfileRequest', 'suyori.api.v1.CreateProfileResponse'),
        RpcDescriptor('suyori.api.v1.ProfileService', 'UpdateProfile', 'suyori.api.v1.UpdateProfileRequest', 'suyori.api.v1.UpdateProfileResponse'),
        RpcDescriptor('suyori.api.v1.ProfileService', 'DeleteProfile', 'suyori.api.v1.DeleteProfileRequest', 'suyori.api.v1.DeleteProfileResponse'),
        RpcDescriptor('suyori.api.v1.ProfileService', 'UpdatePlaybackPreferences', 'suyori.api.v1.UpdatePlaybackPreferencesRequest', 'suyori.api.v1.UpdatePlaybackPreferencesResponse'),
        RpcDescriptor('suyori.api.v1.ProfileService', 'StartProfileTrackerOAuth', 'suyori.api.v1.StartProfileTrackerOAuthRequest', 'suyori.api.v1.StartProfileTrackerOAuthResponse'),
        RpcDescriptor('suyori.api.v1.ProfileService', 'CompleteProfileTrackerOAuth', 'suyori.api.v1.CompleteProfileTrackerOAuthRequest', 'suyori.api.v1.CompleteProfileTrackerOAuthResponse'),
        RpcDescriptor('suyori.api.v1.ProfileService', 'UnlinkProfileTracker', 'suyori.api.v1.UnlinkProfileTrackerRequest', 'suyori.api.v1.UnlinkProfileTrackerResponse'),
    ),
    "suyori.api.v1.ViewService": (
        RpcDescriptor('suyori.api.v1.ViewService', 'GetLayout', 'suyori.api.v1.GetLayoutRequest', 'suyori.api.v1.GetLayoutResponse'),
        RpcDescriptor('suyori.api.v1.ViewService', 'EvaluateSmartView', 'suyori.api.v1.EvaluateSmartViewRequest', 'suyori.api.v1.EvaluateSmartViewResponse'),
    ),
    "suyori.api.v1.WatchTogetherService": (
        RpcDescriptor('suyori.api.v1.WatchTogetherService', 'GetServerTime', 'suyori.api.v1.GetServerTimeRequest', 'suyori.api.v1.GetServerTimeResponse'),
        RpcDescriptor('suyori.api.v1.WatchTogetherService', 'CreateWatchTogetherRoom', 'suyori.api.v1.CreateWatchTogetherRoomRequest', 'suyori.api.v1.CreateWatchTogetherRoomResponse'),
        RpcDescriptor('suyori.api.v1.WatchTogetherService', 'JoinWatchTogetherRoom', 'suyori.api.v1.JoinWatchTogetherRoomRequest', 'suyori.api.v1.JoinWatchTogetherRoomResponse'),
        RpcDescriptor('suyori.api.v1.WatchTogetherService', 'SyncWatchTogetherState', 'suyori.api.v1.SyncWatchTogetherStateRequest', 'suyori.api.v1.SyncWatchTogetherStateResponse'),
        RpcDescriptor('suyori.api.v1.WatchTogetherService', 'LeaveWatchTogetherRoom', 'suyori.api.v1.LeaveWatchTogetherRoomRequest', 'suyori.api.v1.LeaveWatchTogetherRoomResponse'),
    ),
    "suyori.ops.v1.OpsService": (
        RpcDescriptor('suyori.ops.v1.OpsService', 'GetSystemOverview', 'suyori.ops.v1.GetSystemOverviewRequest', 'suyori.ops.v1.GetSystemOverviewResponse'),
        RpcDescriptor('suyori.ops.v1.OpsService', 'ListPluginStatuses', 'suyori.ops.v1.ListPluginStatusesRequest', 'suyori.ops.v1.ListPluginStatusesResponse'),
        RpcDescriptor('suyori.ops.v1.OpsService', 'GetInfrastructureStatus', 'suyori.ops.v1.GetInfrastructureStatusRequest', 'suyori.ops.v1.GetInfrastructureStatusResponse'),
        RpcDescriptor('suyori.ops.v1.OpsService', 'ListSyncStatuses', 'suyori.ops.v1.ListSyncStatusesRequest', 'suyori.ops.v1.ListSyncStatusesResponse'),
        RpcDescriptor('suyori.ops.v1.OpsService', 'ListAllSyncConflicts', 'suyori.ops.v1.ListAllSyncConflictsRequest', 'suyori.ops.v1.ListAllSyncConflictsResponse'),
        RpcDescriptor('suyori.ops.v1.OpsService', 'GetEffectiveConfig', 'suyori.ops.v1.GetEffectiveConfigRequest', 'suyori.ops.v1.GetEffectiveConfigResponse'),
        RpcDescriptor('suyori.ops.v1.OpsService', 'ListPlaybackTraces', 'suyori.ops.v1.ListPlaybackTracesRequest', 'suyori.ops.v1.ListPlaybackTracesResponse'),
    ),
    "suyori.plugin.v1.CatalogPluginService": (
        RpcDescriptor('suyori.plugin.v1.CatalogPluginService', 'ListCatalogDefinitions', 'suyori.plugin.v1.ListCatalogDefinitionsRequest', 'suyori.plugin.v1.ListCatalogDefinitionsResponse'),
        RpcDescriptor('suyori.plugin.v1.CatalogPluginService', 'FetchCatalog', 'suyori.plugin.v1.FetchCatalogRequest', 'suyori.plugin.v1.FetchCatalogResponse'),
    ),
    "suyori.plugin.v1.IdentityPluginService": (
        RpcDescriptor('suyori.plugin.v1.IdentityPluginService', 'GetIdentityCapabilities', 'suyori.plugin.v1.GetIdentityCapabilitiesRequest', 'suyori.plugin.v1.GetIdentityCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.IdentityPluginService', 'StartAuthorization', 'suyori.plugin.v1.StartAuthorizationRequest', 'suyori.plugin.v1.StartAuthorizationResponse'),
        RpcDescriptor('suyori.plugin.v1.IdentityPluginService', 'CompleteAuthorization', 'suyori.plugin.v1.CompleteAuthorizationRequest', 'suyori.plugin.v1.CompleteAuthorizationResponse'),
        RpcDescriptor('suyori.plugin.v1.IdentityPluginService', 'StartDeviceFlow', 'suyori.plugin.v1.StartDeviceFlowRequest', 'suyori.plugin.v1.StartDeviceFlowResponse'),
        RpcDescriptor('suyori.plugin.v1.IdentityPluginService', 'PollDeviceFlow', 'suyori.plugin.v1.PollDeviceFlowRequest', 'suyori.plugin.v1.PollDeviceFlowResponse'),
        RpcDescriptor('suyori.plugin.v1.IdentityPluginService', 'ValidateCredential', 'suyori.plugin.v1.ValidateCredentialRequest', 'suyori.plugin.v1.ValidateCredentialResponse'),
        RpcDescriptor('suyori.plugin.v1.IdentityPluginService', 'RefreshToken', 'suyori.plugin.v1.RefreshTokenRequest', 'suyori.plugin.v1.RefreshTokenResponse'),
        RpcDescriptor('suyori.plugin.v1.IdentityPluginService', 'HandleScim', 'suyori.plugin.v1.HandleScimRequest', 'suyori.plugin.v1.HandleScimResponse'),
    ),
    "suyori.plugin.v1.ImportExportPluginService": (
        RpcDescriptor('suyori.plugin.v1.ImportExportPluginService', 'GetImportExportCapabilities', 'suyori.plugin.v1.GetImportExportCapabilitiesRequest', 'suyori.plugin.v1.GetImportExportCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.ImportExportPluginService', 'ParseImportPayload', 'suyori.plugin.v1.ParseImportPayloadRequest', 'suyori.plugin.v1.ParseImportPayloadResponse'),
        RpcDescriptor('suyori.plugin.v1.ImportExportPluginService', 'RenderExportPayload', 'suyori.plugin.v1.RenderExportPayloadRequest', 'suyori.plugin.v1.RenderExportPayloadResponse'),
    ),
    "suyori.plugin.v1.IndexerPluginService": (
        RpcDescriptor('suyori.plugin.v1.IndexerPluginService', 'GetIndexerCapabilities', 'suyori.plugin.v1.GetIndexerCapabilitiesRequest', 'suyori.plugin.v1.GetIndexerCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.IndexerPluginService', 'SearchByIds', 'suyori.plugin.v1.SearchByIdsRequest', 'suyori.plugin.v1.SearchByIdsResponse'),
        RpcDescriptor('suyori.plugin.v1.IndexerPluginService', 'FetchReleasePayload', 'suyori.plugin.v1.FetchReleasePayloadRequest', 'suyori.plugin.v1.FetchReleasePayloadResponse'),
    ),
    "suyori.plugin.v1.LibraryPluginService": (
        RpcDescriptor('suyori.plugin.v1.LibraryPluginService', 'GetLibraryCapabilities', 'suyori.plugin.v1.GetLibraryCapabilitiesRequest', 'suyori.plugin.v1.GetLibraryCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.LibraryPluginService', 'GetActivityWatermark', 'suyori.plugin.v1.GetActivityWatermarkRequest', 'suyori.plugin.v1.GetActivityWatermarkResponse'),
        RpcDescriptor('suyori.plugin.v1.LibraryPluginService', 'ListRemoteEntries', 'suyori.plugin.v1.ListRemoteEntriesRequest', 'suyori.plugin.v1.ListRemoteEntriesResponse'),
        RpcDescriptor('suyori.plugin.v1.LibraryPluginService', 'ListRemoteDelta', 'suyori.plugin.v1.ListRemoteDeltaRequest', 'suyori.plugin.v1.ListRemoteDeltaResponse'),
        RpcDescriptor('suyori.plugin.v1.LibraryPluginService', 'UpsertRemoteEntries', 'suyori.plugin.v1.UpsertRemoteEntriesRequest', 'suyori.plugin.v1.UpsertRemoteEntriesResponse'),
        RpcDescriptor('suyori.plugin.v1.LibraryPluginService', 'DeleteRemoteEntries', 'suyori.plugin.v1.DeleteRemoteEntriesRequest', 'suyori.plugin.v1.DeleteRemoteEntriesResponse'),
        RpcDescriptor('suyori.plugin.v1.LibraryPluginService', 'StartTrackerOAuth', 'suyori.plugin.v1.StartTrackerOAuthRequest', 'suyori.plugin.v1.StartTrackerOAuthResponse'),
        RpcDescriptor('suyori.plugin.v1.LibraryPluginService', 'ExchangeTrackerOAuth', 'suyori.plugin.v1.ExchangeTrackerOAuthRequest', 'suyori.plugin.v1.ExchangeTrackerOAuthResponse'),
        RpcDescriptor('suyori.plugin.v1.LibraryPluginService', 'RefreshTrackerOAuth', 'suyori.plugin.v1.RefreshTrackerOAuthRequest', 'suyori.plugin.v1.RefreshTrackerOAuthResponse'),
    ),
    "suyori.plugin.v1.MappingPluginService": (
        RpcDescriptor('suyori.plugin.v1.MappingPluginService', 'GetMappingCapabilities', 'suyori.plugin.v1.GetMappingCapabilitiesRequest', 'suyori.plugin.v1.GetMappingCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.MappingPluginService', 'ResolveIds', 'suyori.plugin.v1.ResolveIdsRequest', 'suyori.plugin.v1.ResolveIdsResponse'),
        RpcDescriptor('suyori.plugin.v1.MappingPluginService', 'BatchResolveIds', 'suyori.plugin.v1.BatchResolveIdsRequest', 'suyori.plugin.v1.BatchResolveIdsResponse'),
        RpcDescriptor('suyori.plugin.v1.MappingPluginService', 'GetDatasetRevision', 'suyori.plugin.v1.GetDatasetRevisionRequest', 'suyori.plugin.v1.GetDatasetRevisionResponse'),
    ),
    "suyori.plugin.v1.MetadataPluginService": (
        RpcDescriptor('suyori.plugin.v1.MetadataPluginService', 'GetMetadataCapabilities', 'suyori.plugin.v1.GetMetadataCapabilitiesRequest', 'suyori.plugin.v1.GetMetadataCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.MetadataPluginService', 'GetMediaMetadata', 'suyori.plugin.v1.GetMediaMetadataRequest', 'suyori.plugin.v1.GetMediaMetadataResponse'),
        RpcDescriptor('suyori.plugin.v1.MetadataPluginService', 'BatchGetMediaMetadata', 'suyori.plugin.v1.BatchGetMediaMetadataRequest', 'suyori.plugin.v1.BatchGetMediaMetadataResponse'),
        RpcDescriptor('suyori.plugin.v1.MetadataPluginService', 'GetEpisodesMetadata', 'suyori.plugin.v1.GetEpisodesMetadataRequest', 'suyori.plugin.v1.GetEpisodesMetadataResponse'),
        RpcDescriptor('suyori.plugin.v1.MetadataPluginService', 'SearchMediaMetadata', 'suyori.plugin.v1.SearchMediaMetadataRequest', 'suyori.plugin.v1.SearchMediaMetadataResponse'),
    ),
    "suyori.plugin.v1.NotificationsPluginService": (
        RpcDescriptor('suyori.plugin.v1.NotificationsPluginService', 'GetNotificationCapabilities', 'suyori.plugin.v1.GetNotificationCapabilitiesRequest', 'suyori.plugin.v1.GetNotificationCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.NotificationsPluginService', 'SendNotification', 'suyori.plugin.v1.SendNotificationRequest', 'suyori.plugin.v1.SendNotificationResponse'),
    ),
    "suyori.plugin.v1.PlaybackEnrichmentPluginService": (
        RpcDescriptor('suyori.plugin.v1.PlaybackEnrichmentPluginService', 'GetEnrichmentCapabilities', 'suyori.plugin.v1.GetEnrichmentCapabilitiesRequest', 'suyori.plugin.v1.GetEnrichmentCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.PlaybackEnrichmentPluginService', 'GetPlaybackSegments', 'suyori.plugin.v1.GetPlaybackSegmentsRequest', 'suyori.plugin.v1.GetPlaybackSegmentsResponse'),
        RpcDescriptor('suyori.plugin.v1.PlaybackEnrichmentPluginService', 'GetChapters', 'suyori.plugin.v1.GetChaptersRequest', 'suyori.plugin.v1.GetChaptersResponse'),
        RpcDescriptor('suyori.plugin.v1.PlaybackEnrichmentPluginService', 'GetTrickplay', 'suyori.plugin.v1.GetTrickplayRequest', 'suyori.plugin.v1.GetTrickplayResponse'),
    ),
    "suyori.plugin.v1.PlaybackTransformPluginService": (
        RpcDescriptor('suyori.plugin.v1.PlaybackTransformPluginService', 'ProbeMedia', 'suyori.plugin.v1.ProbeMediaRequest', 'suyori.plugin.v1.ProbeMediaResponse'),
        RpcDescriptor('suyori.plugin.v1.PlaybackTransformPluginService', 'GenerateTrickplay', 'suyori.plugin.v1.GenerateTrickplayRequest', 'suyori.plugin.v1.GenerateTrickplayResponse'),
        RpcDescriptor('suyori.plugin.v1.PlaybackTransformPluginService', 'GetTransformCapabilities', 'suyori.plugin.v1.GetTransformCapabilitiesRequest', 'suyori.plugin.v1.GetTransformCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.PlaybackTransformPluginService', 'PlanTransform', 'suyori.plugin.v1.PlanTransformRequest', 'suyori.plugin.v1.PlanTransformResponse'),
        RpcDescriptor('suyori.plugin.v1.PlaybackTransformPluginService', 'StartTransformSession', 'suyori.plugin.v1.StartTransformSessionRequest', 'suyori.plugin.v1.StartTransformSessionResponse'),
        RpcDescriptor('suyori.plugin.v1.PlaybackTransformPluginService', 'StopTransformSession', 'suyori.plugin.v1.StopTransformSessionRequest', 'suyori.plugin.v1.StopTransformSessionResponse'),
    ),
    "suyori.plugin.v1.PluginService": (
        RpcDescriptor('suyori.plugin.v1.PluginService', 'GetManifest', 'suyori.plugin.v1.GetManifestRequest', 'suyori.plugin.v1.GetManifestResponse'),
        RpcDescriptor('suyori.plugin.v1.PluginService', 'HealthCheck', 'suyori.plugin.v1.HealthCheckRequest', 'suyori.plugin.v1.HealthCheckResponse'),
        RpcDescriptor('suyori.plugin.v1.PluginService', 'ValidateConfig', 'suyori.plugin.v1.ValidateConfigRequest', 'suyori.plugin.v1.ValidateConfigResponse'),
        RpcDescriptor('suyori.plugin.v1.PluginService', 'GetRateLimitStatus', 'suyori.plugin.v1.GetRateLimitStatusRequest', 'suyori.plugin.v1.GetRateLimitStatusResponse'),
    ),
    "suyori.plugin.v1.PresencePluginService": (
        RpcDescriptor('suyori.plugin.v1.PresencePluginService', 'GetPresenceCapabilities', 'suyori.plugin.v1.GetPresenceCapabilitiesRequest', 'suyori.plugin.v1.GetPresenceCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.PresencePluginService', 'UpdatePresence', 'suyori.plugin.v1.UpdatePresenceRequest', 'suyori.plugin.v1.UpdatePresenceResponse'),
        RpcDescriptor('suyori.plugin.v1.PresencePluginService', 'ClearPresence', 'suyori.plugin.v1.ClearPresenceRequest', 'suyori.plugin.v1.ClearPresenceResponse'),
    ),
    "suyori.plugin.v1.RecommendationPluginService": (
        RpcDescriptor('suyori.plugin.v1.RecommendationPluginService', 'GetRecommendationCapabilities', 'suyori.plugin.v1.GetRecommendationCapabilitiesRequest', 'suyori.plugin.v1.GetRecommendationCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.RecommendationPluginService', 'GetRecommendations', 'suyori.plugin.v1.GetRecommendationsRequest', 'suyori.plugin.v1.GetRecommendationsResponse'),
    ),
    "suyori.plugin.v1.ReleaseIntelligencePluginService": (
        RpcDescriptor('suyori.plugin.v1.ReleaseIntelligencePluginService', 'GetReleaseIntelligenceCapabilities', 'suyori.plugin.v1.GetReleaseIntelligenceCapabilitiesRequest', 'suyori.plugin.v1.GetReleaseIntelligenceCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.ReleaseIntelligencePluginService', 'AnalyzeCandidates', 'suyori.plugin.v1.AnalyzeCandidatesRequest', 'suyori.plugin.v1.AnalyzeCandidatesResponse'),
        RpcDescriptor('suyori.plugin.v1.ReleaseIntelligencePluginService', 'ListRulePacks', 'suyori.plugin.v1.ListRulePacksRequest', 'suyori.plugin.v1.ListRulePacksResponse'),
        RpcDescriptor('suyori.plugin.v1.ReleaseIntelligencePluginService', 'FetchRulePack', 'suyori.plugin.v1.FetchRulePackRequest', 'suyori.plugin.v1.FetchRulePackResponse'),
    ),
    "suyori.plugin.v1.SourcePluginService": (
        RpcDescriptor('suyori.plugin.v1.SourcePluginService', 'GetSourceCapabilities', 'suyori.plugin.v1.GetSourceCapabilitiesRequest', 'suyori.plugin.v1.GetSourceCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.SourcePluginService', 'CheckAvailability', 'suyori.plugin.v1.CheckAvailabilityRequest', 'suyori.plugin.v1.CheckAvailabilityResponse'),
        RpcDescriptor('suyori.plugin.v1.SourcePluginService', 'PrewarmCandidate', 'suyori.plugin.v1.PrewarmCandidateRequest', 'suyori.plugin.v1.PrewarmCandidateResponse'),
        RpcDescriptor('suyori.plugin.v1.SourcePluginService', 'ResolveStream', 'suyori.plugin.v1.ResolveStreamRequest', 'suyori.plugin.v1.ResolveStreamResponse'),
        RpcDescriptor('suyori.plugin.v1.SourcePluginService', 'ReleaseSourceSession', 'suyori.plugin.v1.ReleaseSourceSessionRequest', 'suyori.plugin.v1.ReleaseSourceSessionResponse'),
    ),
    "suyori.plugin.v1.StoragePluginService": (
        RpcDescriptor('suyori.plugin.v1.StoragePluginService', 'GetStorageCapabilities', 'suyori.plugin.v1.GetStorageCapabilitiesRequest', 'suyori.plugin.v1.GetStorageCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.StoragePluginService', 'ListStorageItems', 'suyori.plugin.v1.ListStorageItemsRequest', 'suyori.plugin.v1.ListStorageItemsResponse'),
        RpcDescriptor('suyori.plugin.v1.StoragePluginService', 'StatStorageItem', 'suyori.plugin.v1.StatStorageItemRequest', 'suyori.plugin.v1.StatStorageItemResponse'),
        RpcDescriptor('suyori.plugin.v1.StoragePluginService', 'GetStorageDirectUrl', 'suyori.plugin.v1.GetStorageDirectUrlRequest', 'suyori.plugin.v1.GetStorageDirectUrlResponse'),
    ),
    "suyori.plugin.v1.SubtitlesPluginService": (
        RpcDescriptor('suyori.plugin.v1.SubtitlesPluginService', 'GetSubtitleCapabilities', 'suyori.plugin.v1.GetSubtitleCapabilitiesRequest', 'suyori.plugin.v1.GetSubtitleCapabilitiesResponse'),
        RpcDescriptor('suyori.plugin.v1.SubtitlesPluginService', 'SearchSubtitles', 'suyori.plugin.v1.SearchSubtitlesRequest', 'suyori.plugin.v1.SearchSubtitlesResponse'),
        RpcDescriptor('suyori.plugin.v1.SubtitlesPluginService', 'FetchSubtitle', 'suyori.plugin.v1.FetchSubtitleRequest', 'suyori.plugin.v1.FetchSubtitleResponse'),
    ),
}

PROCEDURE_DESCRIPTORS: Final[dict[tuple[str, str], RpcDescriptor]] = {
    (rpc.service, rpc.method): rpc for rpcs in SERVICE_DESCRIPTORS.values() for rpc in rpcs
}
