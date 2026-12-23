"""Low-level Protobuf v3 primitives and Google well-known type codecs."""

from __future__ import annotations

import base64
import math
import re
import struct
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

WIRE_VARINT = 0
WIRE_FIXED64 = 1
WIRE_LEN = 2
WIRE_FIXED32 = 5

MAX_UINT64 = (1 << 64) - 1
MIN_INT64 = -(1 << 63)
MAX_INT64 = (1 << 63) - 1
MIN_INT32 = -(1 << 31)
MAX_INT32 = (1 << 31) - 1
MAX_UINT32 = (1 << 32) - 1

_EPOCH = datetime(1970, 1, 1, tzinfo=UTC)
_RFC3339_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2})[Tt](\d{2}:\d{2}:\d{2})(?:\.(\d+))?(Z|z|[+-]\d{2}:\d{2})$"
)


class ProtoDecodeError(ValueError):
    """Raised when a binary Protobuf v3 payload is malformed or violates constraints."""


def encode_varint(value: int) -> bytes:
    if value < 0:
        value &= MAX_UINT64
    if value > MAX_UINT64:
        raise ValueError(f"varint out of uint64 range: {value}")
    out = bytearray()
    while value >= 0x80:
        out.append((value & 0x7F) | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def decode_varint(buf: bytes | memoryview, pos: int, end: int) -> tuple[int, int]:
    result = 0
    shift = 0
    while pos < end:
        byte = buf[pos]
        pos += 1
        result |= (byte & 0x7F) << shift
        if (byte & 0x80) == 0:
            if shift == 63 and byte > 1:
                raise ProtoDecodeError("varint overflow beyond 64 bits")
            return result, pos
        shift += 7
        if shift >= 70:
            raise ProtoDecodeError("varint exceeds 10 bytes")
    raise ProtoDecodeError("truncated varint")


def to_signed(val: int, bits: int) -> int:
    val &= (1 << bits) - 1
    return val - (1 << bits) if val >= (1 << (bits - 1)) else val


def zigzag_encode(val: int, bits: int) -> int:
    return ((val << 1) ^ (val >> (bits - 1))) & ((1 << bits) - 1)


def zigzag_decode(val: int) -> int:
    return (val >> 1) ^ -(val & 1)


def encode_tag(field_number: int, wire_type: int) -> bytes:
    return encode_varint((field_number << 3) | wire_type)


def encode_len_delimited(field_number: int, payload: bytes) -> bytes:
    return encode_tag(field_number, WIRE_LEN) + encode_varint(len(payload)) + payload


def skip_field(buf: bytes | memoryview, pos: int, end: int, wire_type: int) -> int:
    if wire_type == WIRE_VARINT:
        _, pos = decode_varint(buf, pos, end)
        return pos
    if wire_type == WIRE_FIXED64:
        if pos + 8 > end:
            raise ProtoDecodeError("truncated 64-bit fixed field")
        return pos + 8
    if wire_type == WIRE_LEN:
        length, pos = decode_varint(buf, pos, end)
        if pos + length > end:
            raise ProtoDecodeError("truncated length-delimited field")
        return pos + length
    if wire_type == WIRE_FIXED32:
        if pos + 4 > end:
            raise ProtoDecodeError("truncated 32-bit fixed field")
        return pos + 4
    raise ProtoDecodeError(f"unsupported Protobuf wire type: {wire_type}")


def parse_int(value: Any, name: str) -> int:
    if isinstance(value, bool):
        raise ValueError(f"expected integer for {name}, got bool")
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.strip():
        return int(value.strip(), 10)
    raise ValueError(f"expected integer for {name}, got {type(value).__name__}")


def parse_float(value: Any, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"expected float for {name}, got bool")
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        return {"NaN": math.nan, "Infinity": math.inf, "-Infinity": -math.inf}.get(
            value, float(value)
        )
    raise ValueError(f"expected float for {name}, got {type(value).__name__}")


def parse_bytes(value: Any, name: str) -> bytes:
    if isinstance(value, (bytes, bytearray)):
        return bytes(value)
    if isinstance(value, str):
        return base64.b64decode(value, validate=True)
    raise ValueError(f"expected bytes or base64 str for {name}, got {type(value).__name__}")


def encode_timestamp(value: Any) -> bytes:
    if isinstance(value, datetime):
        utc_dt = value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)
        delta = utc_dt - _EPOCH
        seconds = delta.days * 86400 + delta.seconds
        nanos = delta.microseconds * 1000
    elif isinstance(value, str):
        m = _RFC3339_RE.match(value.strip())
        if not m:
            raise ValueError(f"invalid RFC 3339 timestamp: {value!r}")
        date_s, time_s, frac, tz_s = m.groups()
        tz = "+00:00" if tz_s in ("Z", "z") else tz_s
        dt = datetime.fromisoformat(f"{date_s}T{time_s}{tz}").astimezone(UTC)
        delta = dt - _EPOCH
        seconds = delta.days * 86400 + delta.seconds
        nanos = int((frac or "0").ljust(9, "0")[:9])
    else:
        raise ValueError(f"expected RFC 3339 timestamp string or datetime, got {type(value).__name__}")
    out = bytearray()
    if seconds != 0:
        out += encode_tag(1, WIRE_VARINT) + encode_varint(seconds)
    if nanos != 0:
        out += encode_tag(2, WIRE_VARINT) + encode_varint(nanos)
    return bytes(out)


def decode_timestamp(buf: bytes | memoryview, pos: int, end: int) -> str:
    seconds = 0
    nanos = 0
    while pos < end:
        tag, pos = decode_varint(buf, pos, end)
        fnum, wtype = tag >> 3, tag & 0x7
        if fnum == 1 and wtype == WIRE_VARINT:
            raw, pos = decode_varint(buf, pos, end)
            seconds = to_signed(raw, 64)
        elif fnum == 2 and wtype == WIRE_VARINT:
            raw, pos = decode_varint(buf, pos, end)
            nanos = to_signed(raw, 32)
        else:
            pos = skip_field(buf, pos, end, wtype)
    if not (0 <= nanos < 1_000_000_000):
        raise ProtoDecodeError(f"Timestamp nanos out of range: {nanos}")
    dt = datetime.fromtimestamp(seconds, tz=UTC)
    base = dt.strftime("%Y-%m-%dT%H:%M:%S")
    return f"{base}Z" if nanos == 0 else f"{base}.{nanos:09d}".rstrip("0") + "Z"


def _fieldmask_segment_to_snake(segment: str) -> str:
    out: list[str] = []
    for ch in segment:
        if "A" <= ch <= "Z":
            out.append("_")
            out.append(ch.lower())
        else:
            out.append(ch)
    return "".join(out)


def _fieldmask_segment_to_camel(segment: str) -> str:
    out: list[str] = []
    upper_next = False
    for ch in segment:
        if ch == "_":
            upper_next = True
        elif upper_next:
            out.append(ch.upper())
            upper_next = False
        else:
            out.append(ch)
    return "".join(out)


def _fieldmask_path_to_snake(path: str) -> str:
    return ".".join(_fieldmask_segment_to_snake(seg) for seg in path.split("."))


def _fieldmask_path_to_camel(path: str) -> str:
    return ".".join(_fieldmask_segment_to_camel(seg) for seg in path.split("."))


def format_fieldmask_json(value: str | list[str] | tuple[str, ...] | Any) -> str:
    """Format a FieldMask string or sequence of paths as canonical ProtoJSON ``lowerCamelCase``."""
    if isinstance(value, str):
        raw_paths = [p.strip() for p in value.split(",") if p.strip()]
    elif isinstance(value, (list, tuple)):
        raw_paths = [str(p).strip() for p in value if str(p).strip()]
    else:
        raise ValueError(f"expected FieldMask str or sequence, got {type(value).__name__}")
    return ",".join(_fieldmask_path_to_camel(path) for path in raw_paths)


def encode_fieldmask(value: Any) -> bytes:
    if isinstance(value, str):
        paths = [p.strip() for p in value.split(",") if p.strip()]
    elif isinstance(value, (list, tuple)):
        paths = [str(p).strip() for p in value if str(p).strip()]
    else:
        raise ValueError(f"expected FieldMask str or list, got {type(value).__name__}")
    out = bytearray()
    for path in paths:
        out += encode_len_delimited(1, _fieldmask_path_to_snake(path).encode("utf-8"))
    return bytes(out)


def decode_fieldmask(buf: bytes | memoryview, pos: int, end: int) -> str:
    paths: list[str] = []
    while pos < end:
        tag, pos = decode_varint(buf, pos, end)
        fnum, wtype = tag >> 3, tag & 0x7
        if fnum == 1 and wtype == WIRE_LEN:
            length, pos = decode_varint(buf, pos, end)
            if pos + length > end:
                raise ProtoDecodeError("truncated FieldMask path")
            try:
                raw_path = bytes(buf[pos : pos + length]).decode("utf-8")
            except UnicodeDecodeError as exc:
                raise ProtoDecodeError(f"invalid UTF-8 in FieldMask path: {exc}") from exc
            paths.append(_fieldmask_path_to_camel(raw_path))
            pos += length
        else:
            pos = skip_field(buf, pos, end, wtype)
    return ",".join(paths)


def _encode_value(val: Any, depth: int) -> bytes:
    if depth <= 0:
        raise ValueError("maximum Protobuf nesting depth exceeded")
    if val is None:
        return encode_tag(1, WIRE_VARINT) + encode_varint(0)
    if isinstance(val, bool):
        return encode_tag(4, WIRE_VARINT) + encode_varint(1 if val else 0)
    if isinstance(val, (int, float)):
        return encode_tag(2, WIRE_FIXED64) + struct.pack("<d", float(val))
    if isinstance(val, str):
        return encode_len_delimited(3, val.encode("utf-8"))
    if isinstance(val, Mapping):
        return encode_len_delimited(5, encode_struct(val, depth - 1))
    if isinstance(val, (list, tuple)):
        items = bytearray()
        for item in val:
            items += encode_len_delimited(1, _encode_value(item, depth - 1))
        return encode_len_delimited(6, bytes(items))
    raise ValueError(f"unsupported google.protobuf.Value type: {type(val).__name__}")


def encode_struct(data: Mapping[str, Any], depth: int = 64) -> bytes:
    out = bytearray()
    for k, v in data.items():
        entry = encode_len_delimited(1, str(k).encode("utf-8"))
        entry += encode_len_delimited(2, _encode_value(v, depth - 1))
        out += encode_len_delimited(1, entry)
    return bytes(out)


def _decode_value(buf: bytes | memoryview, pos: int, end: int, depth: int) -> Any:
    if depth <= 0:
        raise ProtoDecodeError("maximum Protobuf nesting depth exceeded")
    result: Any = None
    while pos < end:
        tag, pos = decode_varint(buf, pos, end)
        fnum, wtype = tag >> 3, tag & 0x7
        if fnum == 1 and wtype == WIRE_VARINT:
            _, pos = decode_varint(buf, pos, end)
            result = None
        elif fnum == 2 and wtype == WIRE_FIXED64:
            if pos + 8 > end:
                raise ProtoDecodeError("truncated Struct number_value")
            (result,) = struct.unpack_from("<d", buf, pos)
            pos += 8
        elif fnum == 3 and wtype == WIRE_LEN:
            length, pos = decode_varint(buf, pos, end)
            if pos + length > end:
                raise ProtoDecodeError("truncated Struct string_value")
            result = bytes(buf[pos : pos + length]).decode("utf-8")
            pos += length
        elif fnum == 4 and wtype == WIRE_VARINT:
            raw, pos = decode_varint(buf, pos, end)
            result = bool(raw)
        elif fnum == 5 and wtype == WIRE_LEN:
            length, pos = decode_varint(buf, pos, end)
            if pos + length > end:
                raise ProtoDecodeError("truncated Struct struct_value")
            result = decode_struct(buf, pos, pos + length, depth - 1)
            pos += length
        elif fnum == 6 and wtype == WIRE_LEN:
            length, pos = decode_varint(buf, pos, end)
            if pos + length > end:
                raise ProtoDecodeError("truncated Struct list_value")
            items: list[Any] = []
            lp, le = pos, pos + length
            while lp < le:
                lt, lp = decode_varint(buf, lp, le)
                lf, lw = lt >> 3, lt & 0x7
                if lf == 1 and lw == WIRE_LEN:
                    ilen, lp = decode_varint(buf, lp, le)
                    if lp + ilen > le:
                        raise ProtoDecodeError("truncated ListValue element")
                    items.append(_decode_value(buf, lp, lp + ilen, depth - 1))
                    lp += ilen
                else:
                    lp = skip_field(buf, lp, le, lw)
            result = items
            pos += length
        else:
            pos = skip_field(buf, pos, end, wtype)
    return result


def decode_struct(buf: bytes | memoryview, pos: int, end: int, depth: int = 64) -> dict[str, Any]:
    out: dict[str, Any] = {}
    while pos < end:
        tag, pos = decode_varint(buf, pos, end)
        fnum, wtype = tag >> 3, tag & 0x7
        if fnum == 1 and wtype == WIRE_LEN:
            length, pos = decode_varint(buf, pos, end)
            if pos + length > end:
                raise ProtoDecodeError("truncated Struct map entry")
            ep, ee = pos, pos + length
            key, val = "", None
            while ep < ee:
                et, ep = decode_varint(buf, ep, ee)
                ef, ew = et >> 3, et & 0x7
                if ef == 1 and ew == WIRE_LEN:
                    klen, ep = decode_varint(buf, ep, ee)
                    if ep + klen > ee:
                        raise ProtoDecodeError("truncated Struct key")
                    key = bytes(buf[ep : ep + klen]).decode("utf-8")
                    ep += klen
                elif ef == 2 and ew == WIRE_LEN:
                    vlen, ep = decode_varint(buf, ep, ee)
                    if ep + vlen > ee:
                        raise ProtoDecodeError("truncated Struct value")
                    val = _decode_value(buf, ep, ep + vlen, depth - 1)
                    ep += vlen
                else:
                    ep = skip_field(buf, ep, ee, ew)
            out[key] = val
            pos += length
        else:
            pos = skip_field(buf, pos, end, wtype)
    return out
