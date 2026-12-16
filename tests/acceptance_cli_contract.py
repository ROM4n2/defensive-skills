"""Exercise both documented CLI capabilities with real commands and isolated Git checkouts.

Invoked explicitly by the acceptance-compatibility CI matrix; requires installed dfs-cli.
This checks the CLI contract used by the skills, not model compliance with their prose.
"""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


def run(repo, argv, code=0):
    env = {
        **os.environ,
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
    }
    result = subprocess.run(
        argv, cwd=repo, env=env, text=True, encoding="utf-8", errors="replace",
        capture_output=True, timeout=45,
    )
    output = result.stdout + result.stderr
    assert result.returncode == code, (argv, result.returncode, output)
    return output


def git(repo, *args):
    return run(repo, ["git", *args]).strip()


@pytest.fixture
def candidate(tmp_path):
    builder = tmp_path / "builder"
    builder.mkdir()
    quick = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_quick.py"]
    acceptance = [*quick, "test_acceptance.py"]
    (builder / ".dfs.toml").write_text(
        f"[tests]\ncommand = {json.dumps(quick)}\n"
        f"acceptance_command = {json.dumps(acceptance)}\n",
        encoding="utf-8",
    )
    (builder / "subject.py").write_text(
        "def label(items):\n    return items[0] if items else 'empty'\n", encoding="utf-8",
    )
    for filename, name, sample, expected in (
        ("test_quick.py", "quick", ["hello"], "hello"),
        ("test_acceptance.py", "acceptance", [], "empty"),
    ):
        (builder / filename).write_text(
            f"from subject import label\n\ndef test_{name}():\n"
            f"    assert label({sample!r}) == {expected!r}\n", encoding="utf-8",
        )
    git(builder, "init")
    git(builder, "config", "user.name", "DFS Test")
    git(builder, "config", "user.email", "dfs-test@example.invalid")
    git(builder, "add", ".")
    git(builder, "commit", "-m", "candidate")
    sha = git(builder, "rev-parse", "HEAD")
    return builder, sha, acceptance


def test_documented_acceptance_path(candidate, tmp_path):
    builder, sha, acceptance = candidate
    cli = shutil.which("dfs-cli")
    assert cli, "compatibility job must install its pinned CLI"
    profile = os.environ["DFS_ACCEPTANCE_PROFILE"]
    assert profile in {"stable", "acceptance"}
    assert ("--acceptance" in run(builder, [cli, "run", "--help"])) == (profile == "acceptance")
    assert ("--require-acceptance" in run(builder, [cli, "check", "--help"])) == (profile == "acceptance")
    assert "1 passed" in run(builder, [cli, "run"])
    assert (builder / ".git" / "dfs-state.json").is_file()

    verifier = tmp_path / "verifier"
    git(tmp_path, "clone", "--no-local", str(builder), str(verifier))
    git(verifier, "checkout", "--detach", sha)
    assert git(verifier, "rev-parse", "HEAD") == sha
    assert git(verifier, "status", "--porcelain") == ""
    receipt = verifier / ".git" / "dfs-state.json"
    assert not receipt.exists(), "Builder's receipt must not follow the candidate"

    if profile == "stable":
        # No new flags: the Verifier runs the approved repository command directly.
        assert "2 passed" in run(verifier, acceptance)
        assert not receipt.exists(), "direct execution must not be claimed as a CLI receipt"
        return

    # A quick pass from the Verifier itself still does not qualify.
    assert "1 passed" in run(verifier, [cli, "run"])
    check = [cli, "check", "--require-acceptance"]
    assert "no acceptance receipt matches" in run(verifier, check, code=1)
    verify = [cli, "run", "--acceptance"]
    assert "2 passed" in run(verifier, verify)
    assert "has a local acceptance receipt" in run(verifier, check)

    # A new candidate fails acceptance while its quick checks stay green.
    (verifier / "subject.py").write_text(
        "def label(items):\n    return items[0] if items else 'regression'\n", encoding="utf-8",
    )
    git(verifier, "add", "subject.py")
    git(verifier, "-c", "user.name=DFS Test", "-c", "user.email=dfs-test@example.invalid",
        "commit", "-m", "new failing candidate")
    assert git(verifier, "rev-parse", "HEAD") != sha
    assert "no acceptance receipt matches" in run(verifier, check, code=1)
    assert "test_acceptance.py::test_acceptance" in run(verifier, verify, code=1)
    assert "1 passed" in run(verifier, [cli, "run"])
    assert "no acceptance receipt matches" in run(verifier, check, code=1)
