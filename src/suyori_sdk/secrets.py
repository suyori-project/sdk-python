"""Redacted secret wrapper and safe ``file://`` secret file loader."""

from __future__ import annotations

import hmac
import os
from pathlib import Path
from urllib.parse import unquote, urlparse
from urllib.request import url2pathname


class SecretStr:
    """Wrapper for sensitive strings that always redacts ``__repr__`` and ``__str__``."""

    __slots__ = ("_value",)
    __hash__ = None  # type: ignore[assignment]

    def __init__(self, value: str) -> None:
        if not isinstance(value, str):
            raise TypeError("SecretStr requires a str value")
        self._value = value

    def expose(self) -> str:
        """Return the underlying secret string strictly at the point of use."""
        return self._value

    def __repr__(self) -> str:
        return "SecretStr([REDACTED])"

    def __str__(self) -> str:
        return "[REDACTED]"

    def __format__(self, format_spec: str) -> str:
        return format("[REDACTED]", format_spec)

    def __bool__(self) -> bool:
        return bool(self._value)

    def __len__(self) -> int:
        return len(self._value)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, SecretStr):
            return hmac.compare_digest(self._value, other._value)
        return NotImplemented


def _resolve_secret_path(uri_or_path: str | os.PathLike[str]) -> Path:
    if isinstance(uri_or_path, os.PathLike):
        return Path(uri_or_path)
    if not isinstance(uri_or_path, str) or not uri_or_path.strip():
        raise ValueError("secret path or URI must be a non-empty string")

    if uri_or_path.startswith("file://"):
        parsed = urlparse(uri_or_path)
        if parsed.netloc not in ("", "localhost"):
            raise ValueError("file:// secret URI must reference a local path")
        local_path = url2pathname(unquote(parsed.path))
        if not local_path:
            raise ValueError("file:// secret URI resolved to an empty path")
        return Path(local_path)

    if "://" in uri_or_path:
        raise ValueError("unsupported secret URI scheme; expected local path or file:// URI")

    return Path(uri_or_path)


def read_secret_file(uri_or_path: str | os.PathLike[str]) -> SecretStr:
    """Read a UTF-8 secret from a local path or ``file://`` URI.

    Strips leading/trailing whitespace and rejects empty secret files without
    ever including secret contents in raised exceptions.
    """
    path = _resolve_secret_path(uri_or_path)
    raw = path.read_text(encoding="utf-8")
    trimmed = raw.strip()
    if not trimmed:
        raise ValueError(f"secret file is empty: {uri_or_path}")
    return SecretStr(trimmed)
