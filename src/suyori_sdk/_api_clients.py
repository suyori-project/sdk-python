"""Public API service sub-clients for ``suyori.api.v1.*``."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, Any

from .contracts import (
    ClientCapabilities,
    ConflictPolicy,
    MediaDomain,
    PageRequest,
    WatchStatus,
    to_proto_json,
)

if TYPE_CHECKING:
    from .client import SuyoriClient


class AuthServiceClient:
    """Client methods for ``suyori.api.v1.AuthService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

    def list_auth_providers(self) -> dict[str, Any]:
        return self._client.call("AuthService", "ListAuthProviders", {})

    def begin_login(self, plugin_id: str, redirect_uri: str, code_challenge: str) -> dict[str, Any]:
        return self._client.call(
            "AuthService", "BeginLogin",
            {"pluginId": plugin_id, "redirectUri": redirect_uri, "codeChallenge": code_challenge},
        )

    def finish_login(
        self, plugin_id: str, code: str, state: str, redirect_uri: str, code_verifier: str
    ) -> dict[str, Any]:
        return self._client.call(
            "AuthService", "FinishLogin",
            {
                "pluginId": plugin_id, "code": code, "state": state,
                "redirectUri": redirect_uri, "codeVerifier": code_verifier,
            },
        )

    def begin_device_login(self, plugin_id: str) -> dict[str, Any]:
        return self._client.call("AuthService", "BeginDeviceLogin", {"pluginId": plugin_id})

    def poll_device_login(self, plugin_id: str, device_code: str) -> dict[str, Any]:
        return self._client.call(
            "AuthService", "PollDeviceLogin", {"pluginId": plugin_id, "deviceCode": device_code}
        )


class ProfileServiceClient:
    """Client methods for ``suyori.api.v1.ProfileService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

    def list_profiles(self) -> dict[str, Any]:
        return self._client.call("ProfileService", "ListProfiles", {})

    def create_profile(self, name: str) -> dict[str, Any]:
        return self._client.call("ProfileService", "CreateProfile", {"name": name})

    def update_playback_preferences(
        self, profile_id: str, preferences: Mapping[str, Any]
    ) -> dict[str, Any]:
        return self._client.call(
            "ProfileService", "UpdatePlaybackPreferences",
            {"profileId": profile_id, "preferences": to_proto_json(preferences)},
        )

    def start_profile_tracker_oauth(
        self, profile_id: str, plugin_id: str, redirect_uri: str
    ) -> dict[str, Any]:
        return self._client.call(
            "ProfileService", "StartProfileTrackerOAuth",
            {"profileId": profile_id, "pluginId": plugin_id, "redirectUri": redirect_uri},
        )

    def complete_profile_tracker_oauth(
        self, profile_id: str, plugin_id: str, code: str, state: str, redirect_uri: str
    ) -> dict[str, Any]:
        return self._client.call(
            "ProfileService", "CompleteProfileTrackerOAuth",
            {
                "profileId": profile_id, "pluginId": plugin_id, "code": code,
                "state": state, "redirectUri": redirect_uri,
            },
        )

    def unlink_profile_tracker(self, profile_id: str, plugin_id: str) -> dict[str, Any]:
        return self._client.call(
            "ProfileService", "UnlinkProfileTracker",
            {"profileId": profile_id, "pluginId": plugin_id},
        )


class LibraryServiceClient:
    """Client methods for ``suyori.api.v1.LibraryService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

    def get_library_entry(self, profile_id: str, canonical_media_id: str) -> dict[str, Any]:
        return self._client.call(
            "LibraryService", "GetLibraryEntry",
            {"profileId": profile_id, "canonicalMediaId": canonical_media_id},
        )

    def list_library_entries(
        self,
        profile_id: str,
        *,
        domain: MediaDomain | str | None = None,
        statuses: Sequence[WatchStatus | str] | None = None,
        page: PageRequest | Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"profileId": profile_id}
        if domain is not None:
            payload["domain"] = to_proto_json(domain)
        if statuses is not None:
            payload["statuses"] = [to_proto_json(s) for s in statuses]
        if page is not None:
            payload["page"] = to_proto_json(page)
        return self._client.call("LibraryService", "ListLibraryEntries", payload)

    def update_library_entry(
        self,
        profile_id: str,
        canonical_media_id: str,
        *,
        status: WatchStatus | str | None = None,
        score_normalized: int | None = None,
        rewatch_count: int | None = None,
        notes: str | None = None,
        is_private: bool | None = None,
        custom_lists: Sequence[str] | None = None,
        idempotency_key: str = "",
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"profileId": profile_id, "canonicalMediaId": canonical_media_id}
        if status is not None:
            payload["status"] = to_proto_json(status)
        if score_normalized is not None:
            payload["scoreNormalized"] = score_normalized
        if rewatch_count is not None:
            payload["rewatchCount"] = rewatch_count
        if notes is not None:
            payload["notes"] = notes
        if is_private is not None:
            payload["isPrivate"] = is_private
        if custom_lists is not None:
            payload["customLists"] = list(custom_lists)
        if idempotency_key:
            payload["idempotencyKey"] = idempotency_key
        return self._client.call("LibraryService", "UpdateLibraryEntry", payload)

    def mark_episode_watched(
        self,
        profile_id: str,
        canonical_media_id: str,
        canonical_episode_id: str,
        watched: bool = True,
        *,
        position_seconds: float | None = None,
        duration_seconds: float | None = None,
        idempotency_key: str = "",
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "profileId": profile_id, "canonicalMediaId": canonical_media_id,
            "canonicalEpisodeId": canonical_episode_id, "watched": watched,
        }
        if position_seconds is not None:
            payload["positionSeconds"] = position_seconds
        if duration_seconds is not None:
            payload["durationSeconds"] = duration_seconds
        if idempotency_key:
            payload["idempotencyKey"] = idempotency_key
        return self._client.call("LibraryService", "MarkEpisodeWatched", payload)

    def resolve_sync_conflict(
        self, conflict_id: str, resolution: ConflictPolicy | str
    ) -> dict[str, Any]:
        return self._client.call(
            "LibraryService", "ResolveSyncConflict",
            {"conflictId": conflict_id, "resolution": to_proto_json(resolution)},
        )


class MediaServiceClient:
    """Client methods for ``suyori.api.v1.MediaService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

    def get_media(self, profile_id: str, canonical_media_id: str) -> dict[str, Any]:
        return self._client.call(
            "MediaService", "GetMedia",
            {"profileId": profile_id, "canonicalMediaId": canonical_media_id},
        )

    def search_media(
        self,
        profile_id: str,
        query: str,
        *,
        domain: MediaDomain | str | None = None,
        page: PageRequest | Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"profileId": profile_id, "query": query}
        if domain is not None:
            payload["domain"] = to_proto_json(domain)
        if page is not None:
            payload["page"] = to_proto_json(page)
        return self._client.call("MediaService", "SearchMedia", payload)


class ViewServiceClient:
    """Client methods for ``suyori.api.v1.ViewService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

    def get_layout(
        self, profile_id: str, placement: str, *, items_per_shelf: int | None = None
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"profileId": profile_id, "placement": placement}
        if items_per_shelf is not None:
            payload["itemsPerShelf"] = items_per_shelf
        return self._client.call("ViewService", "GetLayout", payload)

    def evaluate_smart_view(
        self, profile_id: str, view_id: str, *, page: PageRequest | Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"profileId": profile_id, "viewId": view_id}
        if page is not None:
            payload["page"] = to_proto_json(page)
        return self._client.call("ViewService", "EvaluateSmartView", payload)


class PlaybackServiceClient:
    """Client methods for ``suyori.api.v1.PlaybackService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

    def resolve_playback(
        self,
        profile_id: str,
        canonical_media_id: str,
        client: ClientCapabilities | Mapping[str, Any],
        *,
        canonical_episode_id: str | None = None,
        preferred_option_id: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "profileId": profile_id, "canonicalMediaId": canonical_media_id,
            "client": to_proto_json(client),
        }
        if canonical_episode_id is not None:
            payload["canonicalEpisodeId"] = canonical_episode_id
        if preferred_option_id is not None:
            payload["preferredOptionId"] = preferred_option_id
        return self._client.call("PlaybackService", "ResolvePlayback", payload)

    def report_playback_progress(
        self,
        profile_id: str,
        canonical_media_id: str,
        position_seconds: float,
        duration_seconds: float,
        paused: bool,
        playback_session_id: str,
        *,
        canonical_episode_id: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "profileId": profile_id, "canonicalMediaId": canonical_media_id,
            "positionSeconds": position_seconds, "durationSeconds": duration_seconds,
            "paused": paused, "playbackSessionId": playback_session_id,
        }
        if canonical_episode_id is not None:
            payload["canonicalEpisodeId"] = canonical_episode_id
        return self._client.call("PlaybackService", "ReportPlaybackProgress", payload)


class WatchTogetherServiceClient:
    """Client methods for ``suyori.api.v1.WatchTogetherService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

    def create_watch_together_room(
        self, profile_id: str, canonical_media_id: str, *, canonical_episode_id: str | None = None
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"profileId": profile_id, "canonicalMediaId": canonical_media_id}
        if canonical_episode_id is not None:
            payload["canonicalEpisodeId"] = canonical_episode_id
        return self._client.call("WatchTogetherService", "CreateWatchTogetherRoom", payload)

    def join_watch_together_room(self, profile_id: str, room_id: str) -> dict[str, Any]:
        return self._client.call(
            "WatchTogetherService", "JoinWatchTogetherRoom",
            {"profileId": profile_id, "roomId": room_id},
        )

    def sync_watch_together_state(
        self,
        profile_id: str,
        room_id: str,
        playing: bool,
        position_seconds: float,
        playback_rate: float,
        expected_revision: int,
    ) -> dict[str, Any]:
        return self._client.call(
            "WatchTogetherService", "SyncWatchTogetherState",
            {
                "profileId": profile_id, "roomId": room_id, "playing": playing,
                "positionSeconds": position_seconds, "playbackRate": playback_rate,
                "expectedRevision": expected_revision,
            },
        )

    def leave_watch_together_room(self, profile_id: str, room_id: str) -> dict[str, Any]:
        return self._client.call(
            "WatchTogetherService", "LeaveWatchTogetherRoom",
            {"profileId": profile_id, "roomId": room_id},
        )
