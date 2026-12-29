#!/usr/bin/env python3
"""Install the Defensive Skills into a harness skills directory.

The exact skill pack and every bundled file must match the release manifest before installation.

    python install.py --target ~/.codex/skills
    python install.py --target ~/.claude/skills --tier A
    python install.py --target ./vendor/skills --mode copy --dry-run

Exit codes: 0 installed, 2 bad usage/precondition, 3 refused to overwrite.
"""

from __future__ import annotations

import argparse
import os
import pathlib
import shutil
import sys

from skill_integrity import EXPECTED_SKILLS, verified_payload

REPO = pathlib.Path(__file__).resolve().parent


def default_mode() -> str:
    return "copy" if os.name == "nt" else "link"


def install_one(src: pathlib.Path, dest: pathlib.Path, mode: str, force: bool, dry_run: bool,
                payload: dict[str, bytes]) -> str:
    if dest.exists() or dest.is_symlink():
        if not force:
            return f"SKIP (exists, and no --force): {dest}"
        if not dry_run:
            shutil.rmtree(dest) if dest.is_dir() and not dest.is_symlink() else dest.unlink()
    if dry_run:
        return f"DRY would {mode} {src.name} -> {dest}"
    if mode == "link":
        try:
            os.symlink(src.resolve(), dest, target_is_directory=True)
            return f"LINK {dest}"
        except OSError as exc:  # Windows without developer mode, for instance
            print(f"  [WARN] symlink failed ({exc}); falling back to copy")
            mode = "copy"
    dest.mkdir()
    for name, data in payload.items():
        if name.startswith(src.name + "/"):
            out = dest / name.split("/", 1)[1]
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
    return f"COPY {dest}"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Install Defensive Skills into a harness skills directory")
    ap.add_argument("--target", required=True, help="harness skills directory (created if absent)")
    ap.add_argument("--pack", default="all", choices=["all", "core"],
                    help="all and core both install the seven engineering skills")
    ap.add_argument("--tier", default="all", choices=["all", "A", "B", "C"],
                    help="A: no prerequisites, B: needs a knowledge base, C: needs extra assets")
    ap.add_argument("--mode", default=default_mode(), choices=["link", "copy"])
    ap.add_argument("--force", action="store_true", help="replace an existing destination entry")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    if args.tier not in ("A", "all"):
        print(f"[ERR] no skills match tier {args.tier}", file=sys.stderr)
        return 2

    target = pathlib.Path(args.target).expanduser()
    if not target.parent.exists():
        print(f"[ERR] parent of --target does not exist: {target.parent}", file=sys.stderr)
        return 2
    # Never install into the source root or a bundled skill, even with --force.
    resolved_target = target.resolve()
    if resolved_target == REPO or any(
        resolved_target.is_relative_to(REPO / skill) for skill in EXPECTED_SKILLS
    ):
        print("[ERR] Installation target overlaps the source skill tree", file=sys.stderr)
        return 2
    try:
        payload = verified_payload(REPO)
    except (ValueError, OSError) as exc:
        print(f"[ERR] Skill integrity verification failed: {exc}", file=sys.stderr)
        return 2
    print(f"[OK] Verified {len(payload)} bundled skill files")
    if args.mode == "link":
        print("[WARN] Link mode points to the mutable checkout; verification is install-time only.")

    for name in ("dfs-plan", "dfs-interview"):
        old = target / name
        if old.exists() or old.is_symlink():
            print(f"[WARN] Retired entry left untouched: {old}. Check host discovery.", file=sys.stderr)

    print(f"DFS install -> {target}  ({len(EXPECTED_SKILLS)} skills, pack={args.pack}, tier={args.tier}, mode={args.mode}"
          f"{', dry-run' if args.dry_run else ''})")
    print("-" * 68)
    if not args.dry_run:
        target.mkdir(parents=True, exist_ok=True)
    refused = 0
    for name in EXPECTED_SKILLS:
        line = install_one(REPO / name, target / name, args.mode, args.force, args.dry_run, payload)
        refused += line.startswith("SKIP")
        print(f"  {line}")
    print("-" * 68)
    if refused and not args.force:
        print(f"  {refused} destination(s) already existed; re-run with --force to replace them")
    return 3 if refused and not args.force else 0


if __name__ == "__main__":
    raise SystemExit(main())
