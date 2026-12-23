"""Generated Proto3 models for ``suyori.ops.v1``.

Source commit: fd0e4a07cb4e943094840082f6550bc8bb3d1f28
Do not edit by hand; regenerate via ``python3 scripts/generate.py``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from . import api_v1
from . import common_v1
from . import plugin_v1


@dataclass(slots=True)
class GetEffectiveConfigRequest:
    pass


@dataclass(slots=True)
class GetEffectiveConfigResponse:
    schema_version: str = ""
    config_sha256: str = ""
    redacted_yaml: str = ""
    loaded_at: str | None = None


@dataclass(slots=True)
class GetInfrastructureStatusRequest:
    pass


@dataclass(slots=True)
class GetInfrastructureStatusResponse:
    backends: list[InfrastructureBackendStatus] = field(default_factory=list)


@dataclass(slots=True)
class GetSystemOverviewRequest:
    pass


@dataclass(slots=True)
class GetSystemOverviewResponse:
    server_version: str = ""
    contract_version: str = ""
    ha_mode: bool = False
    overall_health: common_v1.HealthState = common_v1.HealthState.UNSPECIFIED
    plugins_total: int = 0
    plugins_degraded: int = 0
    plugins_unhealthy: int = 0
    open_sync_conflicts: int = 0
    active_playback_sessions: int = 0
    active_watch_together_rooms: int = 0
    started_at: str | None = None


@dataclass(slots=True)
class InfrastructureBackendStatus:
    subsystem: str = ""
    implementation: str = ""
    supports_ha: bool = False
    state: common_v1.HealthState = common_v1.HealthState.UNSPECIFIED
    detail: str = ""


@dataclass(slots=True)
class ListAllSyncConflictsRequest:
    page: common_v1.PageRequest | None = None


@dataclass(slots=True)
class ListAllSyncConflictsResponse:
    conflicts: list[api_v1.SyncConflict] = field(default_factory=list)
    page: common_v1.PageResponse | None = None


@dataclass(slots=True)
class ListPlaybackTracesRequest:
    page: common_v1.PageRequest | None = None


@dataclass(slots=True)
class ListPlaybackTracesResponse:
    traces: list[common_v1.FallbackTrace] = field(default_factory=list)
    page: common_v1.PageResponse | None = None


@dataclass(slots=True)
class ListPluginStatusesRequest:
    pass


@dataclass(slots=True)
class ListPluginStatusesResponse:
    plugins: list[PluginStatusRecord] = field(default_factory=list)


@dataclass(slots=True)
class ListSyncStatusesRequest:
    pass


@dataclass(slots=True)
class ListSyncStatusesResponse:
    trackers: list[SyncQueueSummary] = field(default_factory=list)


@dataclass(slots=True)
class PluginStatusRecord:
    manifest: plugin_v1.PluginManifest | None = None
    endpoint: str = ""
    health: common_v1.HealthState = common_v1.HealthState.UNSPECIFIED
    circuit_breaker: common_v1.CircuitBreakerState = common_v1.CircuitBreakerState.UNSPECIFIED
    rate_limits: list[plugin_v1.RateLimitBucket] = field(default_factory=list)
    total_requests: int = 0
    total_errors: int = 0
    last_checked_at: str | None = None
    last_error: str = ""


@dataclass(slots=True)
class SyncQueueSummary:
    plugin_id: str = ""
    pending_outbox_items: int = 0
    failed_outbox_items: int = 0
    open_conflicts: int = 0
    last_successful_sync_at: str | None = None
