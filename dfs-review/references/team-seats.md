# Multi-Domain Audit Mode: Exception-Only 2–3 Specialist Seats (`references/team-seats.md`)

Load this reference **ONLY** when a single-axis `dfs-review` Evaluator cannot cover the diff because the change spans **`>= 2` orthogonal specialist surfaces** (e.g., SQL migration + concurrency + UI state) or the user explicitly requests a multi-domain audit.

> **Do NOT invoke by default after `dfs-exec`.** Pass the `Test-Evidence Manifest` and `{mechanical_gates_status}` to every active seat so seats skip mechanical lint/structure checks and hunt cross-domain defects only.

---

## 1. Pruned Seat Selection (Max 2–3 Active Seats) & Required Skip Receipts

Scan changed files first and skip every absent artifact class. **Required Skip Receipt (MUST)**: Name the absent artifact class for every skipped seat (e.g. `skipped dba-optimizer: no SQL or migration files in diff` — never vague prose like "not relevant").

- No SQL / migrations / data model -> **SKIP `dba-optimizer`**
- No UI components / DOM / client state -> **SKIP `frontend-architect`**
- No hot loops / allocations / memory-level locks -> **SKIP `perf-profiler`**
- No user-facing API / CLI / UX journey -> **SKIP `product-ux`**
- No timeouts / retries / external network boundaries -> **SKIP `sre-resilience`**

| Seat | Base Agent Hint | Primary Claim (`Owns`) |
|---|---|---|
| Product & UX | `product-ux` | Real need, journey friction, human-readable error recovery |
| Frontend & State | `frontend-architect` | Render cost, offline/reconnect, **client-state races** |
| Database & Storage | `dba-optimizer` | Index coverage, `EXPLAIN`, **transaction / lock scope** |
| Perf & Concurrency | `perf-profiler` | **Memory data races**, hot allocations, **measured lock contention** |
| Code Quality | `code-reviewer` | Semantic Red Cards 6–10, Reuse Ladder, secret/boundary leaks |
| SRE & Availability | `sre-resilience` | Timeouts, bounded retries, failure containment, resource limits |

### Dispatch, Read-Scope Disclosure & Ownership Rules
- **Runtime-neutral dispatch**: Dispatch active seats concurrently with read-only permissions via your runtime's native subagent tool (the `Owns` column defines the job, never a specific agent name). On clients without subagent dispatch, run each active seat sequentially in-thread and mark the report **`SINGLE-CONTEXT FALLBACK`**.
- **Read-scope disclosure (not restriction)**: Declare the target diff upfront; every seat MUST list all files + line ranges it read and give a one-line reason for any outside-target read. A finding with zero reads behind it is suspect.
- **One Concept, One Owner**: Client-state races belong to `frontend-architect`; memory-level races belong to `perf-profiler`. Transaction scope belongs to `dba-optimizer`; measured mutex contention belongs to `perf-profiler`. A cross-check seat may report, but synthesis folds it into the owning seat's line. If a seat reports outside its `Owns` column, flag an unowned surface explicitly.

---

## 2. Phase 1.5: Independent Skeptic Read on P0/P1 (MUST)

Before synthesis, verify every **P0 and P1** finding with an independent read-only skeptic check: *"Try to refute `<finding + file:line + failure scenario>` by reading the actual code. If unreachable, explain why."*
- Refutation fails -> label **`CONFIRMED`**.
- Refutation succeeds or scenario is unreachable -> label **`PLAUSIBLE`** (keep visible in report, NEVER allow `PLAUSIBLE` alone to carry a P0 blocker verdict).
- P2 findings are not skeptic-checked -> label **`UNVERIFIED`**.
- Route any disputed `PLAUSIBLE` or actionable `UNVERIFIED` finding through [references/verify.md](verify.md) before writing remediation code.

---

## 3. Phase 2 & Phase 3: Severity Triage & Strict Collapse Rule (MUST)

- **P0 (Blocker)**: Data corruption, deadlock/data race, secret leak, broken core user flow.
- **P1 (Critical)**: Missing index on hot query, unhandled network timeout, goroutine/resource leak, misleading failure state.
- **P2 (Improvement)**: Guard-clause flattening, minor allocation trim, clarity polish.

### Strict Collapse Rule (`M < N`)
Because specialist seats overlap by construction (e.g., one missing index hits `dba-optimizer`, `perf-profiler`, and `sre-resilience`), printing raw seat output inflates defect counts:
- **One underlying defect -> one finding**: Merge duplicates into one entry naming **all** proposing seats, keeping the **highest** proposed severity and the single most concrete failure scenario.
- **Checkable invariant**: Collapsed finding count `M` MUST be **strictly less than** raw seat finding count `N` whenever overlap occurred; record both `M` and `N` in the header (if `M == N`, confirm explicitly that zero duplicate defects existed across seats).
- Every proposal adding new code or a dependency MUST include a **Reuse Ladder Check** (see `dfs-spec/references/grill.md`).

---

## 4. Multi-Domain Synthesis Report Schema & Example

```markdown
# Multi-Domain Audit Report: [Target Component]

**Date**: [YYYY-MM-DD] | **Scope / PR**: [Diff Path] | **Mode**: [Parallel Seats | SINGLE-CONTEXT FALLBACK]
**Seats Dispatched (`<= 3`)**: <list>
**Seats Skipped (Artifact Evidence)**: <seat>: <absent artifact class>
**Findings**: <M> collapsed from <N> raw seat findings
**Read Scope**: <per seat: files + line ranges; outside-target reads + 1-line reason>

### Critical Findings (P0 / P1)
- **[perf-profiler, code-reviewer]** [CONFIRMED]: `pkg/sync/walker.go:132` and `:188` walk each input file twice without caching parsed headers, doubling I/O per batch.
  - *Impact*: Linear latency regression at scale.
  - *Skeptic Verdict*: CONFIRMED — both call sites invoke `os.ReadFile` on the same path.

### Improvements (P2)
- **[code-reviewer]** [UNVERIFIED]: Nested `if` in `pkg/sync/archive.go:64` can flatten to a guard clause.

### Consensus Action Plan (Ordered)
1. Cache parsed header structs in `walker.go` before the second pass.
2. Add regression benchmark verifying single-read pass count.

### Reuse Ladder Check
- **[Proposal]**: In-memory header cache -> covered by stdlib `map[string]Header`; zero new dependencies.
```
