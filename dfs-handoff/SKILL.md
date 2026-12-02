---
name: dfs-handoff
description: "Wrap up a working session by reconciling git status and diff with .dfs/ledger.json, rotating .dfs/handoff.md to .dfs/handoff.prev.md, capturing confirmed session corrections, and emitting a compact continuation card under 100 tokens. NOT for repository maintenance or worktree pruning (use dfs-repo), writing code (use dfs-exec), code review (use dfs-review), or release tagging (use dfs-ship)."
license: MIT
metadata:
  version: 4.0.0
  platforms: linux, macos, windows
  hermes:
    tags: [handoff, session-end, continuation-card, state-reconciliation]
    related_skills: [dfs-exec, dfs-plan, dfs-repo]
    mcp_tools: []
---

# DFS-HANDOFF: Session Reconciliation, Rotation & Continuation Card

Close a working session cleanly by reconciling physical Git state with `.dfs/ledger.json` (when present), rotating `.dfs/handoff.md` -> `.dfs/handoff.prev.md`, writing a verified handoff header, and emitting a `<= 100`-token pointer-only continuation card.

> **Hard Boundaries (MUST)**:
> - Never auto-run repository maintenance (`dfs-repo` pruning) or `git push`.
> - All handoff state lives strictly inside the untracked Private Zone `.dfs/` (excluded via `.git/info/exclude`). Zero tracked project pollution, zero external note systems.
> - **Ledger-Optional**: When `.dfs/ledger.json` is absent (e.g., Track S/M or ad-hoc debugging), `dfs-cli handoff rotate` and `dfs-cli handoff verify` succeed cleanly and record `ledger_milestone: none`.

---

## The 5-Phase Session Wrap-Up Protocol

### Phase 1: Session Corrections Self-Scan
Scan the session for points where the user redirected approach, constraints, or conclusions:
- Explicit user directives or redirections already given in the session -> record directly as confirmed in `.dfs/handoff.md` and the continuation card's `Corrections` section without triggering another interactive confirmation round-trip.
- Unconfirmed inferences or open items -> write directly to `.dfs/handoff.md` (`Open Risks` / `Remaining`) rather than blocking handoff.
- Durable repository rule edits (e.g. tracked `AGENTS.md`) -> require explicit user confirmation before editing; otherwise note as a recommendation or write `none`.

### Phase 2: Ground-Truth Git & Ledger Reconciliation
Capture physical repository state (read-only):
1. `git branch --show-current`, `git rev-parse HEAD` (`head_sha`), `git status --short`, and `git diff --stat`.
2. Latest verified test/gate receipt (command, exit code, exact pass count — never invent or omit).
3. Run `dfs-cli ledger status` if `.dfs/ledger.json` exists. **Reconcile explicitly**: flag any dirty files outside the active milestone's `files_allow`, any unpassed active milestone, or `rework_count > 0`. Resolve any active Track L plan via `plan_file` in `.dfs/contract.json` (`.dfs/plans/...` before M1 promotion or `docs/plans/...` after archival). If `.dfs/ledger.json` is absent, set `ledger_milestone: none`.

### Phase 3: Atomic Rotation & `.dfs/handoff.md` Write
1. Run `dfs-cli handoff rotate` (rolls existing `.dfs/handoff.md` -> `.dfs/handoff.prev.md` if present, ensuring `.dfs/` exists and printing `head_sha`, `branch`, and `ledger_milestone`).
2. Write the updated `.dfs/handoff.md` using the header and structure in [templates/continuation-card.md](templates/continuation-card.md) — MUST include `head_sha`, `branch`, `ledger_milestone` (`<id>` or `none`), and `updated_at`, followed by completed work with receipts, remaining work, confirmed corrections, and open risks.

### Phase 4: Emit `<= 100`-Token Terminal Continuation Card
Render the compact card from [templates/continuation-card.md](templates/continuation-card.md) using **pointers only** (never inline raw logs or copy prose from `.dfs/handoff.md`):

| Card Section | Hard Cap | Discipline |
|---|---|---|
| 1. Breakpoint & Git State | `<= 5` lines | Branch, `head_sha`, test baseline receipt |
| 2. Completed vs Remaining | `<= 10` lines | One verb-led line per item |
| 3. Confirmed Corrections | `<= 5` lines | Concise user redirection + status, or `none` |
| 4. Pointers & Resume Prompt | `<= 3` pointers | Point only to `.dfs/handoff.md`, `.dfs/ledger.json`, and `dfs-cli ledger resume` |

### Phase 5: Physical Disk Verification (MUST)
Run `dfs-cli handoff verify` (`exit 0`) to confirm `.dfs/handoff.md` exists on disk, carries matching `head_sha` and `ledger_milestone`, and is excluded from Git tracking. Never assert artifacts landed without physical verification.

---

## [ANTI] Common Rationalizations & Anti-Patterns

| Rationalization | Real Hazard | Defensive Guard (MUST) |
|---|---|---|
| *"I'll paste the full test output and diff into the continuation card."* | Context bloat defeats the `<= 100`-token resumption budget. | Keep card strictly `<= 100` tokens (~75 words); point to `.dfs/handoff.md`. |
| *"No `.dfs/ledger.json` exists, so I can skip `.dfs/handoff.md`."* | Next session loses verified `head_sha`, dirty-tree state, and corrections. | Ledger is optional; rotate and write `.dfs/handoff.md` with `ledger_milestone: none`. |
| *"I'll overwrite `.dfs/handoff.md` directly without rotating."* | Erases the previous breakpoint if the new summary missed a nuance. | Always rotate previous `.dfs/handoff.md` -> `.dfs/handoff.prev.md` first. |
| *"Dirty files look fine, so I don't need to reconcile with `.dfs/ledger.json`."* | Next agent resumes on untracked scope drift or stale milestone state. | Explicitly reconcile `git status --short` against active ledger milestone and `rework_count`. |

---

## Checkable Completion Criterion

- `git status --short`, `head_sha`, test receipt, and `.dfs/ledger.json` (or `ledger_milestone: none`) physically reconciled.
- Prior `.dfs/handoff.md` rotated to `.dfs/handoff.prev.md` (if present) and new `.dfs/handoff.md` written with `head_sha` + `ledger_milestone` header.
- `dfs-cli handoff verify` exited `0` confirming disk presence, header parity, and Git exclusion.
- Terminal continuation card emitted at `<= 100` tokens with pointers only; zero maintenance/push side effects executed.
