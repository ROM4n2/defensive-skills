#!/usr/bin/env python3
"""`install.py` — tier-aware installation into a harness skills directory."""

import importlib.util
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parent.parent
INSTALL = REPO / "install.py"
TREE = sorted(p.name for p in REPO.glob("dfs-*") if p.is_dir())


def readme_tiers() -> dict[str, str]:
    """Independent tier measurement shared with the catalogue tests."""
    spec = importlib.util.spec_from_file_location(
        "_readme_table", REPO / "tests" / "test_readme_skill_table.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return {name: values["tier"] for name, values in module.skill_measurements().items()}


def run_install(target: pathlib.Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(INSTALL), "--target", str(target), *args],
        capture_output=True, text=True,
    )


class InstallTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.target = pathlib.Path(self._tmp.name) / "skills"

    def tearDown(self):
        self._tmp.cleanup()

    def test_00_the_manifest_covers_the_tree(self):
        tiers = readme_tiers()
        self.assertEqual(len(TREE), 9)
        self.assertEqual(set(tiers), set(TREE))
        self.assertEqual(sorted(set(tiers.values())), ["A"])

    def test_01_installs_every_skill_in_copy_mode(self):
        proc = run_install(self.target, "--mode", "copy")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(sorted(p.name for p in self.target.iterdir()), TREE)
        for name in TREE:
            self.assertTrue((self.target / name / "SKILL.md").is_file(), f"{name}/SKILL.md missing")

    def test_02_tier_filter_selects_tier_a_skills(self):
        expected = sorted(n for n, lab in readme_tiers().items() if lab == "A")
        proc = run_install(self.target, "--tier", "A", "--mode", "copy")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(sorted(p.name for p in self.target.iterdir()), expected)
        self.assertEqual(len(expected), 9)

    def test_03_refuses_to_clobber_without_force(self):
        dest = self.target / "dfs-exec"
        dest.mkdir(parents=True)
        (dest / "SKILL.md").write_text("hand-written, do not lose me\n", encoding="utf-8")
        proc = run_install(self.target, "--mode", "copy")
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
        self.assertEqual((dest / "SKILL.md").read_text(encoding="utf-8"), "hand-written, do not lose me\n")
        self.assertIn("SKIP", proc.stdout)

    def test_04_force_replaces_it(self):
        dest = self.target / "dfs-exec"
        dest.mkdir(parents=True)
        (dest / "SKILL.md").write_text("stale\n", encoding="utf-8")
        proc = run_install(self.target, "--mode", "copy", "--force")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        body = (dest / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("dfs-exec", body)

    def test_05_dry_run_writes_nothing(self):
        proc = run_install(self.target, "--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertFalse(self.target.exists(), "--dry-run created the target directory")
        self.assertIn("DRY", proc.stdout)

    def test_06_bad_usage_is_loud(self):
        missing_parent = pathlib.Path(self._tmp.name) / "nope" / "skills"
        self.assertEqual(run_install(missing_parent).returncode, 2)
        self.assertEqual(run_install(self.target, "--tier", "Z").returncode, 2)

    def test_07_link_mode_creates_symlinks_where_the_os_allows(self):
        if os.name == "nt":
            self.skipTest("symlink semantics differ on Windows; covered by the copy-mode tests")
        proc = run_install(self.target, "--mode", "link")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        entry = self.target / "dfs-exec"
        self.assertTrue(entry.is_symlink(), "link mode did not create a symlink")
        self.assertTrue((entry / "SKILL.md").is_file())

    def test_08_pack_core_excludes_interview(self):
        expected = [n for n in TREE if n != "dfs-interview"]
        proc = run_install(self.target, "--pack", "core", "--mode", "copy")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(sorted(p.name for p in self.target.iterdir()), expected)
        self.assertEqual(len(expected), 8)


if __name__ == "__main__":
    unittest.main(verbosity=2)
