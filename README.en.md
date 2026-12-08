<div align="center">

# Defensive Skills (DFS v4.0)

**9 Orthogonal Markdown Skills for AI Coding Agents · Progressive Disclosure & Deterministic Governance**

[![Version](https://img.shields.io/badge/version-v4.0.1-blue?style=flat-square)](https://github.com/ROM4n2/defensive-skills/releases/tag/v4.0.1)
![Skills](https://img.shields.io/badge/skills-9%20Orthogonal-teal?style=flat-square)
![Context Budget](https://img.shields.io/badge/context%20budget-%3C%3D%20120%20Lines-6e40c9?style=flat-square)
[![Runtime](https://img.shields.io/badge/runtime-defensive--cli-orange?style=flat-square)](https://github.com/ROM4n2/defensive-cli)
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)

[简体中文](README.md) | **English**

</div>

> [!NOTE]
> **Progressive Disclosure + Deterministic Execution**: Every skill's `SKILL.md` stays within 120 lines, loading `references/` and `templates/` lazily on demand. When paired with [**`ROM4n2/defensive-cli`**](https://github.com/ROM4n2/defensive-cli) (`dfs-cli` v4.0+), workflow rules upgrade from soft prompt guidance to exit-code-enforced hard gates.

---

## Architecture & Progressive Disclosure

```mermaid
flowchart TD
    L0["L0 Intent Routing (&lt; 1,500 tokens)<br/>Compound Precedence: debug -&gt; spec -&gt; plan -&gt; exec -&gt; review"]

    L0 --> Auto["Auto-Routed (Core Engineering Loop)<br/>dfs-spec · dfs-plan · dfs-exec · dfs-debug · dfs-review"]
    L0 --> Slash["Slash / Explicit (Governance &amp; Ops)<br/>dfs-repo · dfs-ship · dfs-handoff · dfs-interview"]

    Auto --> Lazy["Lazy-Loaded Assets<br/>references/ &amp; templates/"]
    Slash --> Lazy

    Lazy --> Runtime["defensive-cli (dfs-cli) Enforcement<br/>.dfs/ledger.json · Scope Guard · Tree-Bound Gate · Fail-Closed Hooks"]
```

---

## Two Operating Modes

| Dimension | Standalone Mode (Soft Governance) | Full Paired Mode (`dfs-cli` v4.0+ Runtime) |
|---|---|---|
| **Supported Clients** | Claude Code / Codex / OpenCode / Antigravity with zero external binaries | Any CLI-capable coding agent + [`defensive-cli`](https://github.com/ROM4n2/defensive-cli) on `PATH` |
| **Contract & State** | Session-scoped workflow discipline and templates | Persistent `.dfs/ledger.json` state machine (`passes: false` default-fail) with archive rotation |
| **Scope Guard** | Agent self-checks against the locked plan | `dfs-cli gate` enforces `files_allow` across `<base_sha>..HEAD` and worktree; exits `2` on drift |
| **Anti-False-Green** | Requires running tests and pasting raw output | `HEAD^{tree}` content-bound receipts + reachable `eval-pass --commit`; escalates with exit `3` at `rework_limit` |
| **Hooks & Anti-Leak** | Prompt-level hygiene rules | `dfs-cli repo init` installs fail-closed `overlay`/`owned` Git hooks + `leak-check` |

---

## Installation & Verification

Prerequisites: Git and Python 3.11+.

### Install via [`install.py`](install.py) (Recommended)

```bash
git clone https://github.com/ROM4n2/defensive-skills.git
cd defensive-skills

# Preview installation without modifying disk
python install.py --target ~/.claude/skills --dry-run

# Install into your agent's skills directory
python install.py --target ~/.claude/skills          # Claude Code
python install.py --target ~/.agents/skills          # Codex / OpenCode / universal agents

# Options: --mode copy|link (copy default on Windows, link on Unix), --force (overwrite existing)
```

### Manual Drop-In Installation

Copy all 9 `dfs-*` directories from the repository root into:
- Claude Code: `.claude/skills/` (project) or `~/.claude/skills/` (global)
- Codex / universal agents: `.agents/skills/` (project) or `~/.agents/skills/` (global)

### Verify Repository Gates

```bash
python -m pytest tests/ -q
python scripts/check_repo_hygiene.py
python scripts/check_repo_structure.py
```

---

## Skill catalogue (9)

> [!IMPORTANT]
> All 9 skills are standalone Tier-A skills with zero external dependencies; installing [`defensive-cli`](https://github.com/ROM4n2/defensive-cli) automatically enables hard exit-code enforcement.

| Skill | Purpose |
|---|---|
| `dfs-debug` | Diagnose and fix reproducible failures, stack traces, failing tests, performance bottlenecks, SQL slow queries, data races, and production incidents. |
| `dfs-exec` | Implement approved features or locked plans, write contract-first tests (TDD), or perform pure structural refactoring with mechanical gates. |
| `dfs-handoff` | Reconcile git status and `.dfs/ledger.json`, rotate `.dfs/handoff.md`, and emit a compact continuation card. |
| `dfs-interview` | Conduct a strictly read-only 1v1 technical interview mock drill and Socratic system-design defense. |
| `dfs-plan` | Audit the repository read-only and lock an implementation contract (file whitelist, interfaces, test list, verification commands) before editing code. |
| `dfs-repo` | Initialize repository governance and chained local anti-leak hooks, onboard unfamiliar codebases, prune leftover worktrees/branches, and codify mechanical gates. |
| `dfs-review` | Run a strictly read-only semantic diff review, verify audit claims with physical evidence, or coordinate a bounded multi-domain audit. |
| `dfs-ship` | Plan zero-downtime database schema migrations (Expand/Contract and DDL lint), assess dependency upgrade breaking changes, and execute semantic releases. |
| `dfs-spec` | Clarify ambiguous requirements, stress-test architecture proposals and trade-offs, research external libraries/APIs, and record ADRs in `docs/adr/`. |

---

## Repository Gates

- [`scripts/check_repo_hygiene.py`](scripts/check_repo_hygiene.py): Checks file size caps, module line budgets, hardcoded host paths, merge conflict markers, pure LF line endings, and AST syntax.
- [`scripts/check_repo_structure.py`](scripts/check_repo_structure.py): Checks import cycles, fanout, function length, nesting depth, class size, and stub markers.
- [`scripts/README.md`](scripts/README.md): Documentation for shipped gate scripts.

---

## License

MIT; see [`LICENSE`](LICENSE).
