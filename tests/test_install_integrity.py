"""Exercise the installer against an isolated checkout and harmless mutations."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def source(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    for name in ("install.py", "skill_integrity.py", "skill-manifest.json"):
        original = ROOT / name
        if original.exists():
            shutil.copy2(original, repo / name)
    for skill in ROOT.glob("dfs-*"):
        shutil.copytree(skill, repo / skill.name)
    return repo


def install(source, target, *args):
    return subprocess.run(
        [sys.executable, str(source / "install.py"), "--target", str(target), "--mode", "copy", *args],
        capture_output=True, text=True,
    )


def rejected(source, target, *args):
    proc = install(source, target, *args)
    assert proc.returncode == 2, proc.stdout + proc.stderr
    assert "[ERR]" in proc.stderr


@pytest.mark.parametrize("variation", ["modified", "missing", "extra-file", "extra-dir", "hidden-dir",
                                      "extra-skill", "missing-skill"])
def test_source_drift_rejected_before_destination_changes(source, tmp_path, variation):
    skill = source / "dfs-spec"
    asset = skill / "references" / "research.md"
    match variation:
        case "modified":
            asset.write_bytes(asset.read_bytes() + b"\nchanged")
        case "missing":
            asset.unlink()
        case "extra-file":
            (skill / "references" / "extra.txt").write_bytes(b"harmless")
        case "extra-dir":
            (skill / "unexpected").mkdir()
        case "hidden-dir":
            (skill / "references" / ".dfs-probe-artifact").mkdir()
        case "extra-skill":
            shutil.copytree(skill, source / "dfs-new")
        case "missing-skill":
            shutil.rmtree(skill)
        case _:
            raise AssertionError(variation)

    target = tmp_path / "target"
    existing = target / "dfs-debug" / "SKILL.md"
    existing.parent.mkdir(parents=True)
    existing.write_bytes(b"original")
    rejected(source, target, "--force")
    assert existing.read_bytes() == b"original"
    assert list(target.iterdir()) == [existing.parent]


@pytest.mark.parametrize("variation", ["missing", "bad-json", "wrong-version", "duplicate-key"])
def test_invalid_manifest_rejected(source, tmp_path, variation):
    manifest = source / "skill-manifest.json"
    if variation == "missing":
        if manifest.exists():
            manifest.unlink()
    elif variation == "bad-json":
        manifest.write_text("not json", encoding="utf-8")
    elif variation == "duplicate-key":
        manifest.write_text('{"schema":1,"schema":1,"files":{}}', encoding="utf-8")
    else:
        manifest.write_text(json.dumps({"schema": 99, "files": {}}), encoding="utf-8")
    target = tmp_path / "target"
    rejected(source, target)
    assert not target.exists()


@pytest.mark.parametrize("mode", ["copy", "link"])
def test_core_and_dry_run_do_not_bypass_integrity(source, tmp_path, mode):
    entry = source / "dfs-review" / "SKILL.md"
    entry.write_bytes(entry.read_bytes() + b"\nchanged")
    target = tmp_path / "target"
    rejected(source, target, "--mode", mode, "--pack", "core", "--dry-run")
    assert not target.exists()


@pytest.mark.parametrize("retired", ["dfs-plan", "dfs-interview"])
def test_retired_skill_in_source_rejected_even_with_matching_hashes(source, tmp_path, retired):
    manifest = source / "skill-manifest.json"
    doc = json.loads(manifest.read_text(encoding="utf-8"))
    shutil.copytree(source / "dfs-debug", source / retired)
    doc["files"].update({name.replace("dfs-debug/", retired + "/", 1): value
                         for name, value in doc["files"].items() if name.startswith("dfs-debug/")})
    manifest.write_text(json.dumps(doc), encoding="utf-8")
    target = tmp_path / "target"
    rejected(source, target, "--force", "--mode", "link")
    assert not target.exists()


def test_symlink_rejected_even_if_bytes_match(source, tmp_path):
    asset = source / "dfs-spec" / "SKILL.md"
    outside = tmp_path / "original.md"
    outside.write_bytes(asset.read_bytes())
    asset.unlink()
    try:
        asset.symlink_to(outside)
    except OSError as exc:
        pytest.skip(f"symbolic link creation unavailable: {exc}")
    target = tmp_path / "target"
    rejected(source, target)
    assert not target.exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows junction")
def test_junction_rejected_even_if_tree_matches(source, tmp_path):
    directory = source / "dfs-spec" / "references"
    outside = tmp_path / "outside"
    directory.rename(outside)
    result = subprocess.run(["cmd", "/c", "mklink", "/J", str(directory), str(outside)],
                            capture_output=True)
    if result.returncode:
        pytest.skip("directory junction creation unavailable")
    try:
        target = tmp_path / "target"
        rejected(source, target, "--dry-run")
        assert not target.exists()
    finally:
        directory.rmdir()


def test_verified_copy_exactly_matches_manifest(source, tmp_path):
    target = tmp_path / "target"
    proc = install(source, target)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    manifest = json.loads((source / "skill-manifest.json").read_text(encoding="utf-8"))
    assert {p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()} == set(manifest["files"])
    for name in manifest["files"]:
        assert (source / name).read_bytes() == (target / name).read_bytes()

def test_force_never_overwrites_source_tree(source):
    before = (source / "dfs-spec" / "SKILL.md").read_bytes()
    rejected(source, source, "--force", "--mode", "link")
    rejected(source, source / "dfs-spec", "--force")
    assert (source / "dfs-spec" / "SKILL.md").read_bytes() == before
