"""Minimal stdlib Proto3 parser for suyori_sdk code generation."""

from __future__ import annotations

import pathlib
import re
from dataclasses import dataclass, field

SCALAR_TYPES = frozenset({
    "bool", "bytes", "double", "fixed32", "fixed64", "float", "int32", "int64",
    "sfixed32", "sfixed64", "sint32", "sint64", "string", "uint32", "uint64",
})
WELL_KNOWN_TYPES = frozenset({
    "google.protobuf.FieldMask",
    "google.protobuf.Struct",
    "google.protobuf.Timestamp",
})

_COMMENT_RE = re.compile(r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')|//[^\n]*|/\*[\s\S]*?\*/')
_MAP_RE = re.compile(r"^map\s*<\s*([A-Za-z0-9_.]+)\s*,\s*([A-Za-z0-9_.]+)\s*>$")
_FIELD_HEAD_RE = re.compile(
    r"^(optional\s+|repeated\s+)?(map\s*<[^>]+>|[A-Za-z0-9_.]+)\s+"
    r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(\d+)$"
)
_ENUM_HEAD_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(-?\d+)$")
_JSON_NAME_OPT_RE = re.compile(r'(?<![.(])\bjson_name\s*=\s*"((?:\\.|[^"\\])*)"')
_RPC_HEAD_RE = re.compile(
    r"rpc\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(\s*(stream\s+)?([A-Za-z0-9_.]+)\s*\)\s*"
    r"returns\s*\(\s*(stream\s+)?([A-Za-z0-9_.]+)\s*\)"
)
_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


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
    return name if len(parts) == 1 else parts[0] + "".join(p[:1].upper() + p[1:] for p in parts[1:] if p)


def _skip_string(text: str, pos: int) -> int:
    quote, pos, n = text[pos], pos + 1, len(text)
    while pos < n:
        ch = text[pos]
        if ch == "\\":
            pos += 2
            continue
        if ch == quote:
            return pos + 1
        pos += 1
    raise ValueError("unterminated string literal in .proto file")


def _skip_ws_and_semis(text: str, pos: int) -> int:
    n = len(text)
    while pos < n and (text[pos].isspace() or text[pos] == ";"):
        pos += 1
    return pos


def _starts_keyword(text: str, pos: int, kw: str) -> bool:
    if not text.startswith(kw, pos):
        return False
    end = pos + len(kw)
    return end >= len(text) or not (text[end].isalnum() or text[end] == "_")


def _extract_block(text: str, open_idx: int) -> tuple[str, int]:
    depth, pos, n = 0, open_idx, len(text)
    while pos < n:
        ch = text[pos]
        if ch in ('"', "'"):
            pos = _skip_string(text, pos)
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[open_idx + 1 : pos], pos + 1
        pos += 1
    raise ValueError("unmatched '{' in .proto file")


def _find_stmt_end(text: str, start: int) -> int:
    pos, braces, brackets, n = start, 0, 0, len(text)
    while pos < n:
        ch = text[pos]
        if ch in ('"', "'"):
            pos = _skip_string(text, pos)
            continue
        if ch == "{":
            braces += 1
        elif ch == "}":
            braces -= 1
        elif ch == "[":
            brackets += 1
        elif ch == "]":
            brackets -= 1
        elif ch == ";" and braces == 0 and brackets == 0:
            return pos
        if braces < 0 or brackets < 0:
            raise ValueError(f"unmatched {ch!r} in .proto statement")
        pos += 1
    raise ValueError("unterminated statement (missing ';') in .proto file")


def _split_trailing_options(stmt_no_semi: str) -> tuple[str, str | None]:
    text = stmt_no_semi.strip()
    if not text.endswith("]"):
        return text, None
    pos, brackets, braces, opt_start, n = 0, 0, 0, -1, len(text)
    while pos < n:
        ch = text[pos]
        if ch in ('"', "'"):
            pos = _skip_string(text, pos)
            continue
        if ch == "{":
            braces += 1
        elif ch == "}":
            braces -= 1
        elif ch == "[" and braces == 0:
            if brackets == 0:
                opt_start = pos
            brackets += 1
        elif ch == "]" and braces == 0:
            brackets -= 1
            if brackets == 0 and pos == n - 1 and opt_start != -1:
                return text[:opt_start].strip(), text[opt_start + 1 : pos].strip()
        pos += 1
    raise ValueError(f"unmatched '[' in proto options: {stmt_no_semi!r}")


def _extract_named_block(text: str, pos: int, kw: str) -> tuple[str, str, int]:
    brace = text.find("{", pos + len(kw))
    if brace == -1:
        raise ValueError(f"missing '{{' after {kw!r} declaration")
    name = text[pos + len(kw) : brace].strip()
    if not _IDENT_RE.match(name):
        raise ValueError(f"invalid {kw} identifier: {name!r}")
    body, next_pos = _extract_block(text, brace)
    return name, body, next_pos


def _parse_enum_body(pkg: str, py_name: str, fqn: str, body: str) -> RawEnum:
    raw_enum = RawEnum(package=pkg, name=py_name, fqn=fqn)
    pos, n = 0, len(body)
    while (pos := _skip_ws_and_semis(body, pos)) < n:
        if _starts_keyword(body, pos, "option") or _starts_keyword(body, pos, "reserved"):
            pos = _find_stmt_end(body, pos) + 1
            continue
        semi = _find_stmt_end(body, pos)
        raw_stmt, pos = body[pos:semi], semi + 1
        head, _opts = _split_trailing_options(raw_stmt)
        em = _ENUM_HEAD_RE.match(" ".join(head.split()))
        if not em:
            raise ValueError(f"unsupported enum entry in {fqn}: {raw_stmt.strip()!r}")
        raw_enum.values.append((em.group(1), int(em.group(2))))
    return raw_enum


def _parse_message_body(
    pkg: str,
    parent_py_name: str,
    parent_fqn: str,
    body: str,
    nested_enums: list[RawEnum],
    nested_messages: list[RawMessage],
    oneof_group: str | None = None,
) -> list[RawField]:
    fields: list[RawField] = []
    pos, n = 0, len(body)
    while (pos := _skip_ws_and_semis(body, pos)) < n:
        if _starts_keyword(body, pos, "option") or _starts_keyword(body, pos, "reserved"):
            pos = _find_stmt_end(body, pos) + 1
            continue
        if _starts_keyword(body, pos, "oneof"):
            group_name, sub_body, pos = _extract_named_block(body, pos, "oneof")
            fields.extend(
                _parse_message_body(
                    pkg, parent_py_name, parent_fqn, sub_body,
                    nested_enums, nested_messages, oneof_group=group_name,
                )
            )
            continue
        if oneof_group is None and _starts_keyword(body, pos, "enum"):
            child_name, sub_body, pos = _extract_named_block(body, pos, "enum")
            nested_enums.append(
                _parse_enum_body(pkg, f"{parent_py_name}_{child_name}", f"{parent_fqn}.{child_name}", sub_body)
            )
            continue
        if oneof_group is None and _starts_keyword(body, pos, "message"):
            child_name, sub_body, pos = _extract_named_block(body, pos, "message")
            child_py, child_fqn = f"{parent_py_name}_{child_name}", f"{parent_fqn}.{child_name}"
            child_fields = _parse_message_body(
                pkg, child_py, child_fqn, sub_body, nested_enums, nested_messages
            )
            nested_messages.append(RawMessage(pkg, child_py, child_fqn, child_fields))
            continue

        semi = _find_stmt_end(body, pos)
        raw_stmt, pos = body[pos:semi], semi + 1
        head, opts = _split_trailing_options(raw_stmt)
        m = _FIELD_HEAD_RE.match(" ".join(head.split()))
        if not m:
            raise ValueError(f"unsupported proto field declaration: {raw_stmt.strip()!r}")
        label, type_tok, name, num = (
            (m.group(1) or "").strip(), m.group(2).strip(), m.group(3).strip(), int(m.group(4))
        )
        json_m = _JSON_NAME_OPT_RE.search(opts) if opts else None
        json_name = json_m.group(1) if json_m else snake_to_camel(name)
        map_m = _MAP_RE.match(type_tok)
        if map_m:
            fields.append(
                RawField(num, name, json_name, "map", False, False, None, map_m.group(1), map_m.group(2))
            )
        else:
            fields.append(
                RawField(num, name, json_name, type_tok, label == "repeated", label == "optional", oneof_group)
            )
    return fields


def _parse_service_body(body: str) -> list[RawRpc]:
    rpcs: list[RawRpc] = []
    pos, n = 0, len(body)
    while (pos := _skip_ws_and_semis(body, pos)) < n:
        if _starts_keyword(body, pos, "option"):
            pos = _find_stmt_end(body, pos) + 1
            continue
        rm = _RPC_HEAD_RE.match(body, pos)
        if not rm:
            raise ValueError(f"unsupported service declaration: {body[pos : pos + 40]!r}")
        rpcs.append(RawRpc(rm.group(1), rm.group(3), rm.group(5), bool(rm.group(2)), bool(rm.group(4))))
        pos = rm.end()
        while pos < n and body[pos].isspace():
            pos += 1
        if pos < n and body[pos] == "{":
            _, pos = _extract_block(body, pos)
        elif pos < n and body[pos] == ";":
            pos += 1
        else:
            raise ValueError(f"expected ';' or '{{' after rpc {rm.group(1)!r}")
    return rpcs


def parse_proto_file(
    path: pathlib.Path,
) -> tuple[list[RawEnum], list[RawMessage], list[RawService]]:
    clean = strip_comments(path.read_text(encoding="utf-8"))
    pkg: str | None = None
    enums: list[RawEnum] = []
    messages: list[RawMessage] = []
    services: list[RawService] = []
    pos, n = 0, len(clean)
    while (pos := _skip_ws_and_semis(clean, pos)) < n:
        if any(_starts_keyword(clean, pos, kw) for kw in ("syntax", "edition", "import", "option")):
            pos = _find_stmt_end(clean, pos) + 1
            continue
        if _starts_keyword(clean, pos, "package"):
            semi = _find_stmt_end(clean, pos)
            pkg, pos = " ".join(clean[pos + 7 : semi].split()), semi + 1
            continue
        if pkg is None:
            raise ValueError(f"missing package declaration before definitions in {path}")
        if _starts_keyword(clean, pos, "enum"):
            name, body, pos = _extract_named_block(clean, pos, "enum")
            enums.append(_parse_enum_body(pkg, name, f"{pkg}.{name}", body))
        elif _starts_keyword(clean, pos, "message"):
            name, body, pos = _extract_named_block(clean, pos, "message")
            fqn = f"{pkg}.{name}"
            nested_enums: list[RawEnum] = []
            nested_messages: list[RawMessage] = []
            msg_fields = _parse_message_body(pkg, name, fqn, body, nested_enums, nested_messages)
            messages.append(RawMessage(pkg, name, fqn, msg_fields))
            enums.extend(nested_enums)
            messages.extend(nested_messages)
        elif _starts_keyword(clean, pos, "service"):
            name, body, pos = _extract_named_block(clean, pos, "service")
            services.append(RawService(pkg, name, f"{pkg}.{name}", _parse_service_body(body)))
        else:
            raise ValueError(f"unsupported top-level proto declaration in {path}: {clean[pos : pos + 40]!r}")
    if pkg is None:
        raise ValueError(f"missing package declaration in {path}")
    return enums, messages, services


def resolve_type(
    ref: str, scope: str, enum_fqns: set[str], msg_fqns: set[str]
) -> tuple[str, str]:
    if ref in SCALAR_TYPES:
        return "scalar", ref
    if ref in WELL_KNOWN_TYPES:
        return "message", ref
    if ref.startswith("."):
        cand = ref[1:]
        if cand in WELL_KNOWN_TYPES:
            return "message", cand
        if cand in enum_fqns:
            return "enum", cand
        if cand in msg_fqns:
            return "message", cand
        raise ValueError(f"unresolved absolute proto type: {ref}")
    parts = scope.split(".")
    for i in range(len(parts), 0, -1):
        cand = f"{'.'.join(parts[:i])}.{ref}"
        if cand in enum_fqns:
            return "enum", cand
        if cand in msg_fqns:
            return "message", cand
    if ref in enum_fqns:
        return "enum", ref
    if ref in msg_fqns:
        return "message", ref
    raise ValueError(f"unresolved proto type {ref!r} in scope {scope!r}")
