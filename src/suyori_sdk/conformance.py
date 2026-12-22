"""Live ConnectRPC contract conformance test harness for Suyori plugins."""

from __future__ import annotations

import ssl
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from ._transport import ConnectError, connect_unary_json, connect_unary_proto
from .contracts import (
    CONTRACT_VERSION,
    ConfigValidation,
    HealthReport,
    HealthState,
    PluginManifest,
    RateLimitBucket,
    from_proto_json,
    parse_rfc3339,
)
from .plugin import PLUGIN_SERVICE_FQN, ManifestValidationError, validate_manifest


class ConformanceError(AssertionError):
    """Raised when a plugin endpoint violates Suyori v1 ``PluginService`` invariants."""


@dataclass(slots=True)
class ConformanceReport:
    """Verified responses collected during a live plugin conformance check."""

    manifest: PluginManifest
    health: HealthReport
    config_validation: ConfigValidation
    rate_limits: list[RateLimitBucket]


def _invoke_plugin_rpc(
    base_url: str,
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
            PLUGIN_SERVICE_FQN,
            method,
            payload,
            timeout=timeout,
            ssl_context=ssl_context,
        )
    except (ConnectError, ValueError) as err:
        mode = "proto" if use_proto else "json"
        raise ConformanceError(f"{method} ({mode}) failed: {err}") from err


def assert_plugin_conformance(
    base_url: str,
    *,
    timeout: float = 10.0,
    config: Mapping[str, Any] | None = None,
    ssl_context: ssl.SSLContext | None = None,
    use_proto: bool = False,
) -> ConformanceReport:
    """Run live ConnectRPC conformance checks against a plugin's ``PluginService`` endpoint.

    Executes ``GetManifest``, ``HealthCheck``, ``ValidateConfig``, and
    ``GetRateLimitStatus`` over ConnectRPC JSON (or binary ``application/proto``
    when ``use_proto=True``) and validates every Suyori v1 contract invariant.
    """
    manifest_resp = _invoke_plugin_rpc(
        base_url, "GetManifest", {}, timeout=timeout, ssl_context=ssl_context, use_proto=use_proto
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

    health_resp = _invoke_plugin_rpc(
        base_url, "HealthCheck", {}, timeout=timeout, ssl_context=ssl_context, use_proto=use_proto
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
    validate_resp = _invoke_plugin_rpc(
        base_url,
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

    limits_resp = _invoke_plugin_rpc(
        base_url,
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

    return ConformanceReport(
        manifest=manifest,
        health=health,
        config_validation=config_validation,
        rate_limits=buckets,
    )
