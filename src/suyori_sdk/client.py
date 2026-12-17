"""Typed ConnectRPC JSON clients for Suyori Public API and read-only OpsService."""

from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.request
from collections.abc import Mapping, Sequence
from typing import Any, Final

from .contracts import (
    ClientCapabilities,
    ConflictPolicy,
    MediaDomain,
    PageRequest,
    WatchStatus,
    to_proto_json,
)
from .secrets import SecretStr

PUBLIC_API_SERVICES: Final[tuple[str, ...]] = (
    "AuthService",
    "ProfileService",
    "LibraryService",
    "MediaService",
    "ViewService",
    "PlaybackService",
    "WatchTogetherService",
)

READ_ONLY_OPS_METHODS: Final[tuple[str, ...]] = (
    "GetSystemOverview",
    "ListPluginStatuses",
    "GetInfrastructureStatus",
    "ListSyncStatuses",
    "ListAllSyncConflicts",
    "GetEffectiveConfig",
    "ListPlaybackTraces",
)

CONNECT_ERROR_HTTP_STATUS: Final[dict[str, int]] = {
    "canceled": 499,
    "unknown": 500,
    "invalid_argument": 400,
    "deadline_exceeded": 504,
    "not_found": 404,
    "already_exists": 409,
    "permission_denied": 403,
    "resource_exhausted": 429,
    "failed_precondition": 400,
    "aborted": 409,
    "out_of_range": 400,
    "unimplemented": 404,
    "internal": 500,
    "unavailable": 503,
    "data_loss": 500,
    "unauthenticated": 401,
}

HTTP_STATUS_CONNECT_ERROR: Final[dict[int, str]] = {
    400: "invalid_argument",
    401: "unauthenticated",
    403: "permission_denied",
    404: "unimplemented",
    408: "deadline_exceeded",
    409: "aborted",
    413: "resource_exhausted",
    415: "unimplemented",
    429: "unavailable",
    499: "canceled",
    500: "internal",
    501: "unimplemented",
    502: "unavailable",
    503: "unavailable",
    504: "unavailable",
}


class ConnectError(Exception):
    """Error raised when a ConnectRPC JSON invocation fails."""

    def __init__(
        self,
        code: str,
        message: str,
        http_status: int | None = None,
        details: Sequence[dict[str, Any]] | None = None,
    ) -> None:
        self.code = code
        self.message = message
        self.http_status = (
            http_status
            if http_status is not None
            else CONNECT_ERROR_HTTP_STATUS.get(code, 500)
        )
        self.details: list[dict[str, Any]] = list(details) if details else []
        super().__init__(f"{self.code} (HTTP {self.http_status}): {self.message}")

    def to_wire_dict(self) -> dict[str, Any]:
        """Serialize as a ConnectRPC unary JSON error body."""
        body: dict[str, Any] = {"code": self.code, "message": self.message}
        if self.details:
            body["details"] = self.details
        return body


def _normalize_base_url(base_url: str) -> str:
    stripped = base_url.strip()
    if not stripped:
        raise ValueError("base_url must not be empty")
    return stripped.rstrip("/")


def _normalize_token(token: str | SecretStr | None) -> SecretStr | None:
    if token is None:
        return None
    if isinstance(token, SecretStr):
        return token
    return SecretStr(token)


def connect_unary_json(
    base_url: str,
    service: str,
    method: str,
    payload: Any = None,
    *,
    access_token: str | SecretStr | None = None,
    timeout: float = 30.0,
    headers: Mapping[str, str] | None = None,
    ssl_context: ssl.SSLContext | None = None,
) -> dict[str, Any]:
    """Execute a ConnectRPC unary JSON POST request using the Python standard library."""
    normalized_base = _normalize_base_url(base_url)
    url = f"{normalized_base}/{service.strip('/')}/{method.strip('/')}"

    encoded_payload = to_proto_json(payload) if payload is not None else {}
    if not isinstance(encoded_payload, Mapping):
        raise TypeError("ConnectRPC unary JSON payload must serialize to a JSON object")
    body_bytes = json.dumps(encoded_payload, separators=(",", ":")).encode("utf-8")

    req_headers: dict[str, str] = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Connect-Protocol-Version": "1",
    }
    if headers:
        for k, v in headers.items():
            req_headers[str(k)] = str(v)

    token = _normalize_token(access_token)
    if token is not None and bool(token):
        req_headers["Authorization"] = f"Bearer {token.expose()}"

    request = urllib.request.Request(
        url,
        data=body_bytes,
        headers=req_headers,
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout, context=ssl_context) as resp:
            status = getattr(resp, "status", 200)
            raw_bytes = resp.read()
    except urllib.error.HTTPError as err:
        raw_err = b""
        try:
            raw_err = err.read()
        except Exception:
            raw_err = b""
        finally:
            try:
                err.close()
            except Exception:
                pass
        text = raw_err.decode("utf-8", errors="replace").strip()
        default_code = HTTP_STATUS_CONNECT_ERROR.get(err.code, "unknown")
        if text:
            try:
                parsed_err = json.loads(text)
            except json.JSONDecodeError:
                raise ConnectError(
                    code=default_code,
                    message=f"HTTP {err.code}: {text[:200]}",
                    http_status=err.code,
                ) from None
            if isinstance(parsed_err, dict):
                code = (
                    parsed_err["code"]
                    if isinstance(parsed_err.get("code"), str)
                    else default_code
                )
                message = (
                    parsed_err["message"]
                    if isinstance(parsed_err.get("message"), str)
                    else f"ConnectRPC request failed with HTTP {err.code}"
                )
                details = (
                    parsed_err["details"]
                    if isinstance(parsed_err.get("details"), list)
                    else None
                )
                raise ConnectError(
                    code=code,
                    message=message,
                    http_status=err.code,
                    details=details,
                ) from None
        raise ConnectError(
            code=default_code,
            message=f"ConnectRPC request failed with HTTP {err.code}",
            http_status=err.code,
        ) from None
    except urllib.error.URLError as err:
        raise ConnectError(
            code="unavailable",
            message=f"transport error calling {service}/{method}: {err.reason}",
            http_status=0,
        ) from None
    except TimeoutError:
        raise ConnectError(
            code="deadline_exceeded",
            message=f"request timed out calling {service}/{method}",
            http_status=504,
        ) from None

    text = raw_bytes.decode("utf-8").strip()
    if not text:
        return {}
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ConnectError(
            code="internal",
            message=f"invalid JSON returned by {service}/{method}: {exc.msg}",
            http_status=status,
        ) from None

    if not isinstance(parsed, dict):
        raise ConnectError(
            code="internal",
            message=f"expected JSON object from {service}/{method}, got {type(parsed).__name__}",
            http_status=status,
        )
    return parsed


# ---------------------------------------------------------------------------
# Public API Service Sub-Clients (suyori.api.v1.*)
# ---------------------------------------------------------------------------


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
    ) -> dict[str, Any]:
        return self._client.call(
            "AuthService",
            "BeginLogin",
            {
                "pluginId": plugin_id,
                "redirectUri": redirect_uri,
                "codeChallenge": code_challenge,
            },
        )

    def finish_login(
        self,
        plugin_id: str,
        code: str,
        state: str,
        redirect_uri: str,
        code_verifier: str,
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
        return self._client.call(
            "AuthService",
            "BeginDeviceLogin",
            {"pluginId": plugin_id},
        )

    def poll_device_login(self, plugin_id: str, device_code: str) -> dict[str, Any]:
        return self._client.call(
            "AuthService",
            "PollDeviceLogin",
            {"pluginId": plugin_id, "deviceCode": device_code},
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
        self,
        profile_id: str,
        preferences: Mapping[str, Any],
    ) -> dict[str, Any]:
        return self._client.call(
            "ProfileService",
            "UpdatePlaybackPreferences",
            {"profileId": profile_id, "preferences": to_proto_json(preferences)},
        )

    def start_profile_tracker_oauth(
        self,
        profile_id: str,
        plugin_id: str,
        redirect_uri: str,
    ) -> dict[str, Any]:
        return self._client.call(
            "ProfileService",
            "StartProfileTrackerOAuth",
            {
                "profileId": profile_id,
                "pluginId": plugin_id,
                "redirectUri": redirect_uri,
            },
        )

    def complete_profile_tracker_oauth(
        self,
        profile_id: str,
        plugin_id: str,
        code: str,
        state: str,
        redirect_uri: str,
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

    def get_library_entry(
        self,
        profile_id: str,
        canonical_media_id: str,
    ) -> dict[str, Any]:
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
        return self._client.call("LibraryService", "MarkEpisodeWatched", payload)

    def resolve_sync_conflict(
        self,
        conflict_id: str,
        resolution: ConflictPolicy | str,
    ) -> dict[str, Any]:
        return self._client.call(
            "LibraryService",
            "ResolveSyncConflict",
            {"conflictId": conflict_id, "resolution": to_proto_json(resolution)},
        )


class MediaServiceClient:
    """Client methods for ``suyori.api.v1.MediaService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

    def get_media(self, profile_id: str, canonical_media_id: str) -> dict[str, Any]:
        return self._client.call(
            "MediaService",
            "GetMedia",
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
        self,
        profile_id: str,
        placement: str,
        *,
        items_per_shelf: int | None = None,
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
            "profileId": profile_id,
            "canonicalMediaId": canonical_media_id,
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
            "profileId": profile_id,
            "canonicalMediaId": canonical_media_id,
            "positionSeconds": position_seconds,
            "durationSeconds": duration_seconds,
            "paused": paused,
            "playbackSessionId": playback_session_id,
        }
        if canonical_episode_id is not None:
            payload["canonicalEpisodeId"] = canonical_episode_id
        return self._client.call("PlaybackService", "ReportPlaybackProgress", payload)


class WatchTogetherServiceClient:
    """Client methods for ``suyori.api.v1.WatchTogetherService``."""

    def __init__(self, client: SuyoriClient) -> None:
        self._client = client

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


class SuyoriClient:
    """Typed ConnectRPC JSON client strictly scoped to the 7 Suyori Public API services.

    Covers ``suyori.api.v1.{Auth,Profile,Library,Media,View,Playback,WatchTogether}Service``
    with zero ``OpsService`` exposure.
    """

    def __init__(
        self,
        base_url: str,
        *,
        access_token: str | SecretStr | None = None,
        timeout: float = 30.0,
        headers: Mapping[str, str] | None = None,
        ssl_context: ssl.SSLContext | None = None,
    ) -> None:
        self.base_url = _normalize_base_url(base_url)
        self._access_token = _normalize_token(access_token)
        self.timeout = timeout
        self._headers = dict(headers) if headers else {}
        self._ssl_context = ssl_context

        self.auth = AuthServiceClient(self)
        self.profile = ProfileServiceClient(self)
        self.library = LibraryServiceClient(self)
        self.media = MediaServiceClient(self)
        self.view = ViewServiceClient(self)
        self.playback = PlaybackServiceClient(self)
        self.watch_together = WatchTogetherServiceClient(self)

    def set_access_token(self, token: str | SecretStr | None) -> None:
        """Update or clear the bearer access token."""
        self._access_token = _normalize_token(token)

    def call(
        self,
        service: str,
        method: str,
        payload: Any = None,
    ) -> dict[str, Any]:
        """Invoke an allowlisted ``suyori.api.v1.<service>/<method>`` ConnectRPC JSON endpoint."""
        if service not in PUBLIC_API_SERVICES:
            raise ConnectError(
                code="permission_denied",
                message=f"Service {service!r} is outside the Public API boundary",
                http_status=403,
            )
        return connect_unary_json(
            self.base_url,
            f"suyori.api.v1.{service}",
            method,
            payload or {},
            access_token=self._access_token,
            timeout=self.timeout,
            headers=self._headers,
            ssl_context=self._ssl_context,
        )

    def __repr__(self) -> str:
        token_state = "[REDACTED]" if self._access_token else None
        return f"SuyoriClient(base_url={self.base_url!r}, access_token={token_state!r})"


# ---------------------------------------------------------------------------
# Strictly Separated Read-Only OpsService Client (suyori.ops.v1.OpsService)
# ---------------------------------------------------------------------------


class OpsClient:
    """Strictly read-only ConnectRPC JSON client bound solely to ``suyori.ops.v1.OpsService``.

    Contains zero mutation RPCs and zero ``suyori.api.v1.*`` Public API endpoints.
    """

    def __init__(
        self,
        base_url: str,
        *,
        access_token: str | SecretStr | None = None,
        timeout: float = 30.0,
        headers: Mapping[str, str] | None = None,
        ssl_context: ssl.SSLContext | None = None,
    ) -> None:
        self.base_url = _normalize_base_url(base_url)
        self._access_token = _normalize_token(access_token)
        self.timeout = timeout
        self._headers = dict(headers) if headers else {}
        self._ssl_context = ssl_context

    def set_access_token(self, token: str | SecretStr | None) -> None:
        """Update or clear the optional bearer token for authenticated ops endpoints."""
        self._access_token = _normalize_token(token)

    def call(self, method: str, payload: Any = None) -> dict[str, Any]:
        """Invoke an allowlisted read-only ``suyori.ops.v1.OpsService/<method>`` RPC."""
        if method not in READ_ONLY_OPS_METHODS:
            raise ConnectError(
                code="permission_denied",
                message=f"Method {method!r} is not an allowlisted read-only OpsService RPC",
                http_status=403,
            )
        return connect_unary_json(
            self.base_url,
            "suyori.ops.v1.OpsService",
            method,
            payload or {},
            access_token=self._access_token,
            timeout=self.timeout,
            headers=self._headers,
            ssl_context=self._ssl_context,
        )

    def get_system_overview(self) -> dict[str, Any]:
        return self.call("GetSystemOverview", {})

    def list_plugin_statuses(self) -> dict[str, Any]:
        return self.call("ListPluginStatuses", {})

    def get_infrastructure_status(self) -> dict[str, Any]:
        return self.call("GetInfrastructureStatus", {})

    def list_sync_statuses(self) -> dict[str, Any]:
        return self.call("ListSyncStatuses", {})

    def list_all_sync_conflicts(
        self,
        *,
        page: PageRequest | Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {}
        if page is not None:
            payload["page"] = to_proto_json(page)
        return self.call("ListAllSyncConflicts", payload)

    def get_effective_config(self) -> dict[str, Any]:
        return self.call("GetEffectiveConfig", {})

    def list_playback_traces(
        self,
        *,
        page: PageRequest | Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {}
        if page is not None:
            payload["page"] = to_proto_json(page)
        return self.call("ListPlaybackTraces", payload)

    def __repr__(self) -> str:
        token_state = "[REDACTED]" if self._access_token else None
        return f"OpsClient(base_url={self.base_url!r}, access_token={token_state!r})"
