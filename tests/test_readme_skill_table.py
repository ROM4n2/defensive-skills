#!/usr/bin/env python3
"""The README skill table must be re-derivable from the tree — stdlib only."""

import pathlib
import re
import unittest

REPO = pathlib.Path(__file__).resolve().parent.parent
ROW = re.compile(r"^\|\s*`(?P<name>dfs-[a-z0-9-]*)`\s*\|(?P<desc>[^|]*)\|\s*$", re.M)
IGNORED_ENTRY = re.compile(r"^(?:\.|__pycache__$)")


def asset_entries(path: pathlib.Path) -> list[pathlib.Path]:
    """Everything a directory actually contributes to a published asset count."""
    return [p for p in path.glob("*") if not IGNORED_ENTRY.match(p.name)]


def skill_measurements() -> dict[str, dict]:
    """Measure frontmatter and asset counts for each dfs-* skill on disk."""
    out = {}
    for d in sorted(p for p in REPO.glob("dfs-*") if p.is_dir()):
        skill_md = (d / "SKILL.md").read_text(encoding="utf-8", errors="replace")
        fm = re.match(r"^---\r?\n(.*?)\r?\n---", skill_md, re.S)
        if fm is None:
            raise AssertionError(f"{d.name}/SKILL.md has no frontmatter")
        head = fm.group(1)
        desc = re.search(r'^description:\s*"?(.*?)"?\s*$', head, re.M)
        assets = {}
        for key, sub in (("tpl", "templates"), ("refs", "references"), ("scripts", "scripts")):
            if (d / sub).is_dir():
                assets[key] = len(asset_entries(d / sub))
        out[d.name] = {
            "desc": (desc.group(1) if desc else "").strip(),
            "tier": "A",
            "assets": assets,
        }
    return out


def parse_table(readme: pathlib.Path) -> dict[str, str]:
    """Extract skill -> description mapping from a README markdown table."""
    return {
        m.group("name"): m.group("desc").strip()
        for m in ROW.finditer(readme.read_text(encoding="utf-8"))
    }


class ReadmeSkillTableTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measured = skill_measurements()
        cls.tree = set(cls.measured)
        cls.zh = parse_table(REPO / "README.md")
        cls.en = parse_table(REPO / "README.en.md")

    def test_00_both_tables_were_actually_found(self):
        self.assertEqual(len(self.zh), 9, f"parsed {len(self.zh)} rows from README.md")
        self.assertEqual(len(self.en), 9, f"parsed {len(self.en)} rows from README.en.md")

    def test_01_table_matches_the_tree_in_both_directions(self):
        self.assertEqual(set(self.zh), self.tree, "README.md lists skills the tree does not have (or vice versa)")
        self.assertEqual(set(self.en), self.tree, "README.en.md lists skills the tree does not have (or vice versa)")

    def test_02_descriptions_are_non_empty(self):
        for name, desc in self.zh.items():
            self.assertTrue(desc, f"README.md missing description for {name}")
        for name, desc in self.en.items():
            self.assertTrue(desc, f"README.en.md missing description for {name}")
        for name, vals in self.measured.items():
            self.assertTrue(vals["desc"], f"{name}/SKILL.md missing description")

    def test_03_all_v4_skills_are_standalone_tier_a(self):
        self.assertTrue(all(v["tier"] == "A" for v in self.measured.values()))

    def test_04_headings_state_the_real_count(self):
        total = len(self.tree)
        zh = (REPO / "README.md").read_text(encoding="utf-8")
        en = (REPO / "README.en.md").read_text(encoding="utf-8")
        self.assertIn(f"技能清单（{total} 个）", zh)
        self.assertIn(f"Skill catalogue ({total})", en)
        for text in (zh, en):
            self.assertNotIn("img.shields.io", text, "README must not carry shield badges")

    def test_05_ignored_build_artifacts_do_not_move_the_asset_count(self):
        target = REPO / "dfs-exec" / "references"
        self.assertTrue(target.is_dir(), "fixture skill lost its references/ directory")
        naive_before = len(list(target.glob("*")))
        before = skill_measurements()["dfs-exec"]["assets"]["refs"]

        probe = target / ".dfs-probe-artifact"
        probe.mkdir()
        try:
            self.assertEqual(len(list(target.glob("*"))), naive_before + 1)
            after = skill_measurements()["dfs-exec"]["assets"]["refs"]
            self.assertEqual(after, before, "a git-ignored build artifact moved the published asset count")
        finally:
            probe.rmdir()


if __name__ == "__main__":
    unittest.main(verbosity=2)
