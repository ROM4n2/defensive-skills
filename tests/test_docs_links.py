#!/usr/bin/env python3
"""Shipped docs must not carry dangling or unshippable links — stdlib only.

No git dependency on purpose — the ignore list is read straight from `.gitignore` so the
check also works from an unpacked tarball.
"""

import json
import pathlib
import re
import unittest

REPO = pathlib.Path(__file__).resolve().parent.parent
DOCS = [p for p in (
    REPO / "README.md",
    REPO / "README.en.md",
) if p.exists()]

LINK = re.compile(r"\]\(([^)\s]+)\)")
HEADING = re.compile(r"^#{1,6}\s+(.*)$", re.M)
SKILL_DOCS = sorted(REPO.glob("dfs-*/**/*.md"))


def slugify(heading: str) -> str:
    heading = re.sub(r"`([^`]*)`", r"\1", heading)
    heading = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", heading)
    heading = heading.strip().lower()
    heading = re.sub(r"[^\w\s-]", "", heading)
    return re.sub(r"\s+", "-", heading)


def _resolve_skill_link(doc: pathlib.Path, target: str) -> tuple[pathlib.Path, str] | None:
    if target.startswith(("http://", "https://", "mailto:")):
        return None
    if target.startswith("#"):
        return doc, target[1:]
    parts = target.split("#", 1)
    path_part = parts[0]
    anchor = parts[1] if len(parts) > 1 else ""
    if not path_part or path_part.startswith("{") or path_part == "target":
        return None
    return (doc.parent / path_part).resolve(), anchor


def _missing_anchor(dest: pathlib.Path, anchor: str) -> bool:
    if not anchor or not dest.is_file():
        return False
    slugs = {slugify(h) for h in HEADING.findall(dest.read_text(encoding="utf-8"))}
    return anchor not in slugs


def links(path: pathlib.Path) -> list[tuple[str, pathlib.Path]]:
    return [(m.group(1), path) for m in LINK.finditer(path.read_text(encoding="utf-8"))]


def all_links() -> list[tuple[str, pathlib.Path]]:
    """Every (target, source doc) pair across the shipped docs."""
    return [pair for doc in DOCS for pair in links(doc)]


def unshippable_names() -> set[str]:
    """Bare names `.gitignore` marks as never-published. Wildcards are skipped: a glob is
    not a name, and guessing which side of it a link falls on is how a silent gate starts.

    A leading `/` (a root anchor) is stripped along with the trailing `/`: link targets are
    normalised the same way in test_02, so keeping the anchor would prevent matching
    anchored ignored entries. `test_04` pins that.
    """
    names = set()
    for raw in (REPO / ".gitignore").read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or any(c in line for c in "*?["):
            continue
        names.add(line.strip("/"))
    return names


class ShippedDocsResolveTest(unittest.TestCase):
    def test_00_the_docs_were_actually_found(self):
        """A link gate that finds no links passes vacuously — refuse that.

        Both editions must include the repository map.
        """
        self.assertEqual(len(DOCS), 2, "expected README.md and README.en.md at the repo root")
        for doc in DOCS:
            self.assertGreaterEqual(
                len(links(doc)), 4, f"{doc.name} carries the repo map but yielded {len(links(doc))} links"
            )
        self.assertGreaterEqual(len(all_links()), 8, "link scan found suspiciously few links")

    def test_01_relative_links_resolve_on_disk(self):
        broken = []
        for target, doc in all_links():
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            if not (doc.parent / target.split("#")[0]).resolve().exists():
                broken.append(f"{doc.relative_to(REPO)} -> {target}")
        self.assertEqual(broken, [], f"dangling links in shipped docs: {broken}")

    def test_02_no_link_points_at_never_published_state(self):
        """README must not hand out links to files it deliberately does not ship."""
        off_limits = unshippable_names()
        bad = []
        for target, doc in all_links():
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            t = target.split("#")[0].strip("./").rstrip("/")
            # an ignored directory ignores everything under it
            if any(t == n or t.startswith(n + "/") for n in off_limits):
                bad.append(f"{doc.relative_to(REPO)} -> {target}")
        self.assertEqual(bad, [], f"shipped docs link to git-ignored state: {bad}")

    def test_03_language_switchers_are_reciprocal(self):
        """Must be an actual link (markdown or <a href>) — a bare mention of the filename
        is not a switcher, and a gate that accepts one is the silent kind."""
        zh = (REPO / "README.md").read_text(encoding="utf-8")
        en = (REPO / "README.en.md").read_text(encoding="utf-8")
        self.assertRegex(zh, re.compile(r'(\]\(|href=")README\.en\.md'),
                         "README.md does not link to the English edition")
        self.assertRegex(en, re.compile(r'(\]\(|href=")README\.md'),
                         "README.en.md does not link back to the Chinese edition")


    def test_04_anchored_ignore_patterns_still_flag_links_into_them(self):
        """Anchoring a pattern must not turn this gate into a silent one."""
        off_limits = unshippable_names()
        for name in ("HANDOFF.md", "AGENTS.md"):
            with self.subTest(pattern=name):
                self.assertIn(name, off_limits, "anchored pattern did not survive normalisation")

        def flagged(target: str) -> bool:
            t = target.split("#")[0].strip("./").rstrip("/")
            return any(t == n or t.startswith(n + "/") for n in off_limits)

        for target in ("HANDOFF.md", "AGENTS.md", "CLAUDE.md"):
            with self.subTest(target=target):
                self.assertTrue(flagged(target), f"a link to {target!r} would no longer be caught")
        self.assertFalse(flagged("README.md"), "a shipped file must not be flagged")

    def test_05_skill_links_and_anchors_resolve(self):
        files = json.loads((REPO / "skill-manifest.json").read_text(encoding="utf-8"))["files"]
        self.assertEqual({p.relative_to(REPO).as_posix() for p in SKILL_DOCS},
                         {name for name in files if name.endswith(".md")})
        entries = [p for p in SKILL_DOCS if p.name == "SKILL.md"]
        self.assertEqual(len(entries), 7)
        for entry in entries:
            linked = {(entry.parent / url.split("#")[0]).resolve() for url, _ in links(entry)
                      if url.startswith(("references/", "templates/"))}
            assets = {doc for doc in SKILL_DOCS if entry.parent in doc.parents and doc != entry}
            self.assertEqual(linked, assets, f"unreachable or missing resources for {entry.parent.name}")
        broken = []
        for doc in SKILL_DOCS:
            for target, _ in links(doc):
                resolved = _resolve_skill_link(doc, target)
                if resolved is None:
                    continue
                dest, anchor = resolved
                if not dest.exists():
                    broken.append(f"{doc.relative_to(REPO)} -> {target}")
                elif _missing_anchor(dest, anchor):
                    broken.append(f"{doc.relative_to(REPO)} -> {target} (missing anchor #{anchor})")
        self.assertEqual(broken, [], f"broken skill links/anchors: {broken}")

    def test_06_no_stale_cli_flags_in_skills(self):
        bare_only = re.compile(r"dfs-cli\s+check\s+--only\b")
        hits = []
        for doc in SKILL_DOCS:
            rel = doc.relative_to(REPO).as_posix()
            for lineno, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
                if "--max-stale-commits" in line:
                    hits.append(f"{rel}:{lineno}: removed flag --max-stale-commits")
                if bare_only.search(line):
                    hits.append(f"{rel}:{lineno}: dfs-cli check --only requires --mode ci|pre-commit")
        self.assertEqual(hits, [], f"stale dfs-cli flags found: {hits}")

    def test_07_no_harness_coupling_or_numbered_tracks(self):
        banned_literals = (
            "~/.config/dfs/standards",
            "delegate_task",
            "invoke_subagent",
            "system-monitor",
            "toolsets=",
        )
        numbered_track = re.compile(r"\bTrack[- ]?(?:0|1\.5|1|2|3|S/M|L)\b")
        hits = []
        for doc in SKILL_DOCS:
            rel = doc.relative_to(REPO).as_posix()
            for lineno, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
                for tok in banned_literals:
                    if tok in line:
                        hits.append(f"{rel}:{lineno}: banned coupling token {tok!r}")
                m = numbered_track.search(line)
                if m:
                    hits.append(f"{rel}:{lineno}: numbered/ghost track label {m.group(0)!r}")
        self.assertEqual(hits, [], f"portability/track violations found: {hits}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
