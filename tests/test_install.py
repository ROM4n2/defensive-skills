#!/usr/bin/env python3
"""`install.py` — tier-aware installation into a harness skills directory."""

import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parent.parent
INSTALL = REPO / "install.py"
TREE = sorted(p.name for p in REPO.glob("dfs-*") if p.is_dir())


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
        manifest = json.loads((REPO / "skill-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(TREE, ["dfs-debug", "dfs-exec", "dfs-handoff", "dfs-repo",
                                "dfs-review", "dfs-ship", "dfs-spec"])
        self.assertEqual({p.split("/")[0] for p in manifest["files"]}, set(TREE))

    def test_01_installs_every_skill_in_copy_mode(self):
        proc = run_install(self.target, "--mode", "copy")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(sorted(p.name for p in self.target.iterdir()), TREE)
        for name in TREE:
            self.assertTrue((self.target / name / "SKILL.md").is_file(), f"{name}/SKILL.md missing")

    def test_02_tier_filter_selects_tier_a_skills(self):
        proc = run_install(self.target, "--tier", "A", "--mode", "copy")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(sorted(p.name for p in self.target.iterdir()), TREE)
        for tier in ("B", "C"):
            dest = self.target.with_name(tier)
            self.assertEqual(run_install(dest, "--tier", tier).returncode, 2)
            self.assertFalse(dest.exists())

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
        proc = run_install(self.target, "--mode", "link")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(sorted(p.name for p in self.target.iterdir()), TREE)
        for name in TREE:
            entry = self.target / name
            if os.name == "nt" and not entry.is_symlink():
                self.assertIn("symlink failed", proc.stdout)
                self.assertIn(f"COPY {entry}", proc.stdout)
            else:
                self.assertTrue(entry.is_symlink(), name)
                self.assertEqual(entry.resolve(), (REPO / name).resolve())
            self.assertEqual((entry / "SKILL.md").read_bytes(), (REPO / name / "SKILL.md").read_bytes())

    def test_08_both_pack_names_install_the_same_seven_skills(self):
        for pack in ("core", "all"):
            dest = self.target.with_name(pack)
            proc = run_install(dest, "--pack", pack, "--mode", "copy")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(sorted(p.name for p in dest.iterdir()), TREE)

    def test_09_upgrading_warns_about_retired_entries_and_preserves_them(self):
        retired = ("dfs-plan", "dfs-interview")
        for name in retired:
            entry = self.target / name / "SKILL.md"
            entry.parent.mkdir(parents=True)
            entry.write_bytes(b"user copy")
        for args in (["--dry-run"], ["--force"]):
            proc = run_install(self.target, "--mode", "copy", *args)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            for name in retired:
                self.assertIn(name, proc.stderr)
                self.assertEqual((self.target / name / "SKILL.md").read_bytes(), b"user copy")
            expected = set(retired) if "--dry-run" in args else set(retired).union(TREE)
            self.assertEqual({p.name for p in self.target.iterdir()}, expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
