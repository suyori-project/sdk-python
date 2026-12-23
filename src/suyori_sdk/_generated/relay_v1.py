"""Generated Proto3 models for ``suyori.relay.v1``.

Source commit: fd0e4a07cb4e943094840082f6550bc8bb3d1f28
Do not edit by hand; regenerate via ``python3 scripts/generate.py``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class RelayGrantKind(StrEnum):
    UNSPECIFIED = "RELAY_GRANT_KIND_UNSPECIFIED"
    STREAM = "RELAY_GRANT_KIND_STREAM"
    ASSET = "RELAY_GRANT_KIND_ASSET"


class RelayRenewalReason(StrEnum):
    UNSPECIFIED = "RELAY_RENEWAL_REASON_UNSPECIFIED"
    GRANT_EXPIRED = "RELAY_RENEWAL_REASON_GRANT_EXPIRED"
    UPSTREAM_REJECTED = "RELAY_RENEWAL_REASON_UPSTREAM_REJECTED"


class RevocationEventKind(StrEnum):
    UNSPECIFIED = "REVOCATION_EVENT_KIND_UNSPECIFIED"
    SESSION_REVOKED = "REVOCATION_EVENT_KIND_SESSION_REVOKED"
    GRANT_REVOKED = "REVOCATION_EVENT_KIND_GRANT_REVOKED"
    FULL_CLEAR = "REVOCATION_EVENT_KIND_FULL_CLEAR"
    HEARTBEAT = "REVOCATION_EVENT_KIND_HEARTBEAT"


@dataclass(slots=True)
class RelayDestinationPolicy:
    allow_private_networks: bool = False
    max_redirects: int = 0
    allow_cross_host_redirects: bool = False
    require_tls: bool = False
    upstream_timeout_ms: int = 0


@dataclass(slots=True)
class RelayGrant:
    grant_id: str = ""
    session_id: str = ""
    kind: RelayGrantKind = RelayGrantKind.UNSPECIFIED
    revision: int = 0
    upstream_url: str = ""
    upstream_headers: dict[str, str] = field(default_factory=dict)
    content_type: str | None = None
    content_length: int | None = None
    supports_byte_range: bool = False
    expires_at: str | None = None
    renewable: bool = False
    limits: RelayGrantLimits | None = None
    destination_policy: RelayDestinationPolicy | None = None


@dataclass(slots=True)
class RelayGrantLimits:
    max_concurrent_streams: int = 0
    max_response_bytes: int | None = None
    max_bytes_per_second: int | None = None


@dataclass(slots=True)
class RenewRelayGrantRequest:
    ticket: str = ""
    grant_id: str = ""
    current_revision: int = 0
    reason: RelayRenewalReason = RelayRenewalReason.UNSPECIFIED
    upstream_status_code: int | None = None
    relay_instance_id: str = ""


@dataclass(slots=True)
class RenewRelayGrantResponse:
    grant: RelayGrant | None = None


@dataclass(slots=True)
class ResolveRelayGrantRequest:
    ticket: str = ""
    expected_kind: RelayGrantKind = RelayGrantKind.UNSPECIFIED
    relay_instance_id: str = ""


@dataclass(slots=True)
class ResolveRelayGrantResponse:
    grant: RelayGrant | None = None


@dataclass(slots=True)
class RevocationEvent:
    sequence: int = 0
    kind: RevocationEventKind = RevocationEventKind.UNSPECIFIED
    session_id: str = ""
    grant_id: str = ""
    reason: str = ""
    emitted_at: str | None = None


@dataclass(slots=True)
class WatchRevocationsRequest:
    relay_instance_id: str = ""
    after_sequence: int = 0


@dataclass(slots=True)
class WatchRevocationsResponse:
    event: RevocationEvent | None = None
