# Defensive Skills (DFS v4.0)

[中文](README.md)

9 orthogonal Markdown skills for coding agents, paired with `dfs-cli` deterministic gates and repository hygiene checks.

## Install and verify

Prerequisites: Git and Python 3.11+.

```bash
git clone https://github.com/ROM4n2/defensive-skills.git
cd defensive-skills
python install.py --target <your-skills-dir>
python scripts/check_repo_hygiene.py
python scripts/check_repo_structure.py
```

Installer options: `--mode copy|link`, `--force`, `--dry-run`.

## Skill catalogue (9)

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

## Repository gates

- [`scripts/check_repo_hygiene.py`](scripts/check_repo_hygiene.py): Checks file size caps, module line budgets, hardcoded host paths, merge conflict markers, and AST syntax.
- [`scripts/check_repo_structure.py`](scripts/check_repo_structure.py): Checks import cycles, fanout, function length, nesting depth, class size, and stub markers.
- [`scripts/README.md`](scripts/README.md): Documentation for shipped gate scripts.

## License

MIT; see [`LICENSE`](LICENSE).
