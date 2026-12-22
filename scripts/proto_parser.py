"""Minimal stdlib Proto3 parser for suyori_sdk code generation."""

from __future__ import annotations

import pathlib
import re
from dataclasses import dataclass, field

SCALAR_TYPES = frozenset(
    {
        "bool",
        "bytes",
        "double",
        "fixed32",
        "fixed64",
        "float",
        "int32",
        "int64",
        "sfixed32",
        "sfixed64",
        "sint32",
        "sint64",
        "string",
        "uint32",
        "uint64",
    }
)
WELL_KNOWN_TYPES = frozenset(
    {
        "google.protobuf.FieldMask",
        "google.protobuf.Struct",
        "google.protobuf.Timestamp",
    }
)

_COMMENT_RE = re.compile(r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')|//[^\n]*|/\*[\s\S]*?\*/')
_MAP_RE = re.compile(r"^map\s*<\s*([A-Za-z0-9_.]+)\s*,\s*([A-Za-z0-9_.]+)\s*>$")
_FIELD_RE = re.compile(
    r"^(optional\s+|repeated\s+)?(map\s*<[^>]+>|[A-Za-z0-9_.]+)\s+"
    r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(\d+)(?:\s*\[[^\]]*\])?\s*;$"
)
_ENUM_VAL_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(-?\d+)(?:\s*\[[^\]]*\])?\s*;$")
_RPC_RE = re.compile(
    r"rpc\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(\s*(stream\s+)?([A-Za-z0-9_.]+)\s*\)\s*"
    r"returns\s*\(\s*(stream\s+)?([A-Za-z0-9_.]+)\s*\)\s*(?:\{[^}]*\}|;)"
)
_TOP_RE = re.compile(r"\b(enum|message|service)\s+([A-Za-z_][A-Za-z0-9_]*)\s*\{")


@dataclass(slots=True)
class RawEnum:
    package: str
    name: str
    fqn: str
    values: list[tuple[str, int]] = field(default_factory=list)


@dataclass(slots=True)
class RawField:
    number: int
    proto_name: str
    json_name: str
    type_ref: str
    repeated: bool
    optional: bool
    oneof_group: str | None
    map_key_type: str | None = None
    map_val_type: str | None = None


@dataclass(slots=True)
class RawMessage:
    package: str
    name: str
    fqn: str
    fields: list[RawField] = field(default_factory=list)


@dataclass(slots=True)
class RawRpc:
    name: str
    request_ref: str
    response_ref: str
    client_streaming: bool
    server_streaming: bool


@dataclass(slots=True)
class RawService:
    package: str
    name: str
    fqn: str
    rpcs: list[RawRpc] = field(default_factory=list)


def strip_comments(text: str) -> str:
    return _COMMENT_RE.sub(lambda m: m.group(1) if m.group(1) is not None else "", text)


def snake_to_camel(name: str) -> str:
    parts = name.split("_")
    if len(parts) == 1:
        return name
    return parts[0] + "".join(p[:1].upper() + p[1:] for p in parts[1:] if p)


def _extract_block(text: str, open_idx: int) -> tuple[str, int]:
    depth = 0
    for idx in range(open_idx, len(text)):
        if text[idx] == "{":
            depth += 1
        elif text[idx] == "}":
            depth -= 1
            if depth == 0:
                return text[open_idx + 1 : idx], idx + 1
    raise ValueError("unmatched '{' in .proto file")


def _parse_message_body(body: str, oneof_group: str | None = None) -> list[RawField]:
    fields: list[RawField] = []
    pos = 0
    while pos < len(body):
        while pos < len(body) and body[pos].isspace():
            pos += 1
        if pos >= len(body):
            break
        if body.startswith("oneof ", pos):
            header_end = body.index("{", pos)
            group_name = body[pos + 5 : header_end].strip()
            sub_body, pos = _extract_block(body, header_end)
            fields.extend(_parse_message_body(sub_body, oneof_group=group_name))
            continue
        semi = body.index(";", pos)
        stmt = " ".join(body[pos : semi + 1].split())
        pos = semi + 1
        m = _FIELD_RE.match(stmt)
        if not m:
            raise ValueError(f"unsupported proto field declaration: {stmt!r}")
        label, type_tok, name, num = (
            (m.group(1) or "").strip(),
            m.group(2).strip(),
            m.group(3).strip(),
            int(m.group(4)),
        )
        map_m = _MAP_RE.match(type_tok)
        if map_m:
            fields.append(
                RawField(
                    num, name, snake_to_camel(name), "map", False, False, None,
                    map_m.group(1), map_m.group(2),
                )
            )
        else:
            fields.append(
                RawField(
                    num, name, snake_to_camel(name), type_tok,
                    label == "repeated", label == "optional", oneof_group,
                )
            )
    return fields


def parse_proto_file(
    path: pathlib.Path,
) -> tuple[list[RawEnum], list[RawMessage], list[RawService]]:
    clean = strip_comments(path.read_text(encoding="utf-8"))
    pkg_m = re.search(r"\bpackage\s+([A-Za-z0-9_.]+)\s*;", clean)
    if not pkg_m:
        raise ValueError(f"missing package declaration in {path}")
    pkg = pkg_m.group(1)

    enums: list[RawEnum] = []
    messages: list[RawMessage] = []
    services: list[RawService] = []
    pos = 0
    while (m := _TOP_RE.search(clean, pos)) is not None:
        kind, name = m.group(1), m.group(2)
        body, pos = _extract_block(clean, m.end() - 1)
        fqn = f"{pkg}.{name}"
        if kind == "enum":
            raw_enum = RawEnum(package=pkg, name=name, fqn=fqn)
            for line in body.split(";"):
                stmt = " ".join(line.split())
                if not stmt:
                    continue
                em = _ENUM_VAL_RE.match(stmt + ";")
                if not em:
                    raise ValueError(f"unsupported enum entry in {fqn}: {stmt!r}")
                raw_enum.values.append((em.group(1), int(em.group(2))))
            enums.append(raw_enum)
        elif kind == "message":
            messages.append(RawMessage(pkg, name, fqn, _parse_message_body(body)))
        else:
            rpcs = [
                RawRpc(rm.group(1), rm.group(3), rm.group(5), bool(rm.group(2)), bool(rm.group(4)))
                for rm in _RPC_RE.finditer(body)
            ]
            services.append(RawService(pkg, name, fqn, rpcs))
    return enums, messages, services


def resolve_type(
    ref: str, current_pkg: str, enum_fqns: set[str], msg_fqns: set[str]
) -> tuple[str, str]:
    if ref in SCALAR_TYPES:
        return "scalar", ref
    if ref in WELL_KNOWN_TYPES:
        return "message", ref
    if ref.startswith("."):
        cand = ref[1:]
        if cand in enum_fqns:
            return "enum", cand
        if cand in msg_fqns:
            return "message", cand
        raise ValueError(f"unresolved absolute proto type: {ref}")
    if ref in enum_fqns:
        return "enum", ref
    if ref in msg_fqns:
        return "message", ref
    parts = current_pkg.split(".")
    for i in range(len(parts), 0, -1):
        cand = f"{'.'.join(parts[:i])}.{ref}"
        if cand in enum_fqns:
            return "enum", cand
        if cand in msg_fqns:
            return "message", cand
    raise ValueError(f"unresolved proto type {ref!r} in package {current_pkg!r}")
