"""Zero-dependency stdlib Protobuf v3 binary wire codec for Suyori v1 contracts."""

from __future__ import annotations

import base64
import dataclasses
import math
import struct
from collections.abc import Mapping
from enum import Enum
from typing import Any

from ._generated.descriptors import (
    ENUM_NAME_TO_NUMBER,
    ENUM_NUMBER_TO_NAME,
    MESSAGE_DESCRIPTORS,
    FieldDescriptor,
)
from ._proto_well_known import (
    MAX_INT32,
    MAX_INT64,
    MAX_UINT32,
    MAX_UINT64,
    MIN_INT32,
    MIN_INT64,
    WIRE_FIXED32,
    WIRE_FIXED64,
    WIRE_LEN,
    WIRE_VARINT,
    ProtoDecodeError,
    decode_fieldmask,
    decode_struct,
    decode_timestamp,
    decode_varint,
    encode_fieldmask,
    encode_len_delimited,
    encode_struct,
    encode_tag,
    encode_timestamp,
    encode_varint,
    parse_bytes,
    parse_float,
    parse_int,
    skip_field,
    to_signed,
    zigzag_decode,
    zigzag_encode,
)

_VARINT_TYPES = frozenset({"bool", "int32", "int64", "uint32", "uint64", "sint32", "sint64"})
_FIXED64_TYPES = frozenset({"double", "fixed64", "sfixed64"})
_FIXED32_TYPES = frozenset({"float", "fixed32", "sfixed32"})
_PACKABLE_SCALARS = _VARINT_TYPES | _FIXED64_TYPES | _FIXED32_TYPES


def _coerce_enum_number(enum_fqn: str, raw: Any, field_name: str) -> int:
    name_to_num = ENUM_NAME_TO_NUMBER[enum_fqn]
    if isinstance(raw, Enum):
        raw = raw.value
    if isinstance(raw, bool):
        raise ValueError(f"invalid enum value for {field_name}: {raw!r}")
    if isinstance(raw, str):
        if raw in name_to_num:
            return name_to_num[raw]
        raise ValueError(f"unknown enum value {raw!r} for {enum_fqn} ({field_name})")
    if isinstance(raw, int):
        if MIN_INT32 <= raw <= MAX_INT32:
            return raw
        raise ValueError(f"enum number out of int32 range {raw!r} for {enum_fqn} ({field_name})")
    raise ValueError(f"invalid enum type for {field_name}: {type(raw).__name__}")


def _decode_enum_number(enum_fqn: str, raw: int) -> str | int:
    num = to_signed(raw, 32)
    return ENUM_NUMBER_TO_NAME[enum_fqn].get(num, num)


def _default_map_value(kind: str, type_name: str) -> Any:
    if kind == "enum":
        return ENUM_NUMBER_TO_NAME[type_name].get(0, 0)
    if kind == "message":
        return {}
    if type_name in ("string", "bytes"):
        return ""
    if type_name == "bool":
        return False
    if type_name in ("float", "double"):
        return 0.0
    if type_name in ("int64", "uint64", "sint64", "fixed64", "sfixed64"):
        return "0"
    return 0


def _encode_scalar(fnum: int, stype: str, val: Any, name: str, *, emit_default: bool) -> bytes:
    if stype == "string":
        if not isinstance(val, str):
            raise ValueError(f"expected str for {name}, got {type(val).__name__}")
        return b"" if (not val and not emit_default) else encode_len_delimited(fnum, val.encode("utf-8"))
    if stype == "bytes":
        raw = parse_bytes(val, name)
        return b"" if (not raw and not emit_default) else encode_len_delimited(fnum, raw)
    if stype == "bool":
        if not isinstance(val, bool):
            raise ValueError(f"expected bool for {name}, got {type(val).__name__}")
        return b"" if (not val and not emit_default) else encode_tag(fnum, WIRE_VARINT) + encode_varint(1 if val else 0)
    if stype == "float":
        fv = parse_float(val, name)
        if fv == 0.0 and not math.copysign(1.0, fv) < 0 and not emit_default:
            return b""
        return encode_tag(fnum, WIRE_FIXED32) + struct.pack("<f", fv)
    if stype == "double":
        fv = parse_float(val, name)
        if fv == 0.0 and not math.copysign(1.0, fv) < 0 and not emit_default:
            return b""
        return encode_tag(fnum, WIRE_FIXED64) + struct.pack("<d", fv)
    iv = parse_int(val, name)
    if iv == 0 and not emit_default:
        return b""
    bounds = {
        "int32": (MIN_INT32, MAX_INT32), "uint32": (0, MAX_UINT32),
        "int64": (MIN_INT64, MAX_INT64), "uint64": (0, MAX_UINT64),
    }
    if stype in bounds and not (bounds[stype][0] <= iv <= bounds[stype][1]):
        raise ValueError(f"{stype} out of range for {name}: {iv}")
    if stype == "sint32":
        return encode_tag(fnum, WIRE_VARINT) + encode_varint(zigzag_encode(iv, 32))
    if stype == "sint64":
        return encode_tag(fnum, WIRE_VARINT) + encode_varint(zigzag_encode(iv, 64))
    if stype == "fixed32":
        return encode_tag(fnum, WIRE_FIXED32) + struct.pack("<I", iv & MAX_UINT32)
    if stype == "sfixed32":
        return encode_tag(fnum, WIRE_FIXED32) + struct.pack("<i", iv)
    if stype == "fixed64":
        return encode_tag(fnum, WIRE_FIXED64) + struct.pack("<Q", iv & MAX_UINT64)
    if stype == "sfixed64":
        return encode_tag(fnum, WIRE_FIXED64) + struct.pack("<q", iv)
    return encode_tag(fnum, WIRE_VARINT) + encode_varint(iv)


def _decode_scalar(stype: str, wtype: int, buf: bytes | memoryview, pos: int, end: int) -> tuple[Any, int]:
    if stype == "string":
        if wtype != WIRE_LEN:
            raise ProtoDecodeError(f"expected wire type 2 for string, got {wtype}")
        length, pos = decode_varint(buf, pos, end)
        if pos + length > end:
            raise ProtoDecodeError("truncated string")
        try:
            return bytes(buf[pos : pos + length]).decode("utf-8"), pos + length
        except UnicodeDecodeError as exc:
            raise ProtoDecodeError(f"invalid UTF-8 in string field: {exc}") from exc
    if stype == "bytes":
        if wtype != WIRE_LEN:
            raise ProtoDecodeError(f"expected wire type 2 for bytes, got {wtype}")
        length, pos = decode_varint(buf, pos, end)
        if pos + length > end:
            raise ProtoDecodeError("truncated bytes")
        return base64.b64encode(bytes(buf[pos : pos + length])).decode("ascii"), pos + length
    if stype in _FIXED32_TYPES:
        if wtype != WIRE_FIXED32 or pos + 4 > end:
            raise ProtoDecodeError(f"invalid/truncated fixed32 for {stype}")
        fmt = "<f" if stype == "float" else ("<I" if stype == "fixed32" else "<i")
        return struct.unpack_from(fmt, buf, pos)[0], pos + 4
    if stype in _FIXED64_TYPES:
        if wtype != WIRE_FIXED64 or pos + 8 > end:
            raise ProtoDecodeError(f"invalid/truncated fixed64 for {stype}")
        fmt = "<d" if stype == "double" else ("<Q" if stype == "fixed64" else "<q")
        val = struct.unpack_from(fmt, buf, pos)[0]
        return (str(val) if stype == "fixed64" else val), pos + 8
    if wtype != WIRE_VARINT:
        raise ProtoDecodeError(f"expected varint for {stype}, got wire type {wtype}")
    raw, pos = decode_varint(buf, pos, end)
    if stype == "bool":
        return bool(raw), pos
    if stype == "int32":
        return to_signed(raw, 32), pos
    if stype == "uint32":
        return raw & MAX_UINT32, pos
    if stype == "int64":
        return str(to_signed(raw, 64)), pos
    if stype == "uint64":
        return str(raw & MAX_UINT64), pos
    if stype == "sint32":
        return zigzag_decode(raw & MAX_UINT32), pos
    if stype == "sint64":
        return str(zigzag_decode(raw)), pos
    return raw, pos


def _encode_field(fd: FieldDescriptor, val: Any, depth: int) -> bytes:
    if fd.kind == "map":
        if not isinstance(val, Mapping):
            raise ValueError(f"expected mapping for map field {fd.proto_name}")
        assert fd.map_key_type is not None and fd.map_val_kind is not None and fd.map_val_type is not None
        out = bytearray()
        for k, v in val.items():
            entry = _encode_scalar(1, fd.map_key_type, k, f"{fd.proto_name}.key", emit_default=False)
            if fd.map_val_kind == "scalar":
                entry += _encode_scalar(2, fd.map_val_type, v, f"{fd.proto_name}.value", emit_default=False)
            elif fd.map_val_kind == "enum":
                num = _coerce_enum_number(fd.map_val_type, v, f"{fd.proto_name}.value")
                if num != 0:
                    entry += encode_tag(2, WIRE_VARINT) + encode_varint(num)
            else:
                entry += encode_len_delimited(2, encode_proto_message(fd.map_val_type, v, max_depth=depth - 1))
            out += encode_len_delimited(fd.number, entry)
        return bytes(out)

    emit_default = fd.optional or (fd.oneof_group is not None)
    if fd.repeated:
        if not isinstance(val, (list, tuple)):
            raise ValueError(f"expected list for repeated field {fd.proto_name}")
        out = bytearray()
        for item in val:
            if fd.kind == "scalar":
                out += _encode_scalar(fd.number, fd.type_name, item, fd.proto_name, emit_default=True)
            elif fd.kind == "enum":
                out += encode_tag(fd.number, WIRE_VARINT) + encode_varint(
                    _coerce_enum_number(fd.type_name, item, fd.proto_name)
                )
            else:
                out += encode_len_delimited(
                    fd.number, encode_proto_message(fd.type_name, item, max_depth=depth - 1)
                )
        return bytes(out)

    if fd.kind == "scalar":
        return _encode_scalar(fd.number, fd.type_name, val, fd.proto_name, emit_default=emit_default)
    if fd.kind == "enum":
        num = _coerce_enum_number(fd.type_name, val, fd.proto_name)
        return b"" if (num == 0 and not emit_default) else encode_tag(fd.number, WIRE_VARINT) + encode_varint(num)
    return encode_len_delimited(fd.number, encode_proto_message(fd.type_name, val, max_depth=depth - 1))


def encode_proto_message(message_fqn: str, data: Mapping[str, Any] | Any, *, max_depth: int = 64) -> bytes:
    """Encode a ProtoJSON dict or dataclass into binary Protobuf v3 wire bytes."""
    if max_depth <= 0:
        raise ValueError("maximum Protobuf nesting depth exceeded")
    if dataclasses.is_dataclass(data) and not isinstance(data, type):
        from ._serde import to_proto_json
        data = to_proto_json(data)
    if message_fqn == "google.protobuf.Timestamp":
        return encode_timestamp(data)
    if message_fqn == "google.protobuf.Struct":
        if not isinstance(data, Mapping):
            raise ValueError("google.protobuf.Struct expects a mapping")
        return encode_struct(data, max_depth)
    if message_fqn == "google.protobuf.FieldMask":
        return encode_fieldmask(data)
    fields = MESSAGE_DESCRIPTORS.get(message_fqn)
    if fields is None:
        raise KeyError(f"unknown Protobuf message type: {message_fqn}")
    if not isinstance(data, Mapping):
        raise ValueError(f"expected mapping for {message_fqn}, got {type(data).__name__}")
    out = bytearray()
    for fd in fields:
        if fd.json_name in data:
            val = data[fd.json_name]
        elif fd.proto_name in data:
            val = data[fd.proto_name]
        else:
            continue
        if val is not None:
            out += _encode_field(fd, val, max_depth)
    return bytes(out)


def _decode_field_value(
    fd: FieldDescriptor, wtype: int, buf: bytes | memoryview, pos: int, end: int,
    result: dict[str, Any], depth: int,
) -> int:
    if fd.kind == "map":
        if wtype != WIRE_LEN:
            raise ProtoDecodeError(f"expected wire type 2 for map {fd.proto_name}")
        length, pos = decode_varint(buf, pos, end)
        if pos + length > end:
            raise ProtoDecodeError(f"truncated map entry for {fd.proto_name}")
        assert fd.map_key_type is not None and fd.map_val_kind is not None and fd.map_val_type is not None
        ep, ee = pos, pos + length
        key: Any = ""
        val: Any = _default_map_value(fd.map_val_kind, fd.map_val_type)
        while ep < ee:
            et, ep = decode_varint(buf, ep, ee)
            ef, ew = et >> 3, et & 0x7
            if ef == 1:
                key, ep = _decode_scalar(fd.map_key_type, ew, buf, ep, ee)
            elif ef == 2:
                if fd.map_val_kind == "scalar":
                    val, ep = _decode_scalar(fd.map_val_type, ew, buf, ep, ee)
                elif fd.map_val_kind == "enum":
                    if ew != WIRE_VARINT:
                        raise ProtoDecodeError(f"expected varint for map enum value {fd.proto_name}")
                    raw, ep = decode_varint(buf, ep, ee)
                    val = _decode_enum_number(fd.map_val_type, raw)
                else:
                    if ew != WIRE_LEN:
                        raise ProtoDecodeError(f"expected length-delimited map message {fd.proto_name}")
                    vlen, ep = decode_varint(buf, ep, ee)
                    if ep + vlen > ee:
                        raise ProtoDecodeError("truncated map value message")
                    val = _decode_message_slice(fd.map_val_type, buf, ep, ep + vlen, depth - 1)
                    ep += vlen
            else:
                ep = skip_field(buf, ep, ee, ew)
        result.setdefault(fd.json_name, {})[key] = val
        return pos + length

    if fd.repeated and wtype == WIRE_LEN and (
        fd.kind == "enum" or (fd.kind == "scalar" and fd.type_name in _PACKABLE_SCALARS)
    ):
        length, pos = decode_varint(buf, pos, end)
        if pos + length > end:
            raise ProtoDecodeError(f"truncated packed repeated field {fd.proto_name}")
        pp, pe = pos, pos + length
        items = result.setdefault(fd.json_name, [])
        while pp < pe:
            if fd.kind == "enum":
                raw, pp = decode_varint(buf, pp, pe)
                items.append(_decode_enum_number(fd.type_name, raw))
            else:
                pw = WIRE_FIXED32 if fd.type_name in _FIXED32_TYPES else (
                    WIRE_FIXED64 if fd.type_name in _FIXED64_TYPES else WIRE_VARINT
                )
                item, pp = _decode_scalar(fd.type_name, pw, buf, pp, pe)
                items.append(item)
        return pos + length

    if fd.kind == "scalar":
        val, pos = _decode_scalar(fd.type_name, wtype, buf, pos, end)
    elif fd.kind == "enum":
        if wtype != WIRE_VARINT:
            raise ProtoDecodeError(f"expected varint for enum {fd.proto_name}")
        raw, pos = decode_varint(buf, pos, end)
        val = _decode_enum_number(fd.type_name, raw)
    else:
        if wtype != WIRE_LEN:
            raise ProtoDecodeError(f"expected length-delimited message for {fd.proto_name}")
        length, pos = decode_varint(buf, pos, end)
        if pos + length > end:
            raise ProtoDecodeError(f"truncated nested message for {fd.proto_name}")
        val = _decode_message_slice(fd.type_name, buf, pos, pos + length, depth - 1)
        pos += length

    if fd.repeated:
        result.setdefault(fd.json_name, []).append(val)
    else:
        result[fd.json_name] = val
    return pos


def _decode_message_slice(
    message_fqn: str, buf: bytes | memoryview, pos: int, end: int, depth: int
) -> Any:
    if depth <= 0:
        raise ProtoDecodeError("maximum Protobuf nesting depth exceeded")
    if message_fqn == "google.protobuf.Timestamp":
        return decode_timestamp(buf, pos, end)
    if message_fqn == "google.protobuf.Struct":
        return decode_struct(buf, pos, end, depth)
    if message_fqn == "google.protobuf.FieldMask":
        return decode_fieldmask(buf, pos, end)
    fields = MESSAGE_DESCRIPTORS.get(message_fqn)
    if fields is None:
        raise KeyError(f"unknown Protobuf message type: {message_fqn}")
    by_num = {fd.number: fd for fd in fields}
    result: dict[str, Any] = {}
    while pos < end:
        tag, pos = decode_varint(buf, pos, end)
        fnum, wtype = tag >> 3, tag & 0x7
        if fnum == 0:
            raise ProtoDecodeError("invalid Protobuf field number 0")
        fd = by_num.get(fnum)
        if fd is None:
            pos = skip_field(buf, pos, end, wtype)
            continue
        pos = _decode_field_value(fd, wtype, buf, pos, end, result, depth)
    return result


def decode_proto_message(message_fqn: str, raw: bytes, *, max_depth: int = 64) -> dict[str, Any]:
    """Decode binary Protobuf v3 wire bytes into a canonical ProtoJSON dict."""
    view = memoryview(raw)
    decoded = _decode_message_slice(message_fqn, view, 0, len(view), max_depth)
    if not isinstance(decoded, dict):
        raise ProtoDecodeError(f"{message_fqn} did not decode to an object")
    return decoded


__all__ = ["ProtoDecodeError", "decode_proto_message", "encode_proto_message"]
