"""Public API service sub-clients for Media, View, Playback, and WatchTogether."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import TYPE_CHECKING, Any

from ._generated.api_v1 import PlaybackFailureReason
from .contracts import (
    ClientCapabilities,
    MediaDomain,
    PageRequest,
    to_proto_json,
)

if TYPE_CHECKING:
    from .client import SuyoriClient


class MediaServiceClient:
    """Client methods for ``suyori.api.v1.MediaService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

    def get_airing_schedule(
        self,
        start_at: str | datetime,
        end_at: str | datetime,
        *,
        domain: MediaDomain | str | None = None,
        profile_id: str | None = None,
        page: PageRequest | Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "startAt": to_proto_json(start_at),
            "endAt": to_proto_json(end_at),
        }
        if domain is not None:
            payload["domain"] = to_proto_json(domain)
        if profile_id is not None:
            payload["profileId"] = profile_id
        if page is not None:
            payload["page"] = to_proto_json(page)
        return self._client.call("MediaService", "GetAiringSchedule", payload)

    def get_media(
        self,
        profile_id: str,
        canonical_media_id: str,
        *,
        file_client: ClientCapabilities | Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "profileId": profile_id,
            "canonicalMediaId": canonical_media_id,
        }
        if file_client is not None:
            payload["fileClient"] = to_proto_json(file_client)
        return self._client.call("MediaService", "GetMedia", payload)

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
        self,
        profile_id: str,
        view_id: str,
        *,
        page: PageRequest | Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"profileId": profile_id, "viewId": view_id}
        if page is not None:
            payload["page"] = to_proto_json(page)
        return self._client.call("ViewService", "EvaluateSmartView", payload)


class PlaybackServiceClient:
    """Client methods for ``suyori.api.v1.PlaybackService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

    def list_playback_options(
        self,
        profile_id: str,
        canonical_media_id: str,
        client: ClientCapabilities | Mapping[str, Any],
        *,
        canonical_episode_id: str | None = None,
        bypass_discovery_cache: bool = False,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "profileId": profile_id,
            "canonicalMediaId": canonical_media_id,
            "client": to_proto_json(client),
        }
        if canonical_episode_id is not None:
            payload["canonicalEpisodeId"] = canonical_episode_id
        if bypass_discovery_cache:
            payload["bypassDiscoveryCache"] = True
        return self._client.call("PlaybackService", "ListPlaybackOptions", payload)

    def report_playback_failure(
        self,
        profile_id: str,
        playback_session_id: str,
        reason: PlaybackFailureReason | str,
        *,
        exclude_option_ids: Sequence[str] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "profileId": profile_id,
            "playbackSessionId": playback_session_id,
            "reason": to_proto_json(reason),
        }
        if exclude_option_ids is not None:
            payload["excludeOptionIds"] = list(exclude_option_ids)
        return self._client.call("PlaybackService", "ReportPlaybackFailure", payload)

    def resolve_playback(
        self,
        profile_id: str,
        canonical_media_id: str,
        client: ClientCapabilities | Mapping[str, Any],
        *,
        canonical_episode_id: str | None = None,
        preferred_option_id: str | None = None,
        exclude_option_ids: Sequence[str] | None = None,
        bypass_discovery_cache: bool = False,
        acquire_uncached: bool = False,
        acquisition_session_id: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "profileId": profile_id,
            "canonicalMediaId": canonical_media_id,
            "client": to_proto_json(client),
        }
        if canonical_episode_id is not None:
            payload["canonicalEpisodeId"] = canonical_episode_id
        if preferred_option_id is not None:
            payload["preferredOptionId"] = preferred_option_id
        if exclude_option_ids is not None:
            payload["excludeOptionIds"] = list(exclude_option_ids)
        if bypass_discovery_cache:
            payload["bypassDiscoveryCache"] = True
        if acquire_uncached:
            payload["acquireUncached"] = True
        if acquisition_session_id is not None:
            payload["acquisitionSessionId"] = acquisition_session_id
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
        idempotency_key: str = "",
        recorded_at: str | datetime | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "profileId": profile_id,
            "canonicalMediaId": canonical_media_id,
            "positionSeconds": position_seconds,
            "durationSeconds": duration_seconds,
            "paused": paused,
            "playbackSessionId": playback_session_id,
        }
        if canonical_episode_id is not None:
            payload["canonicalEpisodeId"] = canonical_episode_id
        if idempotency_key:
            payload["idempotencyKey"] = idempotency_key
        if recorded_at is not None:
            payload["recordedAt"] = to_proto_json(recorded_at)
        return self._client.call("PlaybackService", "ReportPlaybackProgress", payload)

    def fetch_subtitle(
        self,
        profile_id: str,
        source_plugin_id: str,
        track_id: str,
    ) -> dict[str, Any]:
        return self._client.call(
            "PlaybackService",
            "FetchSubtitle",
            {
                "profileId": profile_id,
                "sourcePluginId": source_plugin_id,
                "trackId": track_id,
            },
        )

    def stop_playback_session(
        self,
        profile_id: str,
        playback_session_id: str,
    ) -> dict[str, Any]:
        return self._client.call(
            "PlaybackService",
            "StopPlaybackSession",
            {
                "profileId": profile_id,
                "playbackSessionId": playback_session_id,
            },
        )


class WatchTogetherServiceClient:
    """Client methods for ``suyori.api.v1.WatchTogetherService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

    def get_server_time(self) -> dict[str, Any]:
        return self._client.call("WatchTogetherService", "GetServerTime", {})

    def create_watch_together_room(
        self,
        profile_id: str,
        canonical_media_id: str,
        *,
        canonical_episode_id: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "profileId": profile_id,
            "canonicalMediaId": canonical_media_id,
        }
        if canonical_episode_id is not None:
            payload["canonicalEpisodeId"] = canonical_episode_id
        return self._client.call("WatchTogetherService", "CreateWatchTogetherRoom", payload)

    def join_watch_together_room(self, profile_id: str, room_id: str) -> dict[str, Any]:
        return self._client.call(
            "WatchTogetherService",
            "JoinWatchTogetherRoom",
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
            "WatchTogetherService",
            "SyncWatchTogetherState",
            {
                "profileId": profile_id,
                "roomId": room_id,
                "playing": playing,
                "positionSeconds": position_seconds,
                "playbackRate": playback_rate,
                "expectedRevision": expected_revision,
            },
        )

    def leave_watch_together_room(self, profile_id: str, room_id: str) -> dict[str, Any]:
        return self._client.call(
            "WatchTogetherService",
            "LeaveWatchTogetherRoom",
            {"profileId": profile_id, "roomId": room_id},
        )


__all__ = [
    "MediaServiceClient",
    "PlaybackServiceClient",
    "ViewServiceClient",
    "WatchTogetherServiceClient",
]
