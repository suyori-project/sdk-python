"""Public API service sub-clients for ``suyori.api.v1.*``."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import TYPE_CHECKING, Any

from ._api_media_clients import (
    MediaServiceClient,
    PlaybackServiceClient,
    ViewServiceClient,
    WatchTogetherServiceClient,
)
from ._generated.api_v1 import PlaybackPreferences
from ._proto_well_known import format_fieldmask_json
from .contracts import (
    ConflictPolicy,
    MediaDomain,
    PageRequest,
    WatchStatus,
    to_proto_json,
)
from .secrets import SecretStr

if TYPE_CHECKING:
    from .client import SuyoriClient


class AuthServiceClient:
    """Client methods for ``suyori.api.v1.AuthService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

    def list_auth_providers(self) -> dict[str, Any]:
        return self._client.call("AuthService", "ListAuthProviders", {})

    def begin_login(
        self,
        plugin_id: str,
        redirect_uri: str,
        code_challenge: str,
        *,
        code_challenge_method: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "pluginId": plugin_id,
            "redirectUri": redirect_uri,
            "codeChallenge": code_challenge,
        }
        if code_challenge_method is not None:
            payload["codeChallengeMethod"] = code_challenge_method
        return self._client.call("AuthService", "BeginLogin", payload)

    def finish_login(
        self, plugin_id: str, code: str, state: str, redirect_uri: str, code_verifier: str
    ) -> dict[str, Any]:
        return self._client.call(
            "AuthService",
            "FinishLogin",
            {
                "pluginId": plugin_id,
                "code": code,
                "state": state,
                "redirectUri": redirect_uri,
                "codeVerifier": code_verifier,
            },
        )

    def begin_device_login(self, plugin_id: str) -> dict[str, Any]:
        return self._client.call("AuthService", "BeginDeviceLogin", {"pluginId": plugin_id})

    def poll_device_login(self, plugin_id: str, device_code: str) -> dict[str, Any]:
        return self._client.call(
            "AuthService",
            "PollDeviceLogin",
            {"pluginId": plugin_id, "deviceCode": device_code},
        )

    def refresh_session(self, refresh_token: str | SecretStr) -> dict[str, Any]:
        token_val = refresh_token.expose() if isinstance(refresh_token, SecretStr) else refresh_token
        return self._client.call("AuthService", "RefreshSession", {"refreshToken": token_val})

    def logout(self) -> dict[str, Any]:
        return self._client.call("AuthService", "Logout", {})

    def get_current_user(self) -> dict[str, Any]:
        return self._client.call("AuthService", "GetCurrentUser", {})


class ProfileServiceClient:
    """Client methods for ``suyori.api.v1.ProfileService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

    def list_profiles(self) -> dict[str, Any]:
        return self._client.call("ProfileService", "ListProfiles", {})

    def create_profile(self, name: str) -> dict[str, Any]:
        return self._client.call("ProfileService", "CreateProfile", {"name": name})

    def update_profile(
        self,
        profile_id: str,
        *,
        name: str | None = None,
        make_default: bool = False,
        playback_preferences: PlaybackPreferences | Mapping[str, Any] | None = None,
        default_domain: MediaDomain | str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"profileId": profile_id}
        if name is not None:
            payload["name"] = name
        if make_default:
            payload["makeDefault"] = True
        if playback_preferences is not None:
            payload["playbackPreferences"] = to_proto_json(playback_preferences)
        if default_domain is not None:
            payload["defaultDomain"] = to_proto_json(default_domain)
        return self._client.call("ProfileService", "UpdateProfile", payload)

    def delete_profile(self, profile_id: str) -> dict[str, Any]:
        return self._client.call("ProfileService", "DeleteProfile", {"profileId": profile_id})

    def update_playback_preferences(
        self, profile_id: str, preferences: PlaybackPreferences | Mapping[str, Any]
    ) -> dict[str, Any]:
        return self._client.call(
            "ProfileService",
            "UpdatePlaybackPreferences",
            {"profileId": profile_id, "preferences": to_proto_json(preferences)},
        )

    def start_profile_tracker_oauth(
        self, profile_id: str, plugin_id: str, redirect_uri: str
    ) -> dict[str, Any]:
        return self._client.call(
            "ProfileService",
            "StartProfileTrackerOAuth",
            {"profileId": profile_id, "pluginId": plugin_id, "redirectUri": redirect_uri},
        )

    def complete_profile_tracker_oauth(
        self, profile_id: str, plugin_id: str, code: str, state: str, redirect_uri: str
    ) -> dict[str, Any]:
        return self._client.call(
            "ProfileService",
            "CompleteProfileTrackerOAuth",
            {
                "profileId": profile_id,
                "pluginId": plugin_id,
                "code": code,
                "state": state,
                "redirectUri": redirect_uri,
            },
        )

    def unlink_profile_tracker(self, profile_id: str, plugin_id: str) -> dict[str, Any]:
        return self._client.call(
            "ProfileService",
            "UnlinkProfileTracker",
            {"profileId": profile_id, "pluginId": plugin_id},
        )


class LibraryServiceClient:
    """Client methods for ``suyori.api.v1.LibraryService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

    def get_library_entry(self, profile_id: str, canonical_media_id: str) -> dict[str, Any]:
        return self._client.call(
            "LibraryService",
            "GetLibraryEntry",
            {"profileId": profile_id, "canonicalMediaId": canonical_media_id},
        )

    def list_library_entries(
        self,
        profile_id: str,
        *,
        domain: MediaDomain | str | None = None,
        statuses: Sequence[WatchStatus | str] | None = None,
        page: PageRequest | Mapping[str, Any] | None = None,
        include_media: bool = False,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"profileId": profile_id}
        if domain is not None:
            payload["domain"] = to_proto_json(domain)
        if statuses is not None:
            payload["statuses"] = [to_proto_json(s) for s in statuses]
        if page is not None:
            payload["page"] = to_proto_json(page)
        if include_media:
            payload["includeMedia"] = True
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
        update_mask: str | Sequence[str] | None = None,
        progress_count: int | None = None,
        started_at: str | datetime | None = None,
        completed_at: str | datetime | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "profileId": profile_id,
            "canonicalMediaId": canonical_media_id,
        }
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
        if update_mask is not None:
            mask_arg = update_mask if isinstance(update_mask, str) else list(update_mask)
            payload["updateMask"] = format_fieldmask_json(mask_arg)
        if progress_count is not None:
            payload["progressCount"] = progress_count
        if started_at is not None:
            payload["startedAt"] = to_proto_json(started_at)
        if completed_at is not None:
            payload["completedAt"] = to_proto_json(completed_at)
        return self._client.call("LibraryService", "UpdateLibraryEntry", payload)

    def delete_library_entry(self, profile_id: str, canonical_media_id: str) -> dict[str, Any]:
        return self._client.call(
            "LibraryService",
            "DeleteLibraryEntry",
            {"profileId": profile_id, "canonicalMediaId": canonical_media_id},
        )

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
        watched_at: str | datetime | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "profileId": profile_id,
            "canonicalMediaId": canonical_media_id,
            "canonicalEpisodeId": canonical_episode_id,
            "watched": watched,
        }
        if position_seconds is not None:
            payload["positionSeconds"] = position_seconds
        if duration_seconds is not None:
            payload["durationSeconds"] = duration_seconds
        if idempotency_key:
            payload["idempotencyKey"] = idempotency_key
        if watched_at is not None:
            payload["watchedAt"] = to_proto_json(watched_at)
        return self._client.call("LibraryService", "MarkEpisodeWatched", payload)

    def list_sync_conflicts(
        self,
        profile_id: str,
        *,
        page: PageRequest | Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"profileId": profile_id}
        if page is not None:
            payload["page"] = to_proto_json(page)
        return self._client.call("LibraryService", "ListSyncConflicts", payload)

    def resolve_sync_conflict(
        self,
        conflict_id: str,
        resolution: ConflictPolicy | str,
        profile_id: str,
    ) -> dict[str, Any]:
        if not profile_id or not profile_id.strip():
            raise ValueError("profile_id must not be empty")
        return self._client.call(
            "LibraryService",
            "ResolveSyncConflict",
            {
                "conflictId": conflict_id,
                "resolution": to_proto_json(resolution),
                "profileId": profile_id,
            },
        )

    def trigger_library_sync(
        self,
        profile_id: str,
        *,
        plugin_id: str | None = None,
        pull_remote: bool = True,
        push_local: bool = True,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "profileId": profile_id,
            "pullRemote": pull_remote,
            "pushLocal": push_local,
        }
        if plugin_id is not None:
            payload["pluginId"] = plugin_id
        return self._client.call("LibraryService", "TriggerLibrarySync", payload)


__all__ = [
    "AuthServiceClient",
    "LibraryServiceClient",
    "MediaServiceClient",
    "PlaybackServiceClient",
    "ProfileServiceClient",
    "ViewServiceClient",
    "WatchTogetherServiceClient",
]
