#!/usr/bin/env python3
"""One-way SSOT sync, gate verification, and opt-in release helper for defensive-skills."""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

# Keep the pack definition shared with the installer and manifest tooling.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from skill_integrity import EXPECTED_SKILLS, write_manifest

IGNORED_NAMES = frozenset({"__pycache__", ".pytest_cache", ".mypy_cache", ".DS_Store"})

LEAK_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "local_path",
        re.compile(
            r"(?:[A-Za-z]:[/\\](?:Users|Code|WorkSpace|Desktop|Documents|Downloads|AppData)[/\\]"
            r"|/(?:Users|home)/[A-Za-z0-9._-]+/"
            r"|file:///(?:[A-Za-z]:|Users/|home/))",
        ),
    ),
    (
        "secret_token",
        re.compile(r"(?:AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|sk-[A-Za-z0-9]{20,})"),
    ),
)


def _is_ignored(path: Path) -> bool:
    return path.name in IGNORED_NAMES or path.suffix == ".pyc"


def normalize_lf(data: bytes) -> bytes:
    """Normalize CRLF/CR line endings to LF for UTF-8 text payloads."""
    if b"\x00" in data:
        return data
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return data
    return text.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")


def scan_leaks_in_tree(root: Path, skills: tuple[str, ...] = EXPECTED_SKILLS) -> list[str]:
    """Scan the 9 skill directories under root for local paths or secret tokens."""
    findings: list[str] = []
    for skill in skills:
        skill_dir = root / skill
        if not skill_dir.is_dir():
            continue
        for file_path in sorted(p for p in skill_dir.rglob("*") if p.is_file() and not _is_ignored(p)):
            findings.extend(_scan_file(file_path, root))
    return findings


def _scan_file(file_path: Path, root: Path) -> list[str]:
    try:
        text = file_path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []
    rel = file_path.relative_to(root).as_posix()
    hits: list[str] = []
    for idx, line in enumerate(text.splitlines(), 1):
        for label, pattern in LEAK_PATTERNS:
            if pattern.search(line):
                hits.append(f"[{label}] {rel}:{idx}")
    return hits


def validate_ssot(ssot: Path) -> None:
    """Verify SSOT exists and contains all 9 expected dfs-* skill directories."""
    if not ssot.is_dir():
        raise SystemExit(f"[FAIL] SSOT directory does not exist: {ssot}")
    missing = [name for name in EXPECTED_SKILLS if not (ssot / name / "SKILL.md").is_file()]
    if missing:
        raise SystemExit(f"[FAIL] SSOT missing required skill(s): {', '.join(missing)}")


def find_stale_skills(target: Path) -> list[Path]:
    """Return dfs-* directories in target that are not in EXPECTED_SKILLS."""
    expected = set(EXPECTED_SKILLS)
    return sorted(p for p in target.glob("dfs-*") if p.is_dir() and p.name not in expected)


def _copy_skill_dir(src_dir: Path, dst_dir: Path, dry_run: bool) -> int:
    copied = 0
    if not dry_run:
        if dst_dir.exists():
            shutil.rmtree(dst_dir)
        dst_dir.mkdir(parents=True, exist_ok=True)
    for item in sorted(src_dir.rglob("*")):
        if _is_ignored(item) or any(part in IGNORED_NAMES for part in item.parts):
            continue
        rel = item.relative_to(src_dir)
        out = dst_dir / rel
        if item.is_dir():
            if not dry_run:
                out.mkdir(parents=True, exist_ok=True)
            continue
        copied += 1
        if not dry_run:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(normalize_lf(item.read_bytes()))
    return copied


def sync_skills(ssot: Path, target: Path, dry_run: bool = False) -> dict[str, object]:
    """Copy the 9 expected skills from ssot to target and remove stale dfs-* dirs."""
    validate_ssot(ssot)
    leaks = scan_leaks_in_tree(ssot)
    if leaks:
        raise SystemExit("[FAIL] Leak scan failed in SSOT:\n" + "\n".join(leaks))

    stale = find_stale_skills(target)
    for stale_dir in stale:
        print(f"[{'DRY-RUN ' if dry_run else ''}REMOVE] {stale_dir.name}/")
        if not dry_run:
            shutil.rmtree(stale_dir)

    total_files = 0
    for skill in EXPECTED_SKILLS:
        count = _copy_skill_dir(ssot / skill, target / skill, dry_run=dry_run)
        total_files += count
        print(f"[{'DRY-RUN ' if dry_run else ''}SYNC] {skill}/ ({count} files)")

    return {"files": total_files, "removed": [d.name for d in stale]}


def _run_cmd(cmd: list[str], cwd: Path, label: str) -> None:
    print(f"[RUN] {label}: {' '.join(cmd)}")
    proc = subprocess.run(cmd, cwd=cwd)
    if proc.returncode != 0:
        raise SystemExit(f"[FAIL] {label} exited with code {proc.returncode}")


def run_gates(target: Path, cli_repo: Path | None) -> None:
    """Run the dfs-cli CI gate (hygiene, structure, map freshness, leak) and optional L1 eval."""
    if shutil.which("dfs-cli") is None:
        raise SystemExit("[FAIL] dfs-cli not found on PATH; install it before syncing.")
    _run_cmd(["dfs-cli", "check", "--mode", "ci"], target, "dfs-cli check --mode ci")
    if cli_repo is not None:
        eval_script = cli_repo / "evals" / "run_eval.py"
        if not eval_script.is_file():
            raise SystemExit(
                f"[FAIL] L1 eval script not found: {eval_script} "
                "(evaluation suites moved out of Go dfs-cli into dfs-eval)"
            )
        _run_cmd(
            [sys.executable, str(eval_script), "--level", "l1", "--skills-dir", str(target)],
            target,
            "L1 eval",
        )


def run_git_release(
    target: Path,
    branch: str | None,
    message: str | None,
    tag: str | None,
    push: bool,
    release_notes: Path | None,
) -> None:
    """Execute opt-in git stage, pre-commit gate, commit, tag, push, and gh release."""
    if branch:
        if not message:
            raise SystemExit("[FAIL] --branch requires --message for local commit")
        _run_cmd(["git", "checkout", branch], target, "git checkout")
        _run_cmd(["git", "add", "-A"], target, "git add")
        _run_cmd(["dfs-cli", "check", "--mode", "pre-commit"], target, "dfs-cli check --mode pre-commit")
        _run_cmd(["git", "commit", "-m", message], target, "git commit")
    if tag:
        _run_cmd(["git", "tag", "-fa", tag, "-m", f"defensive-skills {tag}"], target, "git tag")
    if push:
        if not branch:
            raise SystemExit("[FAIL] --push requires --branch")
        _run_cmd(["git", "push", "origin", branch], target, "git push branch")
        if tag:
            _run_cmd(["git", "push", "-f", "origin", tag], target, "git push tag")
    if release_notes is not None:
        if not tag:
            raise SystemExit("[FAIL] --release-notes requires --tag")
        _run_cmd(
            ["gh", "release", "create", tag, "--notes-file", str(release_notes)],
            target,
            "gh release create",
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Sync 9 dfs-* skills from SSOT and verify gates.")
    parser.add_argument("--ssot", required=True, type=Path, help="Path to upstream SSOT skills root.")
    parser.add_argument(
        "--target",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Target mirror repository root.",
    )
    parser.add_argument("--cli-repo", type=Path, default=None, help="Optional dfs-cli repo for L1 eval.")
    parser.add_argument("--dry-run", action="store_true", help="Preview sync and run leak scan only.")
    parser.add_argument("--branch", default=None, help="Opt-in: branch name for local commit.")
    parser.add_argument("--message", default=None, help="Opt-in: commit message.")
    parser.add_argument("--tag", default=None, help="Opt-in: annotated tag name (e.g. v4.0.0).")
    parser.add_argument("--push", action="store_true", help="Opt-in: push branch and tag to origin.")
    parser.add_argument("--release-notes", type=Path, default=None, help="Opt-in: release notes file.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    ssot = args.ssot.resolve()
    target = args.target.resolve()
    sync_skills(ssot, target, dry_run=args.dry_run)
    if args.dry_run:
        print("[DRY-RUN] Skipped disk writes and git operations.")
        return 0
    write_manifest(target)
    cli_repo = args.cli_repo.resolve() if args.cli_repo else None
    run_gates(target, cli_repo)
    run_git_release(target, args.branch, args.message, args.tag, args.push, args.release_notes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
