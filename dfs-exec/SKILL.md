---
name: dfs-exec
description: "Implement approved features or locked plans, write contract-first tests (TDD), or perform pure structural refactoring without changing external behavior; enforces mechanical gates and escalation-only parallel workers. NOT for requirements discovery or ADRs (use dfs-spec), pre-code repository planning (use dfs-plan), investigating unknown bugs or outages (use dfs-debug), or standalone code review (use dfs-review)."
license: MIT
metadata:
  version: 4.0.0
  platforms: linux, macos, windows
  hermes:
    tags: [execution, tdd, refactoring, mechanical-gate, warm-loop, orchestration]
    related_skills: [dfs-plan, dfs-review, dfs-debug]
    mcp_tools: [context7]
---

# DFS-EXEC: Warm Milestone Engine, TDD, Pure Refactor & Escalation

Execute locked contracts (Inline Contracts or `.dfs/ledger.json`) in a **warm single-agent prefix-cached loop**, enforcing test-first implementation, behavior-preserving refactoring, 0-token mechanical gates (`dfs-cli gate`), escalation-only parallel workers, and a terminal read-only `dfs-review`.

```text
[Branch + Contract Lock] -> [Warm Loop: TDD / Pure Refactor] -> [dfs-cli gate]
                                                                    |
                   (exit 3: rework_count >= 2 or disjoint subtrees) +--> [references/orchestrate.md]
                                                                    | (exit 0)
                                                                    v
                                          [Terminal dfs-review] -> [eval-pass + verify-stop]
```

## [MUST] Inline Iron Laws (Non-Negotiable — Apply Even Before Loading Mode Refs)

1. **Branch Isolation**: Run `git branch --show-current` before the first edit. NEVER commit implementation work on `main`/`master` (only explicit user-authorized `release` or `docs-bookkeeping`). Use an isolated `<type>/<slug>` branch.
2. **Contract Lock**: Lock `files_allow`, `Interfaces`, `Test List`, and `test_cmd`/`gate_cmd` before modifying source files. Track-3 high-risk surfaces (schema migrations, security/gate logic, irreversible external writes) require explicit human confirmation before edits.
   - **No-Ledger Bootstrap Guard**: If `.dfs/ledger.json` is absent on entry, **never skip the ledger**: for a chat-approved single-milestone task, bootstrap it first with `dfs-cli ledger init --milestones M1 --branch <branch> --files-allow <csv> --test-cmd "<cmd>"` before the first edit; for multi-milestone work, stop and route to `dfs-plan`.
   - **Active Plan & Deviation Table**: Resolve the Track L plan via `plan_file` in `.dfs/contract.json` (`.dfs/plans/...` pre-promotion, or `docs/plans/...` after M1 archival on the feature branch). Private `.dfs/plans/<YYYY-MM-DD>-<slug>.md` files are excluded from `files_allow` scope enforcement by `dfs-cli gate`, so during execution (including Red Card fixes introducing additive helpers/exports) you CAN and MUST backfill the `Deviation Table` inside `.dfs/plans/...` immediately without triggering `SCOPE_VIOLATION`; only tracked `docs/plans/...` files (after M1 archival) are subject to `files_allow`.
   - **External SSOT Pre-Read**: If the locked plan/contract declares `reference_artifacts`, read those files in full BEFORE editing any dependent file (never implement from prose summaries alone).
   - **Conditional Lazy Load**: Only when `reference_artifacts` includes visual/UI mockups (e.g., `.html` design files), load [references/ui-parity.md](references/ui-parity.md) before editing or gating UI milestones.
3. **TDD (Contract-First)**: Lock failing contract tests and observe an initial RED baseline before implementing new or changed behavior. NEVER delete failing tests, weaken assertions, or insert skip markers (`@pytest.mark.skip`, `t.Skip()`). Run a targeted anti-fake-green probe on unexpected first-run green or the 4 high-risk classes + numeric SSOT ([references/tdd.md](references/tdd.md)).
4. **Pure Refactor**: Verify the full test suite is GREEN with exact pass count `N` before AND after refactoring. NEVER add, delete, rename, or modify tests/assertions during a pure refactor, and NEVER mix behavioral changes or features into refactoring commits. Flatten conditionals into Guard Clauses (`<= 2` levels) ([references/refactor.md](references/refactor.md)).
5. **Warm Loop & Post-Commit Gate**: Execute sequential milestones in one warm thread (never spawn micro-task subagents for sequential steps). Always run `git commit` -> `dfs-cli gate --milestone <id>` (eliminating duplicate pre/post-commit runs so receipts record `dirty: false` bound to `HEAD^{tree}`; milestones stay `passes: false` until exit `0`). Honor repo-local linters/`AGENTS.md` first (fallback: `~/.config/dfs/standards/<lang>.md` for untouched local rules); verify unfamiliar APIs via `context7`.
6. **Hard Escalation (`exit 3` or Disjoint Subtrees)**: When `dfs-cli gate --milestone <id>` returns **`exit 3`** (`rework_count >= 2`) OR work genuinely splits across `>= 2` disjoint file subtrees, **STOP** in-thread brute-forcing immediately and read [references/orchestrate.md](references/orchestrate.md) + [templates/tdd-builder-prompt.md](templates/tdd-builder-prompt.md). Context saturation, compaction, or session interruption is **not** a cascade trigger — resume in-thread from `.dfs/ledger.json` via `dfs-cli ledger resume`.
7. **Terminal `dfs-review` & `dfs-cli verify-stop` Fallback**: Before PR/merge on production logic (`eval_required: true`), run **1** cold, strictly read-only Evaluator via `dfs-review` (handing it the `Test-Evidence Manifest` and gate status). For `CLEAN PASS`, record `dfs-cli ledger eval-pass --milestone <id> --verdict PASS --commit <audited_sha>`. For `APPROVED WITH NOTES`, take one mutually exclusive path:
   - **Accept as-is (Default)**: Yellow Cards are non-blocking; do NOT edit code. Record `dfs-cli ledger eval-pass --milestone <id> --verdict PASS --commit <audited_sha>` against the exact audited SHA and log Yellow Cards as optional follow-ups.
   - **Opt-in patch**: Any post-review code edit (even minor Yellow Card fixes) creates an unaudited commit and invalidates `APPROVED WITH NOTES`. **NEVER** pass an unaudited SHA to `dfs-cli ledger eval-pass`; re-run `dfs-cli gate` and dispatch a fresh cold `dfs-review` (incremental diff + affected contracts) on the new `HEAD` before recording `eval-pass --commit <new_sha>`.
   - **Risk-Tagged Milestones**: For milestones carrying `risk_tags`, include a 1-line leaf-mutation proof (`Mutated <symbol> -> RED`) in the pre-review summary.
   On clients without automatic Stop hooks, execute `dfs-cli verify-stop` explicitly before finishing (`exit 2` blocks unverified dirty stops).
8. **Sealed Ledger Rule**: A completed ledger (`N/N passed`) is sealed. A **direct `D1` fast-path** (skipping `dfs-plan`) is permitted ONLY when the user has explicitly specified the target files/goal AND the change is a small, non-architectural follow-up (`<= 3` files, zero new cross-module interfaces, contracts, or dependencies): run `dfs-cli ledger close` followed immediately by `dfs-cli ledger init --milestones D1 --files-allow ...`. Any multi-milestone follow-up, new interface/data contract, or underspecified request without user-locked file scope MUST re-enter `dfs-plan` to lock a delta contract. A post-seal delta contract creates a fresh `.dfs/ledger.json`, preserving the prior sealed ledger intact in `.dfs/archive/`; never hand-edit `.dfs/ledger.json` or `.dfs/contract.json` to append milestones.

---

## Mode Reference Routing

| Work Mode | Load On Demand |
|---|---|
| Contract-first TDD, dead-test guards, quantity bounds, tiered runners, Acceptance Recipes A–E | [references/tdd.md](references/tdd.md) |
| Pure structural refactoring, deletion test, seam-first splitting, post-move mock reachability | [references/refactor.md](references/refactor.md) |
| `exit 3` 2-fail escalation or `>= 2` disjoint parallel subtrees, worktree merge & pitfalls | [references/orchestrate.md](references/orchestrate.md) + [templates/tdd-builder-prompt.md](templates/tdd-builder-prompt.md) |

---

## Ledger & Gate CLI (`dfs-cli` over `.dfs/ledger.json`)

- Initialize: `dfs-cli ledger init --spec-json contract.json` (or `--milestones M1 --branch <b...> --files-allow ... --test-cmd "..." --gate-cmd "..."`)
- Start / Amend / Pause / Resume / Status: `dfs-cli ledger start|pause|resume|status`; amend with `dfs-cli ledger amend-scope --milestone <id> --add-files a,b`.
- Run 0-token gate: `dfs-cli gate --milestone <id>` (`0` pass, `1` gate/scope failure, `2` CLI/ledger error, **`3` escalation trigger at `rework_count >= 2`**)
- Record Evaluator pass: `dfs-cli ledger eval-pass --milestone <id> --verdict PASS --commit <sha>`
- Final stop check (hook or manual fallback): `dfs-cli verify-stop` (`0` clean/passed, `2` unverified dirty stop)

---

## [ANTI] Common Rationalizations & Anti-Patterns

| Rationalization | Real Hazard | Defensive Guard (MUST) |
|---|---|---|
| *"I'll spawn a fresh builder + reviewer for every 20-line step."* | 10x prefix-cache thrashing and lost context. | Run cohesive milestones in one warm thread; audit once at milestone/PR via `dfs-review`. |
| *"Tests passed (`exit 0`), so I can skip `dfs-cli gate` and acceptance checks."* | Green-suite blindness misses scope creep and SSOT drift. | Require `dfs-cli gate` (`exit 0`), applicable Acceptance Recipes A–E, and `eval-pass`. |
| *"The same milestone failed twice; let me try one more quick hack in-thread."* | Context-rot spin loop drains budget repeating dead hypotheses. | `dfs-cli gate` `exit 3` (`rework_count >= 2`) is a hard stop: read `references/orchestrate.md`. |
| *"The test failed, so I'll weaken the assertion or add a skip marker."* | Reward hacking masks real regressions. | Zero tolerance for assertion weakening or newly skipped tests; fix production code. |
| *"While refactoring this function, I'll also add a small feature."* | Conflated diffs ruin bisect and break behavior preservation. | Keep refactoring commits strictly behavior-preserving with exact test count `N`. |
| *"The reviewer spotted a bug; I'll let the reviewer subagent patch it."* | Destroys independent read-only verification. | `dfs-review` only reports; main thread patches. After cross-milestone Red Card fixes, run `dfs-cli gate --all` -> cold `dfs-review` -> `dfs-cli ledger eval-pass --all --verdict PASS --commit <sha>` -> `dfs-cli ledger close` (reserve `--force` strictly for aborted branches). |

---

## Checkable Completion Criterion

- Branch verified non-`main`/`master`; changes stay strictly within locked `files_allow` (or explicitly amended via `dfs-cli ledger amend-scope`).
- Targeted `test_cmd` and `dfs-cli gate --milestone <id>` exited `0` with quoted pass counts and zero newly skipped tests (for pure refactor: exact test count `N` and assertions conserved).
- Applicable Acceptance Recipes A–E executed for DB, state-machine, UI/chart, human-artifact, or numeric-SSOT surfaces.
- Terminal read-only `dfs-review` passed (`dfs-cli ledger eval-pass` recorded for `eval_required: true`) and `dfs-cli verify-stop` exited `0`.
