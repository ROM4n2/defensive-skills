#!/usr/bin/env python3
"""Unit tests for scripts/sync_from_ssot.py."""
from __future__ import annotations

import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from sync_from_ssot import EXPECTED_SKILLS, main, normalize_lf, sync_skills
from skill_integrity import MANIFEST, verified_payload


def _populate_ssot(ssot: Path, crlf: bool = False) -> None:
    newline = b"\r\n" if crlf else b"\n"
    for skill in EXPECTED_SKILLS:
        sdir = ssot / skill
        sdir.mkdir(parents=True, exist_ok=True)
        (sdir / "SKILL.md").write_bytes(
            b"---" + newline + f"name: {skill}".encode("utf-8") + newline + b"---" + newline
        )


class SyncFromSsotTest(unittest.TestCase):
    def test_dry_run_does_not_modify_target(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ssot = root / "ssot"
            target = root / "target"
            _populate_ssot(ssot)
            (ssot / "non-dfs-private").mkdir()
            target.mkdir()
            (target / "dfs-obsolete").mkdir()

            result = sync_skills(ssot, target, dry_run=True)
            self.assertEqual(result["files"], len(EXPECTED_SKILLS))
            self.assertEqual(result["removed"], ["dfs-obsolete"])
            self.assertTrue((target / "dfs-obsolete").exists())
            self.assertFalse((target / "dfs-spec").exists())

    def test_sync_removes_stale_dfs_dir_and_ignores_non_dfs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ssot = root / "ssot"
            target = root / "target"
            _populate_ssot(ssot)
            (ssot / "private-helper").mkdir()
            (ssot / "private-helper" / "SKILL.md").write_text("secret", encoding="utf-8")
            (target / "dfs-stale").mkdir(parents=True)
            (target / "dfs-stale" / "SKILL.md").write_text("old", encoding="utf-8")

            sync_skills(ssot, target, dry_run=False)
            self.assertFalse((target / "dfs-stale").exists())
            self.assertFalse((target / "private-helper").exists())
            for skill in EXPECTED_SKILLS:
                self.assertTrue((target / skill / "SKILL.md").is_file())

    def test_lf_normalization(self) -> None:
        self.assertEqual(normalize_lf(b"a\r\nb\rc\n"), b"a\nb\nc\n")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ssot = root / "ssot"
            target = root / "target"
            _populate_ssot(ssot, crlf=True)
            target.mkdir()

            sync_skills(ssot, target, dry_run=False)
            data = (target / "dfs-spec" / "SKILL.md").read_bytes()
            self.assertNotIn(b"\r", data)

    def test_sync_entrypoint_refreshes_manifest_only_for_real_sync(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ssot, target = root / "ssot", root / "target"
            _populate_ssot(ssot, crlf=True)
            target.mkdir()
            args = ["--ssot", str(ssot), "--target", str(target)]
            with patch("sync_from_ssot.run_gates") as gate:
                self.assertEqual(main([*args, "--dry-run"]), 0)
                self.assertFalse((target / MANIFEST).exists())
                gate.assert_not_called()
                self.assertEqual(main(args), 0)
                gate.assert_called_once()
            self.assertEqual(len(verified_payload(target)), len(EXPECTED_SKILLS))

    def test_leak_rejection_blocks_sync(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ssot = root / "ssot"
            target = root / "target"
            _populate_ssot(ssot)
            target.mkdir()
            leaked = "C:/User" + "s/alice/private-notes"
            (ssot / "dfs-spec" / "SKILL.md").write_text(leaked, encoding="utf-8")

            with self.assertRaises(SystemExit) as ctx:
                sync_skills(ssot, target, dry_run=True)
            self.assertIn("Leak scan failed", str(ctx.exception))


if __name__ == "__main__":
    unittest.main(verbosity=2)
