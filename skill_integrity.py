"""Validate the exact bundled skill payload against a trusted release manifest.

Hashes detect drift relative to the manifest; they do not authenticate its source.
The entire pack is checked before installation, including the unselected skills.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import stat
from pathlib import Path, PurePosixPath

EXPECTED_SKILLS = (
    "dfs-debug", "dfs-exec", "dfs-handoff", "dfs-interview",
    "dfs-plan", "dfs-repo", "dfs-review", "dfs-ship", "dfs-spec",
)
MANIFEST = "skill-manifest.json"
SCHEMA = 1


class IntegrityError(ValueError):
    """The payload cannot be verified against the selected release."""


def entry_kind(path: Path) -> str:
    info = path.lstat()
    # Junctions and other reparse points are not necessarily is_symlink() on Windows.
    if stat.S_ISLNK(info.st_mode) or (
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    ):
        raise IntegrityError(f"link/reparse point is not allowed: {path.name}")
    if stat.S_ISDIR(info.st_mode):
        return "directory"
    if stat.S_ISREG(info.st_mode):
        return "file"
    raise IntegrityError(f"non-regular entry is not allowed: {path.name}")


def expected_directories(files: set[str]) -> set[str]:
    return {parent.as_posix() for name in files for parent in PurePosixPath(name).parents
            if parent != PurePosixPath(".")}


def inventory(root: Path) -> dict[str, Path]:
    entries = {p.name: p for p in root.iterdir() if p.name.casefold().startswith("dfs")}
    if set(entries) != set(EXPECTED_SKILLS):
        raise IntegrityError("unexpected or missing skill root(s): "
                             + ", ".join(sorted(set(entries) ^ set(EXPECTED_SKILLS))))
    files: dict[str, Path] = {}
    directories: set[str] = set()

    def walk(path: Path) -> None:
        name = path.relative_to(root).as_posix()
        if entry_kind(path) == "directory":
            directories.add(name)
            for child in sorted(path.iterdir()):
                walk(child)
        else:
            files[name] = path

    for skill in EXPECTED_SKILLS:
        if entry_kind(entries[skill]) != "directory":
            raise IntegrityError(f"skill root must be a directory: {skill}")
        walk(entries[skill])
        if f"{skill}/SKILL.md" not in files:
            raise IntegrityError(f"missing required {skill}/SKILL.md")
    if directories != expected_directories(set(files)):
        raise IntegrityError("unexpected empty directory in skill payload")
    return files


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for name, value in pairs:
        if name in result:
            raise IntegrityError(f"duplicate manifest key: {name}")
        result[name] = value
    return result


def read_manifest(root: Path) -> dict[str, str]:
    path = root / MANIFEST
    if entry_kind(path) != "file":
        raise IntegrityError("manifest is not a regular file")
    doc = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    if (not isinstance(doc, dict) or set(doc) != {"schema", "files"}
            or type(doc["schema"]) is not int or doc["schema"] != SCHEMA
            or not isinstance(doc["files"], dict) or not doc["files"]):
        raise IntegrityError("invalid skill manifest schema")
    files = doc["files"]
    if any(not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value)
           for value in files.values()):
        raise IntegrityError("invalid SHA-256 in manifest")
    return files


def verified_payload(root: Path) -> dict[str, bytes]:
    """Return verified bytes, not paths to re-read later in copy mode."""
    expected = read_manifest(root)
    actual = inventory(root)
    if set(expected) != set(actual):
        raise IntegrityError("unexpected or missing skill file(s): "
                             + ", ".join(sorted(set(expected) ^ set(actual))))
    contents = {}
    for name, path in sorted(actual.items()):
        if entry_kind(path) != "file":
            raise IntegrityError(f"not a regular file: {name}")
        data = path.read_bytes()
        if digest(data) != expected[name]:
            raise IntegrityError(f"SHA-256 mismatch: {name}")
        contents[name] = data
    return contents


def write_manifest(root: Path) -> None:
    """Explicit maintainer operation; never invoked by the installer."""
    files = {name: digest(path.read_bytes()) for name, path in sorted(inventory(root).items())}
    payload = json.dumps({"schema": SCHEMA, "files": files}, indent=2, sort_keys=True) + "\n"
    out = root / MANIFEST
    if (out.exists() or out.is_symlink()) and entry_kind(out) != "file":
        raise IntegrityError("manifest destination is not a regular file")
    out.write_bytes(payload.encode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Check or explicitly refresh the skill manifest.")
    parser.add_argument("--refresh", action="store_true",
                        help="maintainer only: write new hashes after reviewing source changes")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    try:
        if args.refresh:
            write_manifest(root)
        print(f"Verified {len(verified_payload(root))} skill files")
    except (ValueError, OSError) as exc:
        parser.exit(2, f"[ERR] Skill integrity verification failed: {exc}\n")


if __name__ == "__main__":
    main()
