#!/usr/bin/env python3
"""Validate frontmatter schema across the 9 DFS v4.0 skills — stdlib only."""

import pathlib
import re
import unittest

REPO = pathlib.Path(__file__).resolve().parents[1]
SKILLS = sorted(p.name for p in REPO.glob("dfs-*") if p.is_dir())
TOP_KEY = re.compile(r"(?m)^([a-zA-Z][\w-]*):")


def frontmatter(skill: str) -> str:
    """Return raw YAML frontmatter block for a skill."""
    text = (REPO / skill / "SKILL.md").read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.S)
    if not m:
        raise AssertionError(f"{skill}/SKILL.md has no frontmatter block")
    return m.group(1)


def keys_of(skill: str) -> set[str]:
    """Extract top-level frontmatter keys for a skill."""
    return {m.group(1) for m in TOP_KEY.finditer(frontmatter(skill))}


class HarnessFieldMappingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.per_skill = {s: keys_of(s) for s in SKILLS}
        cls.used = set().union(*cls.per_skill.values()) if cls.per_skill else set()
        cls.portable = (
            {k for k in cls.used if all(k in ks for ks in cls.per_skill.values())}
            if cls.per_skill else set()
        )

    def test_00_exact_9_v4_skills(self):
        self.assertEqual(len(self.per_skill), 9, f"expected 9 skills, got {sorted(self.per_skill)}")
        self.assertIn("name", self.portable)
        self.assertIn("description", self.portable)

    def test_01_no_deprecated_v3_frontmatter_keys(self):
        deprecated = {"disable-model-invocation", "mcp_tools"}
        for skill, keys in self.per_skill.items():
            self.assertEqual(keys & deprecated, set(), f"{skill} still carries deprecated keys: {keys & deprecated}")

    def test_02_name_matches_directory(self):
        for skill in SKILLS:
            head = frontmatter(skill)
            m = re.search(r"^name:\s*(.+)$", head, re.M)
            self.assertIsNotNone(m, f"{skill}/SKILL.md missing name")
            self.assertEqual(m.group(1).strip().strip("\"'"), skill)


if __name__ == "__main__":
    unittest.main(verbosity=2)
