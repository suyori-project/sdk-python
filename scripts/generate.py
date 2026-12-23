#!/usr/bin/env python3
"""Reproducible stdlib Proto3 generator for suyori_sdk."""

from __future__ import annotations

import argparse
import keyword
import pathlib
import re
import sys

from proto_parser import (
    WELL_KNOWN_TYPES,
    RawEnum,
    RawField,
    RawMessage,
    RawService,
    parse_proto_file,
    resolve_type,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_LOCK_PATH = REPO_ROOT / "contracts.lock"
DEFAULT_OUT_DIR = REPO_ROOT / "src" / "suyori_sdk" / "_generated"

_SCALAR_PY_TYPES = {
    "bool": "bool", "bytes": "bytes", "double": "float", "fixed32": "int",
    "fixed64": "int", "float": "float", "int32": "int", "int64": "int",
    "sfixed32": "int", "sfixed64": "int", "sint32": "int", "sint64": "int",
    "string": "str", "uint32": "int", "uint64": "int",
}
_SCALAR_DEFAULTS = {
    "bool": "False", "bytes": 'b""', "double": "0.0", "fixed32": "0",
    "fixed64": "0", "float": "0.0", "int32": "0", "int64": "0",
    "sfixed32": "0", "sfixed64": "0", "sint32": "0", "sint64": "0",
    "string": '""', "uint32": "0", "uint64": "0",
}


def camel_to_upper_snake(name: str) -> str:
    s1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1).upper()


def enum_member_name(
    enum_name: str, proto_val_name: str, *, short_name: str | None = None
) -> str:
    candidates = [enum_name]
    if short_name and short_name != enum_name:
        candidates.append(short_name)
    short = proto_val_name
    for cand in candidates:
        prefix = f"{camel_to_upper_snake(cand)}_"
        if proto_val_name.startswith(prefix):
            short = proto_val_name[len(prefix) :]
            break
    short = short or proto_val_name
    return f"_{short}" if (short[0].isdigit() or keyword.iskeyword(short)) else short


def pkg_to_module(pkg: str) -> str:
    parts = pkg.split(".")
    return "_".join(parts[1:] if parts and parts[0] == "suyori" else parts)


def read_lock_commit(lock_path: pathlib.Path) -> str:
    for line in lock_path.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("commit"):
            return line.partition("=")[2].strip().strip('"').strip("'")
    raise ValueError(f"commit not found in {lock_path}")


def _py_type_for_field(
    rf: RawField, pkg: str, scope: str, enum_fqns: set[str], msg_fqns: set[str],
    enum_map: dict[str, RawEnum], msg_map: dict[str, RawMessage],
) -> tuple[str, str]:
    def _ref_expr(kind: str, fqn: str) -> str:
        if kind == "scalar":
            return _SCALAR_PY_TYPES[fqn]
        if fqn == "google.protobuf.Timestamp":
            return "str"
        if fqn == "google.protobuf.Struct":
            return "dict[str, Any]"
        if fqn == "google.protobuf.FieldMask":
            return "str"
        target = enum_map[fqn] if kind == "enum" else msg_map[fqn]
        return target.name if target.package == pkg else f"{pkg_to_module(target.package)}.{target.name}"

    if rf.type_ref == "map":
        assert rf.map_key_type is not None and rf.map_val_type is not None
        kk, kf = resolve_type(rf.map_key_type, scope, enum_fqns, msg_fqns)
        vk, vf = resolve_type(rf.map_val_type, scope, enum_fqns, msg_fqns)
        return f"dict[{_ref_expr(kk, kf)}, {_ref_expr(vk, vf)}]", "field(default_factory=dict)"

    kind, fqn = resolve_type(rf.type_ref, scope, enum_fqns, msg_fqns)
    expr = _ref_expr(kind, fqn)
    if rf.repeated:
        return f"list[{expr}]", "field(default_factory=list)"
    if rf.oneof_group is not None or rf.optional:
        return f"{expr} | None", "None"
    if kind == "scalar":
        return expr, _SCALAR_DEFAULTS[fqn]
    if kind == "enum":
        target_enum = enum_map[fqn]
        zero_name = min(target_enum.values, key=lambda kv: kv[1])[0]
        short_name = target_enum.fqn.rsplit(".", 1)[-1]
        return expr, f"{expr}.{enum_member_name(target_enum.name, zero_name, short_name=short_name)}"
    if fqn == "google.protobuf.Struct":
        return "dict[str, Any]", "field(default_factory=dict)"
    if fqn == "google.protobuf.FieldMask":
        return "str", '""'
    return f"{expr} | None", "None"


def render_descriptors(
    commit: str, enums: list[RawEnum], messages: list[RawMessage],
    services: list[RawService], enum_fqns: set[str], msg_fqns: set[str],
) -> str:
    lines = [
        '"""Generated Proto3 wire descriptors for suyori-project/contracts.', "",
        f"Source commit: {commit}",
        "Do not edit by hand; regenerate via ``python3 scripts/generate.py``.", '"""', "",
        "from __future__ import annotations", "",
        "from typing import Final, NamedTuple", "",
        f'GENERATED_CONTRACTS_COMMIT: Final[str] = "{commit}"', "", "",
        "class FieldDescriptor(NamedTuple):",
        "    number: int", "    proto_name: str", "    json_name: str",
        "    kind: str", "    type_name: str",
        "    repeated: bool = False", "    optional: bool = False",
        "    oneof_group: str | None = None", "    map_key_type: str | None = None",
        "    map_val_kind: str | None = None", "    map_val_type: str | None = None", "", "",
        "class RpcDescriptor(NamedTuple):",
        "    service: str", "    method: str", "    request_type: str", "    response_type: str",
        "    client_streaming: bool = False", "    server_streaming: bool = False", "", "",
        "ENUM_NAME_TO_NUMBER: Final[dict[str, dict[str, int]]] = {",
    ]
    for en in sorted(enums, key=lambda e: e.fqn):
        lines.append(f'    "{en.fqn}": {{')
        for vname, vnum in sorted(en.values, key=lambda kv: (kv[1], kv[0])):
            lines.append(f'        "{vname}": {vnum},')
        lines.append("    },")
    lines.extend([
        "}", "",
        "ENUM_NUMBER_TO_NAME: Final[dict[str, dict[int, str]]] = {",
        "    fqn: {num: name for name, num in mapping.items()} for fqn, mapping in ENUM_NAME_TO_NUMBER.items()",
        "}", "",
        "MESSAGE_DESCRIPTORS: Final[dict[str, tuple[FieldDescriptor, ...]]] = {",
    ])
    for msg in sorted(messages, key=lambda m: m.fqn):
        lines.append(f'    "{msg.fqn}": (')
        for rf in sorted(msg.fields, key=lambda f: f.number):
            if rf.type_ref == "map":
                assert rf.map_key_type is not None and rf.map_val_type is not None
                vk, vf = resolve_type(rf.map_val_type, msg.fqn, enum_fqns, msg_fqns)
                lines.append(
                    f"        FieldDescriptor({rf.number}, {rf.proto_name!r}, {rf.json_name!r}, "
                    f"'map', 'map', map_key_type={rf.map_key_type!r}, map_val_kind={vk!r}, map_val_type={vf!r}),"
                )
            else:
                kind, fqn = resolve_type(rf.type_ref, msg.fqn, enum_fqns, msg_fqns)
                extras = "".join([
                    ", repeated=True" if rf.repeated else "",
                    ", optional=True" if rf.optional else "",
                    f", oneof_group={rf.oneof_group!r}" if rf.oneof_group is not None else "",
                ])
                lines.append(
                    f"        FieldDescriptor({rf.number}, {rf.proto_name!r}, {rf.json_name!r}, "
                    f"{kind!r}, {fqn!r}{extras}),"
                )
        lines.append("    ),")
    lines.extend(["}", "", "SERVICE_DESCRIPTORS: Final[dict[str, tuple[RpcDescriptor, ...]]] = {"])
    for svc in sorted(services, key=lambda s: s.fqn):
        lines.append(f'    "{svc.fqn}": (')
        for rpc in svc.rpcs:
            _, req_fqn = resolve_type(rpc.request_ref, svc.package, enum_fqns, msg_fqns)
            _, resp_fqn = resolve_type(rpc.response_ref, svc.package, enum_fqns, msg_fqns)
            extras = "".join([
                ", client_streaming=True" if rpc.client_streaming else "",
                ", server_streaming=True" if rpc.server_streaming else "",
            ])
            lines.append(
                f"        RpcDescriptor({svc.fqn!r}, {rpc.name!r}, {req_fqn!r}, {resp_fqn!r}{extras}),"
            )
        lines.append("    ),")
    lines.extend([
        "}", "",
        "PROCEDURE_DESCRIPTORS: Final[dict[tuple[str, str], RpcDescriptor]] = {",
        "    (rpc.service, rpc.method): rpc for rpcs in SERVICE_DESCRIPTORS.values() for rpc in rpcs",
        "}", "",
    ])
    return "\n".join(lines)


def render_package_module(
    commit: str, pkg: str, pkg_enums: list[RawEnum], pkg_messages: list[RawMessage],
    enum_fqns: set[str], msg_fqns: set[str],
    enum_map: dict[str, RawEnum], msg_map: dict[str, RawMessage],
) -> str:
    dep_pkgs: set[str] = set()
    for msg in pkg_messages:
        for rf in msg.fields:
            if rf.type_ref == "map":
                assert rf.map_val_type is not None
                kind, fqn = resolve_type(rf.map_val_type, msg.fqn, enum_fqns, msg_fqns)
            else:
                kind, fqn = resolve_type(rf.type_ref, msg.fqn, enum_fqns, msg_fqns)
            if kind == "scalar" or fqn in WELL_KNOWN_TYPES:
                continue
            target_pkg = enum_map[fqn].package if kind == "enum" else msg_map[fqn].package
            if target_pkg != pkg:
                dep_pkgs.add(target_pkg)

    lines = [
        f'"""Generated Proto3 models for ``{pkg}``.', "",
        f"Source commit: {commit}",
        "Do not edit by hand; regenerate via ``python3 scripts/generate.py``.", '"""', "",
        "from __future__ import annotations", "",
        "from dataclasses import dataclass, field",
        "from enum import StrEnum",
        "from typing import Any",
    ]
    if dep_pkgs:
        lines.append("")
        lines.extend(f"from . import {pkg_to_module(dp)}" for dp in sorted(dep_pkgs))

    for en in sorted(pkg_enums, key=lambda e: e.name):
        short_name = en.fqn.rsplit(".", 1)[-1]
        lines.extend(["", "", f"class {en.name}(StrEnum):"])
        for vname, _vnum in sorted(en.values, key=lambda kv: (kv[1], kv[0])):
            lines.append(f'    {enum_member_name(en.name, vname, short_name=short_name)} = "{vname}"')

    for msg in sorted(pkg_messages, key=lambda m: m.name):
        lines.extend(["", "", "@dataclass(slots=True)", f"class {msg.name}:"])
        if not msg.fields:
            lines.append("    pass")
            continue
        for rf in sorted(msg.fields, key=lambda f: f.number):
            py_type, default_expr = _py_type_for_field(
                rf, pkg, msg.fqn, enum_fqns, msg_fqns, enum_map, msg_map
            )
            fname = f"{rf.proto_name}_" if keyword.iskeyword(rf.proto_name) else rf.proto_name
            lines.append(f"    {fname}: {py_type} = {default_expr}")
    lines.append("")
    return "\n".join(lines)


def render_init(
    commit: str, packages: list[str], enums: list[RawEnum], messages: list[RawMessage],
) -> str:
    pkg_pairs = ", ".join(f'("{pkg}", {pkg_to_module(pkg)})' for pkg in sorted(packages))
    lines = [
        '"""Generated Suyori v1 contract models and wire descriptors.', "",
        f"Source commit: {commit}",
        "Do not edit by hand; regenerate via ``python3 scripts/generate.py``.", '"""', "",
        "from __future__ import annotations", "", "from typing import Final", "",
    ]
    lines.extend(f"from . import {pkg_to_module(pkg)}" for pkg in sorted(packages))
    lines.extend([
        "from .descriptors import (",
        "    ENUM_NAME_TO_NUMBER, ENUM_NUMBER_TO_NAME, GENERATED_CONTRACTS_COMMIT,",
        "    MESSAGE_DESCRIPTORS, PROCEDURE_DESCRIPTORS, SERVICE_DESCRIPTORS,",
        "    FieldDescriptor, RpcDescriptor,", ")", "",
        f"_PACKAGE_MODULES: Final[tuple[tuple[str, object], ...]] = ({pkg_pairs},)", "",
        "def _collect_types(fqns: object) -> dict[type, str]:",
        "    mapping: dict[type, str] = {}",
        "    ordered_pkgs = sorted(_PACKAGE_MODULES, key=lambda item: len(item[0]), reverse=True)",
        "    for fqn in fqns:  # type: ignore[attr-defined]",
        "        for mod_pkg, mod in ordered_pkgs:",
        "            prefix = f'{mod_pkg}.'",
        "            if fqn.startswith(prefix):",
        "                py_name = fqn[len(prefix):].replace('.', '_')",
        "                mapping[getattr(mod, py_name)] = fqn",
        "                break",
        "    return mapping", "",
        "ENUM_TYPE_TO_FQN: Final[dict[type, str]] = _collect_types(ENUM_NAME_TO_NUMBER)",
        "MESSAGE_TYPE_TO_FQN: Final[dict[type, str]] = _collect_types(MESSAGE_DESCRIPTORS)",
        "", "__all__ = [",
        '    "ENUM_NAME_TO_NUMBER", "ENUM_NUMBER_TO_NAME", "ENUM_TYPE_TO_FQN",',
        '    "GENERATED_CONTRACTS_COMMIT", "MESSAGE_DESCRIPTORS", "MESSAGE_TYPE_TO_FQN",',
        '    "PROCEDURE_DESCRIPTORS", "SERVICE_DESCRIPTORS", "FieldDescriptor", "RpcDescriptor",',
    ])
    lines.extend(f'    "{pkg_to_module(pkg)}",' for pkg in sorted(packages))
    lines.extend(["]", ""])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contracts-dir", type=pathlib.Path, default=REPO_ROOT.parent / "contracts")
    parser.add_argument("--lock-file", type=pathlib.Path, default=DEFAULT_LOCK_PATH)
    parser.add_argument("--out-dir", type=pathlib.Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)

    commit = read_lock_commit(args.lock_file)
    proto_root = args.contracts_dir / "proto"
    if not proto_root.is_dir():
        print(f"error: proto directory not found: {proto_root}", file=sys.stderr)
        return 1

    all_enums: list[RawEnum] = []
    all_messages: list[RawMessage] = []
    all_services: list[RawService] = []
    for path in sorted(proto_root.rglob("*.proto")):
        ens, msgs, svcs = parse_proto_file(path)
        all_enums.extend(ens)
        all_messages.extend(msgs)
        all_services.extend(svcs)

    enum_map = {e.fqn: e for e in all_enums}
    msg_map = {m.fqn: m for m in all_messages}
    enum_fqns, msg_fqns = set(enum_map), set(msg_map)
    packages = sorted({e.package for e in all_enums} | {m.package for m in all_messages})

    outputs: dict[pathlib.Path, str] = {
        args.out_dir / "descriptors.py": render_descriptors(
            commit, all_enums, all_messages, all_services, enum_fqns, msg_fqns
        ),
        args.out_dir / "__init__.py": render_init(commit, packages, all_enums, all_messages),
    }
    for pkg in packages:
        outputs[args.out_dir / f"{pkg_to_module(pkg)}.py"] = render_package_module(
            commit, pkg, [e for e in all_enums if e.package == pkg],
            [m for m in all_messages if m.package == pkg],
            enum_fqns, msg_fqns, enum_map, msg_map,
        )

    if args.check:
        stale = [p for p, c in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != c]
        if stale:
            print("Generated files out of date:", ", ".join(str(p) for p in stale), file=sys.stderr)
            return 1
        print(f"Generated contracts up to date ({len(all_enums)} enums, {len(all_messages)} messages, {len(all_services)} services).")
        return 0

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8")
    print(f"Generated {len(outputs)} files: {len(all_enums)} enums, {len(all_messages)} messages, {len(all_services)} services, {sum(len(s.rpcs) for s in all_services)} RPCs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
