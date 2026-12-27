"""Exercise both documented CLI capabilities with real commands and isolated Git checkouts.

Invoked explicitly by the acceptance-compatibility CI matrix; requires installed dfs-cli.
This checks the CLI contract used by the skills, not model compliance with their prose.
"""

import json
import os
from pathlib import Path
import shutil
import subprocess

import pytest


def run(repo, argv, code=0, *, input_text=None):
    env = {
        **os.environ,
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
    }
    result = subprocess.run(
        argv, cwd=repo, env=env, text=True, encoding="utf-8", errors="replace",
        capture_output=True, timeout=45, input=input_text,
    )
    output = result.stdout + result.stderr
    assert result.returncode == code, (argv, result.returncode, output)
    return output


def git(repo, *args):
    return run(repo, ["git", *args]).strip()


def write_test_config(repo, quick, acceptance):
    # Both commands are committed. Resolve pytest at runtime, never embed the host venv.
    for command in (quick, acceptance):
        assert not any(Path(arg).is_absolute() for arg in command), command
    (repo / ".dfs.toml").write_text(
        f"[tests]\ncommand = {json.dumps(quick)}\n"
        f"acceptance_command = {json.dumps(acceptance)}\n",
        encoding="utf-8",
    )


@pytest.fixture
def candidate(tmp_path):
    builder = tmp_path / "builder with spaces \u6d4b\u8bd5"
    builder.mkdir()
    quick = ["pytest", "-q", "-p", "no:cacheprovider", "test_quick.py"]
    acceptance = [*quick, "test_acceptance.py"]
    write_test_config(builder, quick, acceptance)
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


def verify_pi_and_stop_contract(repo, cli):
    extension = repo / ".pi" / "extensions" / "dfs-cli.ts"
    install = [cli, "install", "--agent", "pi"]
    run(repo, [*install, "--dry-run"])
    assert not extension.exists()
    run(repo, install)
    assert extension.is_file()
    assert "[DFS-PI]" in extension.read_text(encoding="utf-8")
    assert git(repo, "status", "--porcelain") == ""

    tracked_file = repo / "subject.py"
    original = tracked_file.read_bytes()
    tracked_file.write_bytes(original + b"\n# unverified edit\n")
    stop = [cli, "check", "--mode", "stop"]
    receipt = repo / ".git" / "dfs-state.json"
    assert not receipt.exists()
    assert "1 passed" in run(repo, [cli, "run", "test_quick.py"])
    assert not receipt.exists(), "targeted Python tests do not write a Stop receipt"
    run(repo, stop, code=1)
    assert "1 passed" in run(repo, [cli, "run"])
    assert receipt.is_file()
    run(repo, stop)
    tracked_file.write_bytes(original)


def test_documented_acceptance_path(candidate, tmp_path):
    builder, sha, acceptance = candidate
    cli = shutil.which("dfs-cli")
    assert cli, "compatibility job must install its pinned CLI"
    profile = os.environ["DFS_ACCEPTANCE_PROFILE"]
    assert profile in {"stable", "acceptance", "pi", "current", "go-v5"}
    assert ("--acceptance" in run(builder, [cli, "run", "--help"])) == (profile != "stable")
    assert ("--require-acceptance" in run(builder, [cli, "check", "--help"])) == (profile != "stable")
    if profile in {"pi", "current", "go-v5"}:
        verify_pi_and_stop_contract(builder, cli)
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

    if profile in {"current", "go-v5"}:
        verify_noninteractive_child_stdin(builder, cli)
    if profile == "go-v5":
        verify_go_v5_skill_contracts(builder, cli)


def verify_go_v5_skill_contracts(repo, cli):
    extension = (repo / ".pi" / "extensions" / "dfs-cli.ts").read_text(encoding="utf-8")
    assert "--pi-hook" in extension and "dfs-stop/1" in extension
    run(repo, [cli, "check", "--mode", "ci", "--only", "map-status"])
    receipt_md = run(repo, [cli, "receipt", "--markdown"])
    assert "scope" in receipt_md.lower() or "tree" in receipt_md.lower()
    run(repo, [cli, "inspect", "--events"])
    state = repo / ".git" / "dfs-state.json"
    if state.exists():
        state.unlink()
    filtered = run(repo, [cli, "run", "test_quick.py", "--filter", "test_quick"])
    assert "targeted" in filtered.lower()
    assert not state.exists(), "--filter targeted run must not write a Stop receipt"


def verify_noninteractive_child_stdin(repo, cli):
    test_file = repo / "test_stdin_contract.py"
    command = ["pytest", "-q", "-s", "-p", "no:cacheprovider", test_file.name]
    write_test_config(repo, command, command)
    test_file.write_text(
        "import sys\n\ndef test_child_stdin():\n    assert sys.stdin.read() == ''\n",
        encoding="utf-8",
    )
    git(repo, "add", ".dfs.toml", test_file.name)
    git(repo, "commit", "-m", "stdin fixture")
    commands = ([cli, "run"], [cli, "run", "--acceptance"])
    for argv in commands:
        assert "1 passed" in run(repo, argv, input_text="must not reach the test\n")

    test_file.write_text("def test_child_stdin():\n    input('required: ')\n", encoding="utf-8")
    for argv in commands:
        assert "EOFError" in run(repo, argv, code=1, input_text="must not reach the test\n")
    run(repo, [cli, "check", "--require-acceptance"], code=1)
