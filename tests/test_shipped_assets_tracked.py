#!/usr/bin/env python3
"""A shipped asset must actually be tracked — a green local run is not evidence."""

import json
import pathlib
import re
import shutil
import subprocess
import unittest

REPO = pathlib.Path(__file__).resolve().parent.parent
SHIPPED = ["dfs-*", "tests", "install.py", "skill_integrity.py", "skill-manifest.json"]
EXPECTED_SKILLS = (
    "dfs-debug", "dfs-exec", "dfs-handoff", "dfs-repo", "dfs-review", "dfs-ship", "dfs-spec",
)
BUILD_ARTIFACT = re.compile(
    r"(?:^|/)(?:__pycache__|\.mypy_cache|\.pytest_cache|\.ruff_cache"
    r"|\.venv|venv|\.worktrees|\.agent-cache)(?:/|$)"
)


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True)


def git_usable() -> bool:
    if shutil.which("git") is None:
        return False
    return git("rev-parse", "--is-inside-work-tree").returncode == 0


def paths(output: str) -> list[str]:
    return [line for line in output.splitlines() if line.strip()]


@unittest.skipUnless(git_usable(), "requires git and a work tree — nothing to check otherwise")
class ShippedAssetsTrackedTest(unittest.TestCase):
    def test_00_manifest_exactly_describes_tracked_skills(self):
        tracked = set(paths(git("ls-files", "--", *SHIPPED).stdout))
        self.assertLessEqual({"install.py", "skill_integrity.py", "skill-manifest.json",
                              "tests/test_install.py", "tests/test_install_integrity.py"}, tracked)
        manifest = json.loads((REPO / "skill-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual({p for p in tracked if p.startswith("dfs-")}, set(manifest["files"]))

    def test_01_no_shipped_path_is_git_ignored(self):
        ignored = [
            p for p in paths(git("ls-files", "--others", "--ignored", "--exclude-standard", "--", *SHIPPED).stdout)
            if not BUILD_ARTIFACT.search(p)
        ]
        self.assertEqual(ignored, [], f"ship-path content is git-ignored: {ignored}")

    def test_02_no_shipped_path_is_left_untracked(self):
        untracked = paths(git("ls-files", "--others", "--exclude-standard", "--", *SHIPPED).stdout)
        self.assertEqual(untracked, [], f"shipped file(s) exist on disk but are not tracked: {untracked}")

    def test_03_all_skill_entrypoints_are_tracked(self):
        tracked = set(paths(git("ls-files", "--", *SHIPPED).stdout))
        missing = [f"{name}/SKILL.md" for name in EXPECTED_SKILLS if f"{name}/SKILL.md" not in tracked]
        self.assertEqual(missing, [], f"untracked skill(s): {missing}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
