<div align="center">

# Defensive Skills (DFS)

**9 Orthogonal Markdown Skills for AI Coding Agents · Semantic Decisions + Invisible Mechanical Gates**

[![Version](https://img.shields.io/badge/version-v5.0.0-blue?style=flat-square)](https://github.com/ROM4n2/defensive-skills/releases)
![Skills](https://img.shields.io/badge/skills-9%20Orthogonal-teal?style=flat-square)
![Context Budget](https://img.shields.io/badge/context%20budget-%3C%3D%20120%20Lines-6e40c9?style=flat-square)
[![Runtime](https://img.shields.io/badge/runtime-defensive--cli-orange?style=flat-square)](https://github.com/ROM4n2/defensive-cli)
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)

[简体中文](README.md) | **English**

</div>

> [!NOTE]
> Since v4.1 the skills own the **semantic layer** only: intent routing, problem decomposition, root-cause reasoning, security boundaries, and irreversible-operation confirmation.
> Test receipts, protected paths, diff budgets, skip markers, and leak scanning all belong to
> [**`defensive-cli`**](https://github.com/ROM4n2/defensive-cli) (Go single binary `dfs-cli` v5.0+), enforced by its Git and Stop hooks —
> there is no state machine to maintain, no file whitelist to declare, and no exit-code table to memorise.

---

## Architecture & Progressive Disclosure

```mermaid
flowchart TD
    L0["L0 Intent Routing (&lt; 1,500 tokens)<br/>Compound Precedence: debug -&gt; spec -&gt; plan -&gt; exec -&gt; review"]

    L0 --> Auto["Auto-Routed (Core Engineering Loop)<br/>dfs-spec · dfs-plan · dfs-exec · dfs-debug · dfs-review"]
    L0 --> Slash["Slash / Explicit (Governance &amp; Ops)<br/>dfs-repo · dfs-ship · dfs-handoff · dfs-interview"]

    Auto --> Lazy["Lazy-Loaded Assets<br/>references/ &amp; templates/"]
    Slash --> Lazy

    Lazy --> Runtime["dfs-cli Invisible Gate<br/>run · check · handoff · receipt · install · inspect"]
```

---

## Division of Labour

| Layer | Owns | Never Owns |
|---|---|---|
| **Skills (this repo)** | Intent routing, decomposition, root-cause reasoning, security boundaries, irreversible-operation confirmation | Runtime state, file whitelists, exit-code branch tables |
| **Independent acceptance (CI / Verifier)** | Execute repository acceptance criteria against a candidate, reporting the tested SHA and result | Promote the Builder’s quick receipt or authorize a merge |
| **`dfs-cli`** | `dfs-cli run` (`--filter` / `--fresh` / `--acceptance`) tree-hash receipt, `dfs-cli check` progressive gates, `dfs-cli receipt`, `dfs-cli inspect`, `dfs-cli handoff`, `dfs-cli install` | Semantic judgement, architecture trade-offs, review verdicts |

**Daily rule**: use `dfs-cli run <target>` for fast feedback, then run bare `dfs-cli run` before ending a turn with changes to refresh Stop's tree-hash receipt. A passing targeted run does not guarantee that receipt. Fix failures, never skip tests or change the gate to force a pass, and report failure once the host's retry limit is reached.

---

Ordinary `dfs-cli run` is local feedback, not acceptance or permission to merge. Report semantic review and independent acceptance separately. Probe actual CLI help before using acceptance flags; use the repository’s existing acceptance command or trusted CI on older versions. See [acceptance evidence](dfs-review/references/acceptance.md).

## Install & Verify

Prerequisites: Git, Python 3.11+.

### Install the skills

```bash
git clone https://github.com/ROM4n2/defensive-skills.git
cd defensive-skills

# Preview the install plan (no disk writes)
python install.py --target ~/.claude/skills --dry-run

# Install into a harness skills directory
python install.py --target ~/.claude/skills          # Claude Code
python install.py --target ~/.agents/skills          # Codex / OpenCode / Pi / generic agents

# Options: --pack core|all (core installs 8 engineering skills without dfs-interview; default all = 9),
#          --mode copy|link (copy on Windows, link on Unix), --force (replace existing dirs)
# Explicit workflow skills (dfs-repo/dfs-ship/dfs-handoff/dfs-interview) are best invoked via /slash or direct request;
# clients without disable-model-invocation rely on their explicit descriptions to avoid accidental auto-triggers.
```

**Installation integrity.** Start from a reviewed checkout or a release tag obtained
from a trusted source. Before any destination write (including `--dry-run` and `--pack core`),
the installer checks all nine skill roots, the complete file inventory and SHA-256 hashes.
Unknown, missing or changed files, unexpected directories and source links (including Windows
junctions) are rejected. `--force` cannot bypass verification. Installation never regenerates the
manifest or executes bundled skill scripts. The manifest checks consistency, not authenticity:
it cannot establish trust if the source and manifest are both compromised.
Copy mode installs the verified bytes; link mode points to a mutable checkout and is verified
only at installation time. Prefer copy for isolation. Do not run untrusted checkout code or
refresh the manifest to bypass a verification failure. Maintainers may run
`python skill_integrity.py --refresh` after reviewing intentional skill changes and commit the
manifest together with them. SSOT sync regenerates it; CI detects stale manifests.

### Install the gates (optional, recommended)

Download the platform Go binary from [defensive-cli Releases](https://github.com/ROM4n2/defensive-cli/releases/latest), verify `SHA256SUMS`, and place it on `PATH` (or install with Go):

```bash
go install github.com/ROM4n2/defensive-cli/cmd/dfs-cli@latest

dfs-cli install --dry-run          # preview: overlay pre-commit hook forwarding your existing hooks
# Choose the command for your host:
dfs-cli install --agent claude     # Claude Code Stop hook
dfs-cli install --agent pi         # Pi project extension (dfs-cli v5.0+, dfs-stop/1)
```

After trusting the project extension, reload extensions or restart the Pi session. Skills and gates are installed separately; see [Pi setup and verdicts](dfs-repo/references/bootstrap.md#pi-stop-integration).

### Run the repository self-check

```bash
python -m pytest tests/ -q
dfs-cli check --mode ci
```

---

## Skill catalogue (9)

> [!IMPORTANT]
> All 9 skills are standalone Tier-A skills with no hard external dependency. With `dfs-cli` installed the mechanical gates activate automatically; without it the skills still work standalone.

| Skill | Purpose |
|---|---|
| `dfs-debug` | Root-cause diagnosis from physical evidence: reproducible failures, profiling, data races, slow SQL, and incident triage. |
| `dfs-exec` | Implement a locked contract, contract-first TDD, or a pure refactor with a minimal diff and a verified end to every turn. |
| `dfs-handoff` | Reconcile git state with the test receipt, atomically rotate `.dfs/handoff.md`, and emit a compact continuation card. |
| `dfs-interview` | Strictly read-only 1v1 technical interview drills and Socratic system-design defence. |
| `dfs-plan` | Read-only repo audit that locks interfaces, the test list, and one verification target per milestone before any edit. |
| `dfs-repo` | Repository governance: overlay hook installation, codebase mapping, worktree pruning, and gate codification. |
| `dfs-review` | Strictly read-only semantic diff review, physical claim verification, and test-authenticity audit. |
| `dfs-ship` | Zero-downtime migrations (5-pattern DDL self-audit), dependency upgrade risk analysis, and semantic releases. |
| `dfs-spec` | Problem framing/sharpening, requirements clarification, architecture trade-off stress-testing, external research, and ADRs. |

---

## Repository Layout

- [`install.py`](install.py): installs the 9 skills into any harness skills directory (`link` / `copy`).
- [`scripts/sync_from_ssot.py`](scripts/sync_from_ssot.py): one-way sync from the upstream SSOT with LF normalisation, leak scan, and `dfs-cli check --mode ci`.
- [`scripts/README.md`](scripts/README.md): script notes — no gate scripts are vendored in this repository.
- [`tests/`](tests/): regression tests for README/tree consistency, documentation links, and the sync script.

---

## License

MIT — see [`LICENSE`](LICENSE).
