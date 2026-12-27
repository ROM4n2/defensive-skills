# DFS-PLAN Worked Examples (`references/plan-example.md`)

Loaded on demand by `dfs-plan/SKILL.md`. Illustrates **Track S/M (Inline Contract)** and **Track L (Milestone Spec)**.

---

## Example 1: Track S/M — Inline Contract (Zero Plan Document)

Task: *"Make `dfs-cli run` reject a green run that executed zero test cases."*

```markdown
### Inline Contract: M1 (empty-run rejection) [Mode: AFK]
- **Branch**: `feat/dfs-cli-empty-run` | **Anchor**: `AGENTS.md`
- **Interfaces**:
  - Consumes: `loadConfig(root)` (`internal/config/config.go:44`), `worktreeDirtyEntries(root)` (`internal/git/git.go:188`)
  - Produces: `Run(opts Options) Result` (`ExitCode`: `0` verified, `1` block)
- **Test List**:
  1. Native runner executes 0 cases -> exit `1` with `[BLOCK] empty test run`
  2. Native runner executes N > 0 cases -> exit `0` and writes `<git-dir>/dfs-state.json`
  3. Target containing `;` or starting with `-` -> exit `1` before spawning a subprocess
- **Verify (`dfs-cli run <target>`)**: `./internal/run` (then bare `dfs-cli run` at turn end for the Stop receipt)
- **Blast Radius**: `internal/run/run.go`, `internal/run/run_test.go`
```

Notice: zero micro-task prompt scaffolds, zero multi-step checkboxes, zero standalone markdown plan files, and zero pre-declared whitelist — the two touched files are visible in `git status`.

---

## Example 2: Track L — Milestone Spec Handshake

When separately verifiable milestones need sequencing and coordination (e.g., SQLite store + Go service layer + client FFI):

1. Write a lean milestone spec matching [templates/plan-schema.md](../templates/plan-schema.md) (including `Fog of War`, `Deferred Gap Register`, and `Deviation Table`) to `.dfs/plans/<YYYY-MM-DD>-<slug>.md`.
2. Add `.dfs/plans/` to `.git/info/exclude` and confirm `git ls-files .dfs/` is empty.
3. Name one `dfs-cli run <target>` command per milestone. Example ladder:
   - `M1`: `dfs-cli run tests/test_store.py`
   - `M2`: `dfs-cli run ./internal/service/...`
   - `M3`: `dfs-cli run` (full suite, after the cross-layer wiring lands)
4. Hand off directly to `dfs-exec` to execute sequentially in one warm thread. Parallel workers are escalation-only: the same milestone failing twice, or independent responsibilities that need coordination.

The plan lives in one markdown file; progress lives in Git.
