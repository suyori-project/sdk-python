"""Plugin manifest validation and builder primitives."""

from __future__ import annotations

import re
from typing import Final, Self

from .contracts import (
    CONTRACT_VERSION,
    MediaDomain,
    PluginCategory,
    PluginManifest,
)

IDENTIFIER_RE: Final[re.Pattern[str]] = re.compile(r"^[a-z][a-z0-9_-]{1,62}$")
SEMVER_RE: Final[re.Pattern[str]] = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)


class ManifestValidationError(ValueError):
    """Raised when a plugin manifest violates Suyori v1 contract invariants."""


def validate_identifier(identifier: str) -> None:
    """Validate Suyori identifier syntax ``^[a-z][a-z0-9_-]{1,62}$``."""
    if not isinstance(identifier, str) or not IDENTIFIER_RE.match(identifier):
        raise ManifestValidationError(f"id {identifier!r} must match ^[a-z][a-z0-9_-]{{1,62}}$")


def validate_semver(version: str) -> None:
    """Validate strict SemVer 2.0.0 version syntax."""
    if not isinstance(version, str) or not SEMVER_RE.match(version):
        raise ManifestValidationError(f"version {version!r} is not valid SemVer 2.0.0")


def validate_manifest(manifest: PluginManifest) -> None:
    """Validate all Suyori v1 contract invariants on a ``PluginManifest``."""
    validate_identifier(manifest.id)
    if not isinstance(manifest.name, str) or not manifest.name.strip():
        raise ManifestValidationError("name must not be empty")
    validate_semver(manifest.version)
    if manifest.contract_version != CONTRACT_VERSION:
        raise ManifestValidationError(
            f"contract_version {manifest.contract_version!r} != expected {CONTRACT_VERSION!r}"
        )
    if not isinstance(manifest.license_spdx, str) or not manifest.license_spdx.strip():
        raise ManifestValidationError("license_spdx must not be empty")
    if not manifest.categories:
        raise ManifestValidationError("at least one plugin category is required")
    for category in manifest.categories:
        if not isinstance(category, PluginCategory):
            raise ManifestValidationError(f"invalid plugin category: {category!r}")
        if category is PluginCategory.UNSPECIFIED:
            raise ManifestValidationError("PLUGIN_CATEGORY_UNSPECIFIED is not allowed")
    for domain in manifest.supported_domains:
        if not isinstance(domain, MediaDomain):
            raise ManifestValidationError(f"invalid media domain: {domain!r}")
        if domain is MediaDomain.UNSPECIFIED:
            raise ManifestValidationError("MEDIA_DOMAIN_UNSPECIFIED is not allowed")


class ManifestBuilder:
    """Validated fluent builder for ``suyori.plugin.v1.PluginManifest``."""

    def __init__(self, id: str, name: str, version: str, license_spdx: str) -> None:
        self._id = id
        self._name = name
        self._version = version
        self._license_spdx = license_spdx
        self._categories: list[PluginCategory] = []
        self._supported_domains: list[MediaDomain] = []
        self._egress_hosts_hint: list[str] = []
        self._supports_batching = False

    def category(self, category: PluginCategory) -> Self:
        if not isinstance(category, PluginCategory):
            raise ManifestValidationError(f"expected PluginCategory, got {type(category).__name__}")
        if category not in self._categories:
            self._categories.append(category)
        return self

    def domain(self, domain: MediaDomain) -> Self:
        if not isinstance(domain, MediaDomain):
            raise ManifestValidationError(f"expected MediaDomain, got {type(domain).__name__}")
        if domain not in self._supported_domains:
            self._supported_domains.append(domain)
        return self

    def egress_host(self, host: str) -> Self:
        stripped = host.strip()
        if not stripped:
            raise ManifestValidationError("egress host hint must not be empty")
        if stripped not in self._egress_hosts_hint:
            self._egress_hosts_hint.append(stripped)
        return self

    def supports_batching(self, enabled: bool = True) -> Self:
        self._supports_batching = bool(enabled)
        return self

    def build(self) -> PluginManifest:
        manifest = PluginManifest(
            id=self._id,
            name=self._name,
            version=self._version,
            contract_version=CONTRACT_VERSION,
            license_spdx=self._license_spdx,
            categories=list(self._categories),
            supported_domains=list(self._supported_domains),
            egress_hosts_hint=list(self._egress_hosts_hint),
            supports_batching=self._supports_batching,
        )
        validate_manifest(manifest)
        return manifest
