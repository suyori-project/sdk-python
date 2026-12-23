"""Live ConnectRPC contract conformance test harness for Suyori plugins."""

from __future__ import annotations

import ssl
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Final

from ._transport import ConnectError, connect_unary_json, connect_unary_proto
from .contracts import (
    CONTRACT_VERSION,
    ConfigValidation,
    HealthReport,
    HealthState,
    PluginCategory,
    PluginManifest,
    RateLimitBucket,
    from_proto_json,
    parse_rfc3339,
)
from .plugin import PLUGIN_SERVICE_FQN, ManifestValidationError, validate_manifest

CATEGORY_CONFORMANCE_PROBES: Final[dict[PluginCategory, tuple[str, str]]] = {
    PluginCategory.IDENTITY: (
        "suyori.plugin.v1.IdentityPluginService",
        "GetIdentityCapabilities",
    ),
    PluginCategory.LIBRARY: (
        "suyori.plugin.v1.LibraryPluginService",
        "GetLibraryCapabilities",
    ),
    PluginCategory.METADATA: (
        "suyori.plugin.v1.MetadataPluginService",
        "GetMetadataCapabilities",
    ),
    PluginCategory.MAPPING: (
        "suyori.plugin.v1.MappingPluginService",
        "GetMappingCapabilities",
    ),
    PluginCategory.CATALOG: (
        "suyori.plugin.v1.CatalogPluginService",
        "ListCatalogDefinitions",
    ),
    PluginCategory.RECOMMENDATION: (
        "suyori.plugin.v1.RecommendationPluginService",
        "GetRecommendationCapabilities",
    ),
    PluginCategory.INDEXER: (
        "suyori.plugin.v1.IndexerPluginService",
        "GetIndexerCapabilities",
    ),
    PluginCategory.RELEASE_INTELLIGENCE: (
        "suyori.plugin.v1.ReleaseIntelligencePluginService",
        "GetReleaseIntelligenceCapabilities",
    ),
    PluginCategory.SOURCE: (
        "suyori.plugin.v1.SourcePluginService",
        "GetSourceCapabilities",
    ),
    PluginCategory.STORAGE: (
        "suyori.plugin.v1.StoragePluginService",
        "GetStorageCapabilities",
    ),
    PluginCategory.SUBTITLES: (
        "suyori.plugin.v1.SubtitlesPluginService",
        "GetSubtitleCapabilities",
    ),
    PluginCategory.PLAYBACK_ENRICHMENT: (
        "suyori.plugin.v1.PlaybackEnrichmentPluginService",
        "GetEnrichmentCapabilities",
    ),
    PluginCategory.PLAYBACK_TRANSFORM: (
        "suyori.plugin.v1.PlaybackTransformPluginService",
        "GetTransformCapabilities",
    ),
    PluginCategory.NOTIFICATIONS: (
        "suyori.plugin.v1.NotificationsPluginService",
        "GetNotificationCapabilities",
    ),
    PluginCategory.PRESENCE: (
        "suyori.plugin.v1.PresencePluginService",
        "GetPresenceCapabilities",
    ),
    PluginCategory.IMPORT_EXPORT: (
        "suyori.plugin.v1.ImportExportPluginService",
        "GetImportExportCapabilities",
    ),
}


class ConformanceError(AssertionError):
    """Raised when a plugin endpoint violates Suyori v1 plugin contract invariants."""


@dataclass(slots=True)
class ConformanceReport:
    """Verified responses collected during a live plugin conformance check."""

    manifest: PluginManifest
    health: HealthReport
    config_validation: ConfigValidation
    rate_limits: list[RateLimitBucket]
    category_probes: dict[PluginCategory, dict[str, Any]] = field(default_factory=dict)


def _invoke_rpc(
    base_url: str,
    service: str,
    method: str,
    payload: Mapping[str, Any],
    *,
    timeout: float,
    ssl_context: ssl.SSLContext | None,
    use_proto: bool = False,
) -> dict[str, Any]:
    invoker = connect_unary_proto if use_proto else connect_unary_json
    try:
        return invoker(
            base_url,
            service,
            method,
            payload,
            timeout=timeout,
            ssl_context=ssl_context,
        )
    except (ConnectError, ValueError) as err:
        mode = "proto" if use_proto else "json"
        raise ConformanceError(f"{service}/{method} ({mode}) failed: {err}") from err


def _validate_category_probe_response(
    category: PluginCategory,
    service: str,
    method: str,
    resp: Mapping[str, Any],
) -> None:
    if category is PluginCategory.CATALOG:
        catalogs = resp.get("catalogs", [])
        if not isinstance(catalogs, list):
            raise ConformanceError(f"{service}/{method} 'catalogs' must be a list")
        for idx, item in enumerate(catalogs):
            if not isinstance(item, Mapping):
                raise ConformanceError(
                    f"{service}/{method} catalogs[{idx}] must be a JSON object"
                )
        return
    capabilities = resp.get("capabilities")
    if not isinstance(capabilities, Mapping):
        raise ConformanceError(
            f"{service}/{method} returned missing or invalid 'capabilities' object"
        )


def assert_plugin_conformance(
    base_url: str,
    *,
    timeout: float = 10.0,
    config: Mapping[str, Any] | None = None,
    ssl_context: ssl.SSLContext | None = None,
    use_proto: bool = False,
) -> ConformanceReport:
    """Run live ConnectRPC conformance checks against a plugin endpoint.

    Executes ``PluginService`` lifecycle RPCs (``GetManifest``, ``HealthCheck``,
    ``ValidateConfig``, ``GetRateLimitStatus``) plus the capability/introspection
    RPC for every category declared in ``manifest.categories`` over ConnectRPC
    JSON (or binary ``application/proto`` when ``use_proto=True``).
    """
    manifest_resp = _invoke_rpc(
        base_url,
        PLUGIN_SERVICE_FQN,
        "GetManifest",
        {},
        timeout=timeout,
        ssl_context=ssl_context,
        use_proto=use_proto,
    )
    raw_manifest = manifest_resp.get("manifest")
    if not isinstance(raw_manifest, Mapping) or not raw_manifest:
        raise ConformanceError("GetManifest returned missing or empty 'manifest'")
    try:
        manifest = from_proto_json(PluginManifest, raw_manifest)
        validate_manifest(manifest)
    except (ValueError, TypeError, ManifestValidationError) as err:
        raise ConformanceError(f"GetManifest contract violation: {err}") from err
    if manifest.contract_version != CONTRACT_VERSION:
        raise ConformanceError(
            f"manifest contractVersion {manifest.contract_version!r} != expected {CONTRACT_VERSION!r}"
        )

    health_resp = _invoke_rpc(
        base_url,
        PLUGIN_SERVICE_FQN,
        "HealthCheck",
        {},
        timeout=timeout,
        ssl_context=ssl_context,
        use_proto=use_proto,
    )
    try:
        health = from_proto_json(HealthReport, health_resp)
    except (ValueError, TypeError) as err:
        raise ConformanceError(f"HealthCheck contract violation: {err}") from err

    if health.state is HealthState.UNSPECIFIED:
        raise ConformanceError("HealthCheck returned HEALTH_STATE_UNSPECIFIED")
    if not health.checked_at:
        raise ConformanceError("HealthCheck must populate checkedAt timestamp")
    try:
        parse_rfc3339(health.checked_at)
    except ValueError as err:
        raise ConformanceError(f"HealthCheck returned invalid checkedAt timestamp: {err}") from err

    validate_payload: dict[str, Any] = {}
    if config is not None:
        validate_payload["config"] = dict(config)
    validate_resp = _invoke_rpc(
        base_url,
        PLUGIN_SERVICE_FQN,
        "ValidateConfig",
        validate_payload,
        timeout=timeout,
        ssl_context=ssl_context,
        use_proto=use_proto,
    )
    raw_valid = validate_resp.get("valid", False)
    if not isinstance(raw_valid, bool):
        raise ConformanceError(
            f"ValidateConfig 'valid' must be bool, got {type(raw_valid).__name__}"
        )
    raw_errors = validate_resp.get("errors", [])
    raw_warnings = validate_resp.get("warnings", [])
    if not isinstance(raw_errors, list) or not all(isinstance(e, str) for e in raw_errors):
        raise ConformanceError("ValidateConfig 'errors' must be a list of strings")
    if not isinstance(raw_warnings, list) or not all(isinstance(w, str) for w in raw_warnings):
        raise ConformanceError("ValidateConfig 'warnings' must be a list of strings")
    if raw_errors and raw_valid:
        raise ConformanceError(
            "ValidateConfig returned valid=true while reporting non-empty errors"
        )
    config_validation = ConfigValidation(
        valid=raw_valid,
        errors=list(raw_errors),
        warnings=list(raw_warnings),
    )

    limits_resp = _invoke_rpc(
        base_url,
        PLUGIN_SERVICE_FQN,
        "GetRateLimitStatus",
        {},
        timeout=timeout,
        ssl_context=ssl_context,
        use_proto=use_proto,
    )
    raw_buckets = limits_resp.get("buckets", [])
    if not isinstance(raw_buckets, list):
        raise ConformanceError("GetRateLimitStatus 'buckets' must be a list")
    buckets: list[RateLimitBucket] = []
    for idx, raw_bucket in enumerate(raw_buckets):
        if not isinstance(raw_bucket, Mapping):
            raise ConformanceError(
                f"GetRateLimitStatus buckets[{idx}] must be a JSON object"
            )
        try:
            bucket = from_proto_json(RateLimitBucket, raw_bucket)
        except (ValueError, TypeError) as err:
            raise ConformanceError(
                f"GetRateLimitStatus buckets[{idx}] contract violation: {err}"
            ) from err
        if not bucket.bucket_name.strip():
            raise ConformanceError(
                f"GetRateLimitStatus buckets[{idx}].bucketName must not be empty"
            )
        if bucket.limit < 0 or bucket.remaining < 0:
            raise ConformanceError(
                f"GetRateLimitStatus buckets[{idx}] limit/remaining must be non-negative"
            )
        if bucket.limit > 0 and bucket.remaining > bucket.limit:
            raise ConformanceError(
                f"GetRateLimitStatus buckets[{idx}] remaining ({bucket.remaining}) > limit ({bucket.limit})"
            )
        if bucket.reset_at is not None:
            try:
                parse_rfc3339(bucket.reset_at)
            except ValueError as err:
                raise ConformanceError(
                    f"GetRateLimitStatus buckets[{idx}] invalid resetAt timestamp: {err}"
                ) from err
        buckets.append(bucket)

    category_probes: dict[PluginCategory, dict[str, Any]] = {}
    for category in manifest.categories:
        probe = CATEGORY_CONFORMANCE_PROBES.get(category)
        if probe is None:
            raise ConformanceError(
                f"unsupported plugin category in manifest: {category.value}"
            )
        service_fqn, method = probe
        probe_resp = _invoke_rpc(
            base_url,
            service_fqn,
            method,
            {},
            timeout=timeout,
            ssl_context=ssl_context,
            use_proto=use_proto,
        )
        _validate_category_probe_response(category, service_fqn, method, probe_resp)
        category_probes[category] = probe_resp

    return ConformanceReport(
        manifest=manifest,
        health=health,
        config_validation=config_validation,
        rate_limits=buckets,
        category_probes=category_probes,
    )


__all__ = [
    "CATEGORY_CONFORMANCE_PROBES",
    "ConformanceError",
    "ConformanceReport",
    "assert_plugin_conformance",
]
