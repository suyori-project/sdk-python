"""ProtoJSON serialization, deserialization, and RFC 3339 timestamp helpers."""

from __future__ import annotations

import base64
import dataclasses
import json
import re
import types
from collections.abc import Mapping
from datetime import UTC, datetime
from enum import Enum
from typing import Any, TypeVar, Union, get_args, get_origin, get_type_hints

from ._generated import ENUM_NUMBER_TO_NAME, ENUM_TYPE_TO_FQN

T = TypeVar("T")

_CAMEL_BOUNDARY_1 = re.compile(r"(.)([A-Z][a-z]+)")
_CAMEL_BOUNDARY_2 = re.compile(r"([a-z0-9])([A-Z])")


def utc_now_rfc3339() -> str:
    """Return the current UTC timestamp formatted as RFC 3339 with a ``Z`` suffix."""
    return format_rfc3339(datetime.now(UTC))


def format_rfc3339(dt: datetime) -> str:
    """Format a ``datetime`` as a UTC RFC 3339 timestamp string."""
    utc_dt = dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt.astimezone(UTC)
    return utc_dt.isoformat().replace("+00:00", "Z")


def parse_rfc3339(value: str) -> datetime:
    """Parse and validate an RFC 3339 timestamp string with timezone designator."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamp must be a non-empty RFC 3339 string")
    if "T" not in value and "t" not in value:
        raise ValueError(f"invalid RFC 3339 timestamp (missing time separator): {value!r}")
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError(f"RFC 3339 timestamp must include timezone offset or 'Z': {value!r}")
    return parsed.astimezone(UTC)


def snake_to_camel(name: str) -> str:
    """Convert a Protobuf ``snake_case`` field name to ProtoJSON ``lowerCamelCase``."""
    parts = name.split("_")
    if len(parts) == 1:
        return name
    return parts[0] + "".join(part[:1].upper() + part[1:] for part in parts[1:] if part)


def camel_to_snake(name: str) -> str:
    """Convert a ProtoJSON ``lowerCamelCase`` field name to ``snake_case``."""
    step1 = _CAMEL_BOUNDARY_1.sub(r"\1_\2", name)
    return _CAMEL_BOUNDARY_2.sub(r"\1_\2", step1).lower()


def to_proto_json(value: Any, *, omit_none: bool = True) -> Any:
    """Convert dataclasses, enums, datetimes, bytes, and containers to ProtoJSON structures."""
    if value is None:
        return None
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, datetime):
        return format_rfc3339(value)
    if isinstance(value, (bytes, bytearray)):
        return base64.b64encode(bytes(value)).decode("ascii")
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        encoded: dict[str, Any] = {}
        for f in dataclasses.fields(value):
            raw = getattr(value, f.name)
            if omit_none and raw is None:
                continue
            encoded[snake_to_camel(f.name.rstrip("_"))] = to_proto_json(raw, omit_none=omit_none)
        return encoded
    if isinstance(value, Mapping):
        return {
            str(k): to_proto_json(v, omit_none=omit_none)
            for k, v in value.items()
            if not (omit_none and v is None)
        }
    if isinstance(value, (list, tuple)):
        return [to_proto_json(item, omit_none=omit_none) for item in value]
    if isinstance(value, (str, int, float, bool)):
        return value
    raise TypeError(f"Unsupported type for ProtoJSON serialization: {type(value).__name__}")


def _unwrap_optional(annotation: Any) -> tuple[Any, bool]:
    origin = get_origin(annotation)
    if origin in (Union, types.UnionType):
        args = [arg for arg in get_args(annotation) if arg is not type(None)]
        is_optional = len(args) < len(get_args(annotation))
        if len(args) == 1:
            return args[0], is_optional
    return annotation, False


def _coerce_enum(enum_cls: type[Enum], raw: Any, field_name: str) -> Enum:
    if isinstance(raw, enum_cls):
        return raw
    if isinstance(raw, bool):
        raise ValueError(f"invalid enum value for {field_name}: {raw!r}")
    if isinstance(raw, str):
        try:
            return enum_cls(raw)
        except ValueError:
            if raw in enum_cls.__members__:
                return enum_cls[raw]
            raise ValueError(f"invalid {enum_cls.__name__} value for {field_name}: {raw!r}") from None
    if isinstance(raw, int):
        enum_fqn = ENUM_TYPE_TO_FQN.get(enum_cls)
        if enum_fqn is not None:
            num_to_name = ENUM_NUMBER_TO_NAME[enum_fqn]
            proto_name = num_to_name.get(raw)
            if proto_name is None:
                proto_name = num_to_name.get(0)
            if proto_name is None:
                raise ValueError(
                    f"unknown {enum_cls.__name__} wire number for {field_name}: {raw!r}"
                )
            return enum_cls(proto_name)
        raise ValueError(
            f"numeric coercion unsupported for unregistered enum {enum_cls.__name__} ({field_name}): {raw!r}"
        )
    raise ValueError(f"expected {enum_cls.__name__} for {field_name}, got {type(raw).__name__}")


def _coerce_value(annotation: Any, raw: Any, field_name: str) -> Any:
    target, is_optional = _unwrap_optional(annotation)
    if raw is None:
        if is_optional or target is Any:
            return None
        raise ValueError(f"field {field_name!r} cannot be null")
    if target is Any:
        return raw
    if isinstance(target, type) and issubclass(target, Enum):
        return _coerce_enum(target, raw, field_name)
    if isinstance(target, type) and dataclasses.is_dataclass(target):
        if not isinstance(raw, Mapping):
            raise ValueError(f"expected object for {field_name!r}, got {type(raw).__name__}")
        return from_proto_json(target, raw)

    origin = get_origin(target)
    if origin is list:
        (item_type,) = get_args(target) or (Any,)
        if not isinstance(raw, list):
            raise ValueError(f"expected list for {field_name!r}, got {type(raw).__name__}")
        return [_coerce_value(item_type, item, f"{field_name}[{idx}]") for idx, item in enumerate(raw)]
    if origin in (dict, Mapping):
        args = get_args(target)
        key_type = args[0] if len(args) >= 1 else str
        val_type = args[1] if len(args) >= 2 else Any
        if not isinstance(raw, Mapping):
            raise ValueError(f"expected object for {field_name!r}, got {type(raw).__name__}")
        return {
            _coerce_value(key_type, k, f"{field_name}.<key>"): _coerce_value(
                val_type, v, f"{field_name}[{k!r}]"
            )
            for k, v in raw.items()
        }
    if target is bool:
        if not isinstance(raw, bool):
            raise ValueError(f"expected bool for {field_name!r}, got {type(raw).__name__}")
        return raw
    if target is int:
        if isinstance(raw, bool):
            raise ValueError(f"expected int for {field_name!r}, got bool")
        if isinstance(raw, int):
            return raw
        if isinstance(raw, str) and raw.strip():
            try:
                return int(raw.strip(), 10)
            except ValueError as exc:
                raise ValueError(f"invalid integer string for {field_name!r}: {raw!r}") from exc
        raise ValueError(f"expected int for {field_name!r}, got {type(raw).__name__}")
    if target is float:
        if isinstance(raw, bool):
            raise ValueError(f"expected float for {field_name!r}, got bool")
        if isinstance(raw, (int, float)):
            return float(raw)
        if isinstance(raw, str):
            try:
                return float(raw)
            except ValueError as exc:
                raise ValueError(f"invalid float string for {field_name!r}: {raw!r}") from exc
        raise ValueError(f"expected float for {field_name!r}, got {type(raw).__name__}")
    if target is str:
        if not isinstance(raw, str):
            raise ValueError(f"expected str for {field_name!r}, got {type(raw).__name__}")
        return raw
    if target is bytes:
        if isinstance(raw, (bytes, bytearray)):
            return bytes(raw)
        if isinstance(raw, str):
            try:
                return base64.b64decode(raw, validate=True)
            except Exception as exc:
                raise ValueError(f"invalid base64 bytes for {field_name!r}") from exc
        raise ValueError(f"expected base64 str for {field_name!r}, got {type(raw).__name__}")
    if target is datetime:
        if isinstance(raw, datetime):
            return raw
        if isinstance(raw, str):
            return parse_rfc3339(raw)
        raise ValueError(f"expected RFC 3339 timestamp string for {field_name!r}")
    return raw


def from_proto_json(cls: type[T], data: Mapping[str, Any] | str | bytes) -> T:
    """Deserialize a ProtoJSON mapping (or JSON string/bytes) into dataclass ``cls``."""
    if not dataclasses.is_dataclass(cls) or not isinstance(cls, type):
        raise TypeError(f"from_proto_json target must be a dataclass type, got {cls!r}")
    parsed = json.loads(data) if isinstance(data, (str, bytes, bytearray)) else data
    if not isinstance(parsed, Mapping):
        raise ValueError(f"expected JSON object for {cls.__name__}, got {type(parsed).__name__}")

    hints = get_type_hints(cls)
    kwargs: dict[str, Any] = {}
    for f in dataclasses.fields(cls):
        proto_name = f.name.rstrip("_")
        camel_key = snake_to_camel(proto_name)
        if camel_key in parsed:
            raw_val, present = parsed[camel_key], True
        elif proto_name in parsed:
            raw_val, present = parsed[proto_name], True
        else:
            raw_val, present = None, False
        if not present:
            if f.default is dataclasses.MISSING and f.default_factory is dataclasses.MISSING:
                raise ValueError(f"missing required field {camel_key!r} for {cls.__name__}")
            continue
        field_type = hints.get(f.name, Any)
        if raw_val is None and (
            f.default is not dataclasses.MISSING or f.default_factory is not dataclasses.MISSING
        ):
            _, is_opt = _unwrap_optional(field_type)
            if not is_opt:
                continue
        kwargs[f.name] = _coerce_value(field_type, raw_val, f"{cls.__name__}.{f.name}")
    return cls(**kwargs)
