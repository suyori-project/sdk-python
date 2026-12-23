"""Generated Suyori v1 contract models and wire descriptors.

Source commit: fd0e4a07cb4e943094840082f6550bc8bb3d1f28
Do not edit by hand; regenerate via ``python3 scripts/generate.py``.
"""

from __future__ import annotations

from typing import Final

from . import api_v1
from . import common_v1
from . import ops_v1
from . import plugin_v1
from . import relay_v1
from .descriptors import (
    ENUM_NAME_TO_NUMBER, ENUM_NUMBER_TO_NAME, GENERATED_CONTRACTS_COMMIT,
    MESSAGE_DESCRIPTORS, PROCEDURE_DESCRIPTORS, SERVICE_DESCRIPTORS,
    FieldDescriptor, RpcDescriptor,
)

_PACKAGE_MODULES: Final[tuple[tuple[str, object], ...]] = (("suyori.api.v1", api_v1), ("suyori.common.v1", common_v1), ("suyori.ops.v1", ops_v1), ("suyori.plugin.v1", plugin_v1), ("suyori.relay.v1", relay_v1),)

def _collect_types(fqns: object) -> dict[type, str]:
    mapping: dict[type, str] = {}
    ordered_pkgs = sorted(_PACKAGE_MODULES, key=lambda item: len(item[0]), reverse=True)
    for fqn in fqns:  # type: ignore[attr-defined]
        for mod_pkg, mod in ordered_pkgs:
            prefix = f'{mod_pkg}.'
            if fqn.startswith(prefix):
                py_name = fqn[len(prefix):].replace('.', '_')
                mapping[getattr(mod, py_name)] = fqn
                break
    return mapping

ENUM_TYPE_TO_FQN: Final[dict[type, str]] = _collect_types(ENUM_NAME_TO_NUMBER)
MESSAGE_TYPE_TO_FQN: Final[dict[type, str]] = _collect_types(MESSAGE_DESCRIPTORS)

__all__ = [
    "ENUM_NAME_TO_NUMBER", "ENUM_NUMBER_TO_NAME", "ENUM_TYPE_TO_FQN",
    "GENERATED_CONTRACTS_COMMIT", "MESSAGE_DESCRIPTORS", "MESSAGE_TYPE_TO_FQN",
    "PROCEDURE_DESCRIPTORS", "SERVICE_DESCRIPTORS", "FieldDescriptor", "RpcDescriptor",
    "api_v1",
    "common_v1",
    "ops_v1",
    "plugin_v1",
    "relay_v1",
]
