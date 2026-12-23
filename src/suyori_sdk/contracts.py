"""Suyori v1 wire contract enums, dataclasses, and ProtoJSON serialization helpers."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Final

from ._generated import (
    ENUM_NAME_TO_NUMBER,
    ENUM_NUMBER_TO_NAME,
    GENERATED_CONTRACTS_COMMIT,
    MESSAGE_DESCRIPTORS,
    PROCEDURE_DESCRIPTORS,
    SERVICE_DESCRIPTORS,
    api_v1,
    common_v1,
    ops_v1,
    plugin_v1,
    relay_v1,
)
from ._generated.api_v1 import (
    LibraryEntry,
    PlaybackFailureReason,
    PlaybackPreferences,
    PlaybackResumeState,
    StreamSelectionMode,
)
from ._generated.common_v1 import (
    AnimeFormat,
    CanonicalRef,
    CircuitBreakerState,
    ClientCapabilities,
    ConflictPolicy,
    DeliveryMode,
    EpisodeKind,
    EpisodeRef,
    ExternalId,
    FallbackDecision,
    FallbackTrace,
    HardwareAccelKind,
    HdrProfile,
    HealthState,
    MediaDomain,
    PageRequest,
    PageResponse,
    RelationType,
    ReleaseStatus,
    SyncRole,
    WatchStatus,
)
from ._generated.plugin_v1 import PluginCategory, PluginManifest, RateLimitBucket
from ._serde import (
    camel_to_snake,
    format_rfc3339,
    from_proto_json,
    parse_rfc3339,
    snake_to_camel,
    to_proto_json,
    utc_now_rfc3339,
)

CONTRACT_VERSION: Final[str] = "v1"


@dataclass(slots=True)
class HealthReport:
    """Plugin health report mapping to ``suyori.plugin.v1.HealthCheckResponse``."""

    state: HealthState = HealthState.HEALTHY
    message: str = ""
    checked_at: str | None = None
    details: dict[str, str] = field(default_factory=dict)

    @classmethod
    def healthy(
        cls,
        message: str = "ok",
        details: Mapping[str, str] | None = None,
    ) -> HealthReport:
        """Construct a healthy report."""
        return cls(
            state=HealthState.HEALTHY,
            message=message,
            details=dict(details) if details else {},
        )

    @classmethod
    def degraded(
        cls,
        message: str,
        details: Mapping[str, str] | None = None,
    ) -> HealthReport:
        """Construct a degraded report."""
        return cls(
            state=HealthState.DEGRADED,
            message=message,
            details=dict(details) if details else {},
        )

    @classmethod
    def unhealthy(
        cls,
        message: str,
        details: Mapping[str, str] | None = None,
    ) -> HealthReport:
        """Construct an unhealthy report."""
        return cls(
            state=HealthState.UNHEALTHY,
            message=message,
            details=dict(details) if details else {},
        )

    def with_detail(self, key: str, value: str) -> HealthReport:
        """Attach a non-secret diagnostic key/value entry and return ``self``."""
        self.details[str(key)] = str(value)
        return self


@dataclass(slots=True)
class ConfigValidation:
    """Result of ``ValidateConfig`` mapping to ``suyori.plugin.v1.ValidateConfigResponse``."""

    valid: bool = True
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.errors:
            self.valid = False

    @classmethod
    def ok(cls, warnings: list[str] | None = None) -> ConfigValidation:
        """Return a valid configuration validation result."""
        return cls(valid=True, errors=[], warnings=list(warnings) if warnings else [])

    @classmethod
    def invalid(
        cls,
        *errors: str,
        warnings: list[str] | None = None,
    ) -> ConfigValidation:
        """Return an invalid configuration validation result."""
        return cls(
            valid=False,
            errors=list(errors),
            warnings=list(warnings) if warnings else [],
        )

    def with_error(self, error: str) -> ConfigValidation:
        """Add a validation error and mark the configuration invalid."""
        self.errors.append(error)
        self.valid = False
        return self

    def with_warning(self, warning: str) -> ConfigValidation:
        """Add a non-fatal validation warning."""
        self.warnings.append(warning)
        return self


__all__ = [
    "CONTRACT_VERSION",
    "ENUM_NAME_TO_NUMBER",
    "ENUM_NUMBER_TO_NAME",
    "GENERATED_CONTRACTS_COMMIT",
    "MESSAGE_DESCRIPTORS",
    "PROCEDURE_DESCRIPTORS",
    "SERVICE_DESCRIPTORS",
    "api_v1",
    "common_v1",
    "ops_v1",
    "plugin_v1",
    "relay_v1",
    "AnimeFormat",
    "CanonicalRef",
    "CircuitBreakerState",
    "ClientCapabilities",
    "ConfigValidation",
    "ConflictPolicy",
    "DeliveryMode",
    "EpisodeKind",
    "EpisodeRef",
    "ExternalId",
    "FallbackDecision",
    "FallbackTrace",
    "HardwareAccelKind",
    "HdrProfile",
    "HealthReport",
    "HealthState",
    "LibraryEntry",
    "MediaDomain",
    "PageRequest",
    "PageResponse",
    "PlaybackFailureReason",
    "PlaybackPreferences",
    "PlaybackResumeState",
    "PluginCategory",
    "PluginManifest",
    "RateLimitBucket",
    "RelationType",
    "ReleaseStatus",
    "StreamSelectionMode",
    "SyncRole",
    "WatchStatus",
    "camel_to_snake",
    "format_rfc3339",
    "from_proto_json",
    "parse_rfc3339",
    "snake_to_camel",
    "to_proto_json",
    "utc_now_rfc3339",
]
