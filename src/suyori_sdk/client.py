"""Typed ConnectRPC clients for Suyori Public API and read-only OpsService."""

from __future__ import annotations

import ssl
from collections.abc import Mapping
from typing import Any, Final

from ._api_clients import (
    AuthServiceClient,
    LibraryServiceClient,
    MediaServiceClient,
    PlaybackServiceClient,
    ProfileServiceClient,
    ViewServiceClient,
    WatchTogetherServiceClient,
)
from ._transport import (
    CONNECT_ERROR_HTTP_STATUS,
    HTTP_STATUS_CONNECT_ERROR,
    ConnectError,
    connect_unary_json,
    connect_unary_proto,
    normalize_base_url,
    normalize_token,
)
from .contracts import PageRequest, to_proto_json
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


class SuyoriClient:
    """Typed ConnectRPC client strictly scoped to the 7 Suyori Public API services.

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
        use_proto: bool = False,
    ) -> None:
        self.base_url = normalize_base_url(base_url)
        self._access_token = normalize_token(access_token)
        self.timeout = timeout
        self._headers = dict(headers) if headers else {}
        self._ssl_context = ssl_context
        self._use_proto = use_proto

        self.auth = AuthServiceClient(self)
        self.profile = ProfileServiceClient(self)
        self.library = LibraryServiceClient(self)
        self.media = MediaServiceClient(self)
        self.view = ViewServiceClient(self)
        self.playback = PlaybackServiceClient(self)
        self.watch_together = WatchTogetherServiceClient(self)

    def set_access_token(self, token: str | SecretStr | None) -> None:
        """Update or clear the bearer access token."""
        self._access_token = normalize_token(token)

    def call(self, service: str, method: str, payload: Any = None) -> dict[str, Any]:
        """Invoke an allowlisted ``suyori.api.v1.<service>/<method>`` endpoint."""
        if service not in PUBLIC_API_SERVICES:
            raise ConnectError(
                code="permission_denied",
                message=f"Service {service!r} is outside the Public API boundary",
                http_status=403,
            )
        invoker = connect_unary_proto if self._use_proto else connect_unary_json
        return invoker(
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


class OpsClient:
    """Strictly read-only ConnectRPC client bound solely to ``suyori.ops.v1.OpsService``.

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
        use_proto: bool = False,
    ) -> None:
        self.base_url = normalize_base_url(base_url)
        self._access_token = normalize_token(access_token)
        self.timeout = timeout
        self._headers = dict(headers) if headers else {}
        self._ssl_context = ssl_context
        self._use_proto = use_proto

    def set_access_token(self, token: str | SecretStr | None) -> None:
        """Update or clear the optional bearer token for authenticated ops endpoints."""
        self._access_token = normalize_token(token)

    def call(self, method: str, payload: Any = None) -> dict[str, Any]:
        """Invoke an allowlisted read-only ``suyori.ops.v1.OpsService/<method>`` RPC."""
        if method not in READ_ONLY_OPS_METHODS:
            raise ConnectError(
                code="permission_denied",
                message=f"Method {method!r} is not an allowlisted read-only OpsService RPC",
                http_status=403,
            )
        invoker = connect_unary_proto if self._use_proto else connect_unary_json
        return invoker(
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
        self, *, page: PageRequest | Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {}
        if page is not None:
            payload["page"] = to_proto_json(page)
        return self.call("ListAllSyncConflicts", payload)

    def get_effective_config(self) -> dict[str, Any]:
        return self.call("GetEffectiveConfig", {})

    def list_playback_traces(
        self, *, page: PageRequest | Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {}
        if page is not None:
            payload["page"] = to_proto_json(page)
        return self.call("ListPlaybackTraces", payload)

    def __repr__(self) -> str:
        token_state = "[REDACTED]" if self._access_token else None
        return f"OpsClient(base_url={self.base_url!r}, access_token={token_state!r})"


__all__ = [
    "CONNECT_ERROR_HTTP_STATUS",
    "HTTP_STATUS_CONNECT_ERROR",
    "PUBLIC_API_SERVICES",
    "READ_ONLY_OPS_METHODS",
    "AuthServiceClient",
    "ConnectError",
    "LibraryServiceClient",
    "MediaServiceClient",
    "OpsClient",
    "PlaybackServiceClient",
    "ProfileServiceClient",
    "SuyoriClient",
    "ViewServiceClient",
    "WatchTogetherServiceClient",
    "connect_unary_json",
    "connect_unary_proto",
]
