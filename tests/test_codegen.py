"""Tests for generated contract completeness, parser hardening, line limits, and stdlib purity."""

from __future__ import annotations

import ast
import importlib.util
import pathlib
import subprocess
import sys
import tempfile
import typing
import unittest

from suyori_sdk import (
    ENUM_NAME_TO_NUMBER,
    ENUM_NUMBER_TO_NAME,
    GENERATED_CONTRACTS_COMMIT,
    MESSAGE_DESCRIPTORS,
    PROCEDURE_DESCRIPTORS,
    SERVICE_DESCRIPTORS,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


class TestGeneratedContracts(unittest.TestCase):
    def test_descriptor_counts_and_enum_bijection(self) -> None:
        self.assertEqual(len(GENERATED_CONTRACTS_COMMIT), 40)
        self.assertGreaterEqual(len(ENUM_NAME_TO_NUMBER), 26)
        self.assertGreaterEqual(len(MESSAGE_DESCRIPTORS), 326)
        self.assertGreaterEqual(len(SERVICE_DESCRIPTORS), 27)
        self.assertGreaterEqual(len(PROCEDURE_DESCRIPTORS), 123)
        self.assertIn(
            ("suyori.plugin.v1.SubtitlesPluginService", "GetSubtitleCapabilities"),
            PROCEDURE_DESCRIPTORS,
        )
        self.assertIn(
            ("suyori.plugin.v1.PlaybackEnrichmentPluginService", "GetEnrichmentCapabilities"),
            PROCEDURE_DESCRIPTORS,
        )
        self.assertIn(
            ("suyori.relay.v1.RelayControlService", "ResolveRelayGrant"),
            PROCEDURE_DESCRIPTORS,
        )
        self.assertIn(
            ("suyori.relay.v1.RelayControlService", "RenewRelayGrant"),
            PROCEDURE_DESCRIPTORS,
        )
        watch_rpc = PROCEDURE_DESCRIPTORS[
            ("suyori.relay.v1.RelayControlService", "WatchRevocations")
        ]
        self.assertTrue(watch_rpc.server_streaming)
        self.assertFalse(watch_rpc.client_streaming)

        for fqn, name_to_num in ENUM_NAME_TO_NUMBER.items():
            num_to_name = ENUM_NUMBER_TO_NAME[fqn]
            self.assertEqual(len(name_to_num), len(num_to_name))
            self.assertIn(0, num_to_name)

    def test_codegen_check_matches_sibling_contracts_when_present(self) -> None:
        contracts_dir = REPO_ROOT.parent / "contracts"
        if not (contracts_dir / "proto").is_dir():
            self.skipTest("sibling ../contracts checkout not present in this environment")
        result = subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "scripts" / "generate.py"),
                "--contracts-dir",
                str(contracts_dir),
                "--check",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr or result.stdout)

    def test_parser_and_codegen_support_proto3_evolution_and_cross_pkg_maps(self) -> None:
        common_proto = """
syntax = "proto3";
package fixture.common.v1;

option go_package = "example.invalid/fixture/common/v1;commonv1";
option (custom.file_meta) = { note: "contains ; and } braces" };

enum ForeignStatus {
  option allow_alias = true;
  reserved 2, 10 to 12;
  reserved "FOREIGN_STATUS_OLD";
  FOREIGN_STATUS_UNSPECIFIED = 0;
  FOREIGN_STATUS_ACTIVE = 1 [deprecated = true];
  FOREIGN_STATUS_RUNNING = 1;
}

message ForeignItem {
  option deprecated = true;
  reserved 5, 8 to 10;
  reserved "obsolete_field", "removed_field";
  string item_id = 1 [deprecated = true];
}
""".lstrip()

        app_proto = """
syntax = "proto3";
package fixture.app.v1;

import "fixture/common/v1/common.proto";
option java_multiple_files = true;

message Outer {
  option (custom.msg_opt) = { expr: "a;b]c}" };
  reserved 4, 9 to 11, 40 to max;
  reserved "legacy_title";

  enum Kind {
    option deprecated = true;
    reserved 99;
    KIND_UNSPECIFIED = 0;
    KIND_PRIMARY = 1 [deprecated = true];
  }

  message Inner {
    message Deep {
      string label = 1 [json_name = "customLabel", deprecated = true];
    }
    Kind kind = 1;
    Deep deep = 2;
  }

  Kind kind = 1;
  Inner inner = 2;
  Inner.Deep deep = 3;
  string option_id = 5 [(custom.field_opt) = { text: "x;y]z" }];

  oneof choice {
    option (custom.oneof_opt) = true;
    string text_choice = 6 [deprecated = true];
    Inner inner_choice = 7 [deprecated = true];
  }

  // Only references fixture.common.v1 via map values (cross-package map import regression test)
  map<string, fixture.common.v1.ForeignItem> items_by_key = 8 [deprecated = true];
  map<string, fixture.common.v1.ForeignStatus> statuses_by_key = 12;
}

message Sibling {
  Outer.Kind kind = 1;
  Outer.Inner inner = 2;
  Outer.Inner.Deep deep = 3;
}

service FixtureService {
  option deprecated = true;
  rpc GetOuter(Outer) returns (Sibling) {
    option (google.api.http) = { get: "/v1/outer" };
  }
}
""".lstrip()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = pathlib.Path(tmpdir)
            (tmp / "contracts" / "proto" / "fixture" / "common" / "v1").mkdir(parents=True)
            (tmp / "contracts" / "proto" / "fixture" / "app" / "v1").mkdir(parents=True)
            (tmp / "contracts" / "proto" / "fixture" / "common" / "v1" / "common.proto").write_text(
                common_proto, encoding="utf-8"
            )
            (tmp / "contracts" / "proto" / "fixture" / "app" / "v1" / "app.proto").write_text(
                app_proto, encoding="utf-8"
            )
            lock_file = tmp / "contracts.lock"
            lock_file.write_text('commit = "0123456789abcdef0123456789abcdef01234567"\n', encoding="utf-8")
            out_dir = tmp / "gen_pkg"

            result = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts" / "generate.py"),
                    "--contracts-dir",
                    str(tmp / "contracts"),
                    "--lock-file",
                    str(lock_file),
                    "--out-dir",
                    str(out_dir),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, msg=result.stderr or result.stdout)

            app_mod_src = (out_dir / "fixture_app_v1.py").read_text(encoding="utf-8")
            self.assertIn("from . import fixture_common_v1", app_mod_src)
            self.assertIn("dict[str, fixture_common_v1.ForeignItem]", app_mod_src)
            self.assertIn("dict[str, fixture_common_v1.ForeignStatus]", app_mod_src)
            self.assertIn("class Outer_Kind(StrEnum):", app_mod_src)
            self.assertIn("class Outer_Inner:", app_mod_src)
            self.assertIn("class Outer_Inner_Deep:", app_mod_src)

            # Import generated package and verify type hints + nested type FQN registry
            pkg_name = "_test_generated_fixture_pkg"
            spec = importlib.util.spec_from_file_location(
                pkg_name,
                out_dir / "__init__.py",
                submodule_search_locations=[str(out_dir)],
            )
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            sys.modules[pkg_name] = mod
            try:
                spec.loader.exec_module(mod)
                self.assertIn("fixture.app.v1.Outer.Kind", mod.ENUM_NAME_TO_NUMBER)
                self.assertIn("fixture.app.v1.Outer.Inner", mod.MESSAGE_DESCRIPTORS)
                self.assertIn("fixture.app.v1.Outer.Inner.Deep", mod.MESSAGE_DESCRIPTORS)
                self.assertIn(
                    ("fixture.app.v1.FixtureService", "GetOuter"),
                    mod.PROCEDURE_DESCRIPTORS,
                )
                deep_fields = mod.MESSAGE_DESCRIPTORS["fixture.app.v1.Outer.Inner.Deep"]
                self.assertEqual(deep_fields[0].json_name, "customLabel")

                app_mod = mod.fixture_app_v1
                self.assertEqual(
                    mod.ENUM_TYPE_TO_FQN[app_mod.Outer_Kind],
                    "fixture.app.v1.Outer.Kind",
                )
                self.assertEqual(
                    mod.MESSAGE_TYPE_TO_FQN[app_mod.Outer_Inner],
                    "fixture.app.v1.Outer.Inner",
                )
                self.assertEqual(
                    mod.MESSAGE_TYPE_TO_FQN[app_mod.Outer_Inner_Deep],
                    "fixture.app.v1.Outer.Inner.Deep",
                )
                # Ensure all generated dataclasses resolve type hints without NameError
                hints_outer = typing.get_type_hints(app_mod.Outer)
                hints_inner = typing.get_type_hints(app_mod.Outer_Inner)
                hints_sibling = typing.get_type_hints(app_mod.Sibling)
                self.assertIn("items_by_key", hints_outer)
                self.assertIn("deep", hints_inner)
                self.assertIn("deep", hints_sibling)
            finally:
                for key in [k for k in sys.modules if k == pkg_name or k.startswith(f"{pkg_name}.")]:
                    del sys.modules[key]

    def test_zero_non_stdlib_runtime_imports(self) -> None:
        stdlib = sys.stdlib_module_names
        pkg_root = REPO_ROOT / "src" / "suyori_sdk"
        for py_file in pkg_root.rglob("*.py"):
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".", 1)[0]
                        self.assertIn(top, stdlib, f"non-stdlib import {top!r} in {py_file}")
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    top = node.module.split(".", 1)[0]
                    self.assertIn(top, stdlib, f"non-stdlib import {top!r} in {py_file}")

    def test_non_generated_python_files_respect_line_budget(self) -> None:
        roots = [REPO_ROOT / "src" / "suyori_sdk", REPO_ROOT / "scripts"]
        for root in roots:
            for py_file in root.rglob("*.py"):
                if "_generated" in py_file.parts:
                    continue
                line_count = len(py_file.read_text(encoding="utf-8").splitlines())
                self.assertLessEqual(
                    line_count,
                    400,
                    f"{py_file.relative_to(REPO_ROOT)} has {line_count} lines (> 400)",
                )


if __name__ == "__main__":
    unittest.main()
