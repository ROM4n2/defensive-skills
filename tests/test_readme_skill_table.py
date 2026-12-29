#!/usr/bin/env python3
"""Compare the published catalogue in both languages with the installable entries."""

import pathlib
import re
import unittest

REPO = pathlib.Path(__file__).resolve().parent.parent
ROW = re.compile(r"^\|\s*`(dfs-[a-z0-9-]+)`\s*\|([^|]*)\|\s*$", re.M)


class ReadmeSkillTableTest(unittest.TestCase):
    def test_catalogues_cover_each_entry_once(self):
        names = {path.parent.name for path in REPO.glob("dfs-*/SKILL.md")}
        self.assertEqual(len(names), 7)
        for file, heading in (("README.md", f"技能清单（{len(names)} 个）"),
                              ("README.en.md", f"Skill catalogue ({len(names)})")):
            with self.subTest(file=file):
                text = (REPO / file).read_text(encoding="utf-8")
                self.assertIn(heading, text)
                rows = ROW.findall(text)
                self.assertCountEqual([name for name, _ in rows], names)
                for name, description in rows:
                    self.assertTrue(description.strip(), f"{file} missing description for {name}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
