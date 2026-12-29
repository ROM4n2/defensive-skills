# Defensive Skills (DFS)

[简体中文](README.md) · **English**

[![Latest release](https://img.shields.io/badge/version-v5.1.0-blue?style=flat-square)](https://github.com/ROM4n2/defensive-skills/releases)
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)

Seven on-demand engineering skills for coding agents. **Clear, low-risk work with an existing reliable check can proceed without loading a skill.** Host permissions and repository gates still apply.

This branch describes the seven-skill candidate. The badge links to the published release. Older host rules may still require skill loading or repeated checks. Installing the pack leaves those rules in place.

## When a skill helps

- For wording changes across two files, check that no program consumes the text and inspect the diff.
- If a test already reproduces a local defect, fix it and check the same behavior. Prefer a failing regression first for an uncovered bug. TDD is optional unless requested or required by the project.
- For ACP integration, distinguish driving an agent from calling a model. Check existing adapters and available SDKs before deciding what product logic to implement.
- A one-line authorization change can affect every user. Check allowed, denied and unauthorized paths and require independent acceptance of the candidate.

## Skill catalogue (7)

| Skill | Purpose |
|---|---|
| `dfs-spec` | Clarify goals, assess risk and decide which solutions to reuse. |
| `dfs-exec` | Sequence implementation for a settled goal or execute an approved plan. A plan-only request stays read-only. |
| `dfs-debug` | Diagnose failures, races and performance regressions with discriminating evidence. |
| `dfs-review` | Review an existing change or claim read-only. Detect vacuous tests, false passes and acceptance gaps. |
| `dfs-repo` | Maintain repositories, worktrees, hooks and gates on request. |
| `dfs-ship` | Assess or perform dependency upgrades, migrations and releases. |
| `dfs-handoff` | Save or resume work across sessions on request. |

Hosts can discover skills by name and description. Each entry links directly to its specialized resources. There is no prescribed sequence. The former `dfs-plan` splits design decisions into spec and implementation planning into exec. Existing plans remain usable. When a choice depends on upstream evidence, identify the observation that resolves it and continue unaffected work. See the [Fog of War example](dfs-exec/SKILL.md). The engineering pack no longer includes `dfs-interview`.

## Verification responsibilities

**Global and repository policies** govern permission and enforcement. **Skills** identify the behavior that needs evidence. The optional [defensive-cli](https://github.com/ROM4n2/defensive-cli) selects, executes, reuses or widens checks according to configuration. Skills work standalone. Installing them leaves hooks unchanged. See [host integration](dfs-repo/references/bootstrap.md).

Reuse evidence that still covers the candidate and conditions. A targeted pass cannot issue a Stop receipt. Where required, the executor runs `dfs-cli run` when the final tree lacks a valid receipt. Unknown scope or a missing baseline may trigger full verification. Sensitive changes need [independent acceptance](dfs-review/references/acceptance.md) for the candidate. Local checks and read-only review have separate scopes.

## Install and upgrade

Obtain and review the intended revision from a trusted source before running code. The installer needs Python 3.11+. Substitute your host's skills directory, for example `~/.claude/skills`. Its parent must exist.

```bash
git clone https://github.com/ROM4n2/defensive-skills.git
cd defensive-skills
python skill_integrity.py
python install.py --target ~/.agents/skills --mode copy --dry-run
python install.py --target ~/.agents/skills --mode copy
```

- Default installation, `--pack core`, `--pack all` and `--tier A` deliver the same seven skills. Windows defaults to copying verified bytes. Other platforms default to links into the mutable checkout, verified only during installation.
- Existing entries are preserved by default. Review local changes before using `--force` to replace matching entries. Retired plan and interview directories receive a warning and remain untouched. Check actual host discovery after upgrading.
- Distributors loading a clone directly should pin the reviewed revision and run `python skill_integrity.py` separately. Cloning does not invoke the installer. Maintain skill content in this repository.

The [installer](install.py) checks every root, directory and file against the [SHA-256 manifest](skill-manifest.json) before writing. Missing, extra or modified files and source links including Windows junctions are rejected. Preview and forced replacement enforce the same checks. Hashes establish consistency only. Trust in the source must be established separately.

## Maintenance

After reviewing intentional changes, run `python skill_integrity.py --refresh` and verify with `python skill_integrity.py`. Commit the manifest with the skills. Investigate unexplained drift before refreshing. The [repository tests](tests/) and installer preview run independently.

```bash
python -m pytest tests/ -q
dfs-cli check --mode ci
```
