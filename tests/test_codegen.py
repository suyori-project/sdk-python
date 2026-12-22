"""Tests for generated contract completeness, line limits, and stdlib-only purity."""

from __future__ import annotations

import ast
import pathlib
import subprocess
import sys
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
        self.assertGreaterEqual(len(ENUM_NAME_TO_NUMBER), 23)
        self.assertGreaterEqual(len(MESSAGE_DESCRIPTORS), 309)
        self.assertGreaterEqual(len(SERVICE_DESCRIPTORS), 26)
        self.assertGreaterEqual(len(PROCEDURE_DESCRIPTORS), 118)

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
