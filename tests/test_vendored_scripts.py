#!/usr/bin/env python3
"""Smoke checks for the shipped repository gate scripts — stdlib only."""

import pathlib
import subprocess
import sys
import unittest

REPO = pathlib.Path(__file__).resolve().parents[1]
HYGIENE = REPO / "scripts" / "check_repo_hygiene.py"
STRUCTURE = REPO / "scripts" / "check_repo_structure.py"


def run_script(script: pathlib.Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=REPO,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class TestShippedGateScripts(unittest.TestCase):
    def test_hygiene_gate_passes_on_repo(self):
        proc = run_script(HYGIENE)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("[PASS]", proc.stdout)

    def test_structure_gate_passes_on_repo(self):
        proc = run_script(STRUCTURE)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("[PASS]", proc.stdout)

    def test_help_flags_succeed(self):
        for script in (HYGIENE, STRUCTURE):
            proc = run_script(script, "--help")
            self.assertEqual(proc.returncode, 0, f"{script.name} --help failed: {proc.stderr}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
