"""RFC 7636 PKCE (Proof Key for Code Exchange) S256 verifier and challenge helpers."""

from __future__ import annotations

import base64
import hashlib
import re
import secrets
from dataclasses import dataclass
from typing import Literal

_PKCE_VERIFIER_RE = re.compile(r"^[A-Za-z0-9._~-]{43,128}$")


@dataclass(frozen=True, slots=True)
class PkcePair:
    """RFC 7636 PKCE verifier and S256 challenge pair."""

    code_verifier: str
    code_challenge: str
    method: Literal["S256"] = "S256"


def _base64url_nopad(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def compute_s256_challenge(code_verifier: str) -> str:
    """Compute the RFC 7636 S256 ``code_challenge`` for a validated ``code_verifier``."""
    if not isinstance(code_verifier, str) or not _PKCE_VERIFIER_RE.match(code_verifier):
        raise ValueError(
            "code_verifier must be 43..128 unreserved RFC 7636 ASCII characters"
        )
    digest = hashlib.sha256(code_verifier.encode("ascii")).digest()
    return _base64url_nopad(digest)


def generate_pkce_pair(num_bytes: int = 32) -> PkcePair:
    """Generate a cryptographically random RFC 7636 PKCE verifier and S256 challenge.

    ``num_bytes`` must be between 32 and 96 inclusive, producing a base64url
    unpadded verifier between 43 and 128 characters.
    """
    if isinstance(num_bytes, bool) or not isinstance(num_bytes, int) or not (32 <= num_bytes <= 96):
        raise ValueError("num_bytes must be an integer between 32 and 96")
    verifier = _base64url_nopad(secrets.token_bytes(num_bytes))
    challenge = compute_s256_challenge(verifier)
    return PkcePair(code_verifier=verifier, code_challenge=challenge, method="S256")
