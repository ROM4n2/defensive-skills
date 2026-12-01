# DFS-PLAN Worked Examples (`references/plan-example.md`)

Loaded on demand by `dfs-plan/SKILL.md`. Illustrates **Track S/M (Inline Contract)** and **Track L (JSON Ledger Contract)**.

---

## Example 1: Track S/M — Inline Contract (Zero Plan Document)

Task: *"Add `verify-stop` exit-2 blocking to the ledger CLI."*

```markdown
### Inline Contract: M1 (`verify-stop` hook) [Mode: AFK] [Eval: required]
- **Branch**: `feat/dfs-cli-verify-stop` | **Anchor**: `AGENTS.md`
- **Files Allow**: `src/dfs_cli/ledger.py`, `tests/test_ledger_verify_stop.py`
- **Interfaces**:
  - Consumes: `load_ledger(workdir)` (`src/dfs_cli/ledger.py:62`), `_git_dirty_files(workdir)` (`src/dfs_cli/ledger.py:188`)
  - Produces: `cmd_verify_stop(args) -> int` (`0` clean/passed, `2` dirty/in-progress unpassed)
- **Test List**:
  1. Clean pending tree -> exit 0
  2. Dirty worktree + `passes: false` -> exit 2 (`1` under `--ci`)
  3. Corrupt `.dfs/ledger.json` -> fail-closed exit 2
- **Verify (`test_cmd`)**: `python -B -m unittest -v tests/test_ledger_verify_stop.py`
- **Gate (`gate_cmd`)**: `python -B scripts/check_repo_hygiene.py`
```

Notice: zero micro-task prompt scaffolds, zero multi-step checkboxes, zero standalone markdown plan files created.

---

## Example 2: Track L — `contract.json` & `.dfs/ledger.json` Handshake

When delivering across `>= 2` subsystems (e.g., SQLite store + Go service layer + client FFI):
1. Write a lean milestone contract matching `templates/plan-schema.md` (including `Fog of War`, `Deferred Gap Register`, and `Deviation Table`).
2. Emit structural `contract.json` containing only `branch`, `gate_cmd`, `rework_limit`, and `milestones[]` (`id`, `files_allow`, `test_cmd`, `risk_tags`, `eval_required`).
3. Initialize `.dfs/ledger.json` (`passes: false` default-fail):
   ```bash
   dfs-cli ledger init --spec-json contract.json
   ```
4. Hand off directly to `dfs-exec` to execute sequentially in one warm thread (escalating to parallel workers only if `dfs-cli gate` returns `exit 3` or genuinely disjoint subtrees justify concurrency).
