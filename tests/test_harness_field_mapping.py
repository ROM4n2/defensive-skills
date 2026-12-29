#!/usr/bin/env python3
"""Validate frontmatter schema and authoring invariants across the DFS skills."""

import pathlib
import re
import unittest

REPO = pathlib.Path(__file__).resolve().parents[1]
SKILLS = sorted(p.name for p in REPO.glob("dfs-*") if p.is_dir())
TOP_KEY = re.compile(r"(?m)^([a-zA-Z][\w-]*):")
CJK = re.compile(r"[\u4e00-\u9fff]")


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

    def test_00_pack_frontmatter(self):
        self.assertEqual(set(self.per_skill), {"dfs-debug", "dfs-exec", "dfs-handoff", "dfs-repo",
                                               "dfs-review", "dfs-ship", "dfs-spec"})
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
            related = re.search(r"(?m)^\s*related_skills: *\[([^\]]*)\]", head)
            if related:
                names = {s.strip() for s in related[1].split(",") if s.strip()}
                self.assertLessEqual(names, set(SKILLS) - {skill}, skill)

    def test_03_skill_md_line_budget(self):
        over = []
        for skill in SKILLS:
            lines = (REPO / skill / "SKILL.md").read_text(encoding="utf-8").splitlines()
            if len(lines) > 120:
                over.append((skill, len(lines)))
        self.assertEqual(over, [], f"SKILL.md exceeds 120-line budget: {over}")

    def test_04_skill_files_lf_and_no_cjk(self):
        crlf, cjk = [], []
        for skill in SKILLS:
            for path in sorted((REPO / skill).rglob("*")):
                if not path.is_file():
                    continue
                raw = path.read_bytes()
                rel = path.relative_to(REPO).as_posix()
                if b"\r" in raw:
                    crlf.append(rel)
                if path.suffix == ".md" and CJK.search(raw.decode("utf-8")):
                    cjk.append(rel)
        self.assertEqual(crlf, [], f"CRLF line endings in skill files: {crlf}")
        self.assertEqual(cjk, [], f"CJK characters in English skill docs: {cjk}")

    def test_05_l0_description_budget(self):
        total = 0
        for skill in SKILLS:
            m = re.search(r"^description:[ \t]*(.*)$", frontmatter(skill), re.M)
            self.assertIsNotNone(m, f"{skill}/SKILL.md missing description")
            description = m.group(1).strip().strip("\"'").strip()
            self.assertTrue(description, skill)
            self.assertNotIn(description[0], ">|", skill)
            total += len(skill) + len(description)
        self.assertLessEqual(total, 2800, f"L0 name+description budget exceeded: {total} chars > 2800")


if __name__ == "__main__":
    unittest.main(verbosity=2)
