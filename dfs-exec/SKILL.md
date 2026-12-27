---
name: dfs-exec
description: "Load ONLY when executing an already-locked plan/contract (from dfs-plan) or performing a pure behavior-preserving structural refactor. Enforces minimal diffs, test-first RED->GREEN discipline, bare `dfs-cli run` Stop receipts, and risk-based cold read-only review. (For unsettled behavior: use dfs-spec; for changes needing a contract: use dfs-plan; for known localized bugs: use dfs-debug.)"
license: MIT
metadata:
  version: 4.3.0
  platforms: linux, macos, windows
  hermes:
    tags: [execution, tdd, refactoring, warm-loop, orchestration]
    related_skills: [dfs-plan, dfs-review, dfs-debug]
    mcp_tools: [context7]
---

# DFS-EXEC: Warm Milestone Loop, TDD & Pure Refactor

Execute a locked contract (Inline Contract or a Track L milestone spec) in a **warm single-agent prefix-cached loop**, enforcing test-first implementation, behavior-preserving refactoring, escalation-only parallel workers, and a terminal read-only `dfs-review` when required by scope or risk.

```text
[Branch + Contract Lock] -> [Warm Loop: TDD / Pure Refactor] -> [bare dfs-cli run]
                                                                        |
                     (host retry limit / same failure twice) -> [stop & report]
                                                                        | (green)
                                                                        v
                                                    [Cold review if required; independent acceptance at merge]
```

## [MUST] Inline Iron Laws (Non-Negotiable — Apply Even Before Loading Mode Refs)

1. **Branch Isolation**: Run `git branch --show-current` before the first edit. NEVER commit implementation work on `main`/`master` (only explicit user-authorized `release` or `docs-bookkeeping`). Use an isolated `<type>/<slug>` branch.
2. **Minimal Necessary Diff & Protected Paths**: Touch only what the contract requires. Never refactor unrelated files, and never edit `.github/workflows/**`, `.dfs.toml`, hook configuration, or lockfiles. `dfs-cli check --mode stop` guards those paths in the background — if it blocks, revert the out-of-scope edit instead of negotiating with the gate.
3. **Contract Lock**: Lock `Interfaces`, `Test List`, and the `dfs-cli run <target>` verification path before modifying source files. Track-3 high-risk surfaces (schema migrations, security/gate logic, irreversible external writes) require explicit human confirmation before edits.
   - **External SSOT Pre-Read**: If the locked plan declares `reference_artifacts`, read those files in full BEFORE editing any dependent file (never implement from prose summaries alone).
   - **Conditional Lazy Load**: Only when `reference_artifacts` includes visual/UI mockups (e.g., `.html` design files), load [references/ui-parity.md](references/ui-parity.md) before editing UI milestones.
4. **TDD (Contract-First)**: Lock failing contract tests and observe an initial RED baseline before implementing new or changed behavior. NEVER delete failing tests, weaken assertions, or insert skip markers (`@pytest.mark.skip`, `@unittest.skip`, `t.Skip(`) — the stop gate rejects newly added markers, and the structure gate flags empty `test_*` bodies as `[VACUOUS_TEST]`. Run a targeted anti-fake-green probe on unexpected first-run green or the 4 high-risk classes + numeric SSOT ([references/tdd.md](references/tdd.md)).
5. **Pure Refactor**: Verify the full test suite is GREEN with exact pass count `N` before AND after refactoring. NEVER add, delete, rename, or modify tests/assertions during a pure refactor, and NEVER mix behavioral changes or features into refactoring commits. Flatten conditionals into Guard Clauses (`<= 2` levels) ([references/refactor.md](references/refactor.md)).
6. **Verification Loop (End of Every Turn)**: Execute sequential milestones in one warm thread (never spawn micro-task subagents for sequential steps). Use `dfs-cli run <target>` for milestone feedback. Whenever the worktree has changes, run bare `dfs-cli run` before ending the turn to refresh the Stop receipt. It must exit `0` with a quoted pass count and zero newly skipped tests. Honor repo-local linters/`AGENTS.md` first (fallback: `~/.config/dfs/standards/<lang>.md` for untouched local rules); verify unfamiliar APIs via `context7`.
7. **Hard Stop & Escalation**: STOP in-thread brute-forcing and read [references/orchestrate.md](references/orchestrate.md) + [templates/tdd-builder-prompt.md](templates/tdd-builder-prompt.md) when any of these fire: the same milestone fails after **2** distinct fix attempts; work genuinely splits into **independent behavioral responsibilities that require coordination**; or the Stop integration reports its retry limit (host-specific) and tells you to stop. On a terminal Stop directive, do not edit files again — report the blocker to the user. Context saturation, compaction, or session interruption is **not** an escalation trigger: resume in-thread from `git status` + the plan file.
8. **Review decision at the PR boundary**: Follow the [dfs-review routing](../dfs-review/SKILL.md). Cold read-only review is required for risky, ambiguous, or cross-surface changes, and whenever repository policy requires it. A clearly bounded low-risk change can stay in one thread: inspect the final diff and report the targeted check and bare Stop receipt without calling it an independent review. For a required review, pass the receipt and diff scope; any post-review edit invalidates the verdict and requires re-verification and a fresh review. All merge candidates still need exact-SHA repository CI or independent Verifier acceptance; Builder checks are not merge authorization.
9. **Plan Scope Drift**: A completed plan is closed. A bounded low-risk follow-up on one existing behavior surface, with no new interface, contract, or dependency may proceed directly on the user's explicit target. If scope expands, use [the routing table](../dfs-plan/SKILL.md#choose-the-entry-by-risk-and-scope) to settle any unresolved outcome with `dfs-spec` or lock the expanded contract with `dfs-plan` — never silently expand the current one.

---

## Mode Reference Routing

| Work Mode | Load On Demand |
|---|---|
| Contract-first TDD, dead-test guards, quantity bounds, tiered runners, Acceptance Recipes A–E | [references/tdd.md](references/tdd.md) |
| Pure structural refactoring, deletion test, seam-first splitting, post-move mock reachability | [references/refactor.md](references/refactor.md) |
| Repeated failure or independent responsibilities requiring coordination, worktree merge & pitfalls | [references/orchestrate.md](references/orchestrate.md) + [templates/tdd-builder-prompt.md](templates/tdd-builder-prompt.md) |
| UI milestone driven by mockup artifacts | [references/ui-parity.md](references/ui-parity.md) |

---

## CLI Surface You Actually Need

- **Verify**: `dfs-cli run <target>` and `dfs-cli run [target] --filter <pattern>` (cross-language single-test filter) provide targeted feedback without updating the Stop receipt (failing same-tree runs still invalidate stale receipts; native zero-test runs block). A successful bare `dfs-cli run` records the current tree's receipt under the repository's configured strategy (full suite, `fast_command`, `scopes`, Go/Node/Python `impact`, `cache`, or `resume`); use `dfs-cli run --fresh` to bypass selection/cache. Neither is independent acceptance.
- **Inspect & receipts**: `dfs-cli receipt [--markdown]` prints read-only receipt scope, provenance (`executed`/`reused`), and terminal `CLI notices`; `dfs-cli inspect --events` reads bounded local friction events (works even when `.dfs.toml` fails to parse).
- **Non-interactive runner**: Configured child commands for `dfs-cli run` and `dfs-cli run --acceptance` receive EOF on stdin, even if the caller pipes data. Pass deterministic fixtures via files or arguments. If the check requires interactive input, report it as failed/blocked; do not count EOF as success, bypass the gate, or treat a quick run as acceptance.
- **Gate**: `dfs-cli check --mode stop|pre-commit|ci|pre-push` — normally invoked by hooks/CI, not by hand. Exit codes are binary (`0` allow / `1` block); every block prints `[BLOCK]` + `[NEXT]`.
- **Never**: hand-edit `.dfs.toml`, hooks, or CI config to turn a gate green; never `--no-verify` a commit.

---

## [ANTI] Common Rationalizations & Anti-Patterns

| Rationalization | Real Hazard | Defensive Guard (MUST) |
|---|---|---|
| *"I'll spawn a fresh builder + reviewer for every 20-line step."* | 10x prefix-cache thrashing and lost context. | Run cohesive milestones in one warm thread; dispatch once at the PR boundary when the review routing requires it. |
| *"Tests passed, so I can skip the final `dfs-cli run`."* | The Stop hook blocks the turn anyway; unverified work ships if the hook is absent. | Run `dfs-cli run` yourself at the end of every turn with a dirty worktree. |
| *"The gate is wrong; I'll patch `.dfs.toml` or the hook."* | Silently disables the safety net for every future change. | Fix the code or revert the out-of-scope edit; config changes require explicit user approval. |
| *"The same milestone failed twice; let me try one more quick hack in-thread."* | Context-rot spin loop drains budget repeating dead hypotheses. | Two failed attempts is a hard stop: read `references/orchestrate.md`. |
| *"The test failed, so I'll weaken the assertion or add a skip marker."* | Reward hacking masks real regressions. | Zero tolerance for assertion weakening or newly skipped tests; fix production code. |
| *"While refactoring this function, I'll also add a small feature."* | Conflated diffs ruin bisect and break behavior preservation. | Keep refactoring commits strictly behavior-preserving with exact test count `N`. |
| *"The reviewer spotted a bug; I'll let the reviewer subagent patch it."* | Destroys independent read-only verification. | `dfs-review` only reports; main thread patches, then re-verifies and re-reviews. |

---

## Checkable Completion Criterion

- Branch verified non-`main`/`master`; diff contains only contract-required files (plus user-approved additions), with zero protected-path edits.
- Bare `dfs-cli run` exited `0` with quoted pass counts and zero newly skipped tests (for pure refactor: exact test count `N` and assertions conserved).
- Applicable Acceptance Recipes A–E executed for DB, state-machine, UI/chart, human-artifact, or numeric-SSOT surfaces.
- When required by the review routing, cold read-only `dfs-review` returned `CLEAN PASS` or accepted `APPROVED WITH NOTES` on the current `HEAD`; otherwise record the scoped final diff check without claiming an independent review.
