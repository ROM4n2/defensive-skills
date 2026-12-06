---
name: dfs-plan
description: "Plan a feature or multi-file change by auditing the repository read-only and locking an implementation contract (file whitelist, interfaces, test list, verification commands) before editing code. NOT for open-ended ideation or architectural trade-off debates (use dfs-spec), writing production code (use dfs-exec), root-cause debugging (use dfs-debug), or code review (use dfs-review)."
license: MIT
metadata:
  version: 4.0.0
  platforms: linux, macos, windows
  hermes:
    tags: [planning, contract, repo-audit, milestones, ledger]
    related_skills: [dfs-spec, dfs-exec, dfs-review]
    mcp_tools: [context7]
---

# DFS-PLAN: Read-Only Repo Audit & Dual-Track Contract Gate

Audit the repository read-only and turn approved requirements into an executable contract sized to the change — without SDD markdown bloat or copy-pasted subagent prompt scaffolds.

> **Examples & Schema**: Worked Track S/M and Track L examples live in [references/plan-example.md](references/plan-example.md); the full Track L milestone contract schema lives in [templates/plan-schema.md](templates/plan-schema.md).

## [MUST] Contract-Before-Code & Track Sizing

**NO multi-file, interface, schema, or gate edit starts without a locked contract** (`files_allow`, public interfaces, Test List, and mechanical verification commands). Pick the lightest track that fits:

| Track | Scope | Plan Artifact | Ledger State |
|---|---|---|---|
| **Track S/M** (Single-surface, `<= 5` files) | Bugfix, single module, bounded feature | **Inline Contract** in chat (no markdown plan doc) | Optional `dfs-cli ledger init --milestones M1 ...` |
| **Track L** (`> 5` files, cross-layer, or schema/gate change) | Multi-milestone delivery | Lean milestone spec ([templates/plan-schema.md](templates/plan-schema.md)) | **Mandatory** `.dfs/ledger.json` (`passes: false` default-fail) |

> **Escalation Precedence**: Matching **any** Track L dimension (`> 5` files, cross-layer/cross-boundary edits, or architectural/schema/contract changes) escalates the task to **Track L**; file count alone only differentiates Track S vs. Track M when zero Track L criteria apply.

## [MUST] Single-Direction Pipeline & Inline Fork Resolution

- **Read-Only Planning**: Do NOT edit production source files during `dfs-plan`.
- **Resolve Single Forks Inline**: If repo inspection uncovers an unexpected single architectural fork, ask the user **one concise question** with a `-> Recommended` option inline, record the answer under `Decisions Closed`, and continue planning. Do **not** bounce back to `dfs-spec` unless fundamental requirements collapse.
- **Standards Fallback**: Honor repo-local linters, `AGENTS.md`, and `INVARIANTS.md` first. Consult `~/.config/dfs/standards/<lang>.md` **only** for touched languages lacking local rules.
- **Sealed Ledger Rule**: A completed ledger (`N/N passed`) is sealed. Direct `D1` (`dfs-cli ledger close` -> `dfs-cli ledger init --milestones D1`) is permitted ONLY for user-specified, non-architectural `<= 3`-file follow-ups; any multi-milestone, new interface/contract, or underspecified follow-up MUST re-enter `dfs-plan` to lock a delta contract.

---

## The 3-Phase Planning Protocol

### Phase 1: Read-Only Repo Audit & Symbol Verification
1. **Verify Physical Symbols**: Inspect target files, callers, and test harnesses directly via file-read and search tools; never guess file paths, signatures, or helper names.
2. **Verify External APIs**: When introducing or changing external library usage, query `context7` to verify exact version-compatible signatures.
3. **Locate Invariants Anchor**: Cite the repository's anchor (`AGENTS.md` / `CLAUDE.md` / `INVARIANTS.md`) by path — never copy-paste project rules into plans or briefs.

### Phase 2: Contract Formulation (Inline or Track L)
1. **Required Fields** (both Track S/M and Track L):
   - **Files Whitelist (`files_allow`)**: Exact Create / Modify / Test paths.
   - **Interfaces**: `Consumes:` (traced to physical `file:line`) and `Produces:` public signatures.
   - **Test List & Risk Tags**: Contract behaviors to test first, plus tags for high-risk classes (`corruption_dedupe`, `state_edge`, `error_class`, `human_parser`, `ssot_numeric`).
   - **Verification Commands**: Exact targeted `test_cmd` and repo mechanical `gate_cmd` (e.g., `check_repo_hygiene.py`, `pr_gate.py`).
   - **Branch**: Isolated `<type>/<slug>` (never `main`/`master` unless explicitly authorized `release` or `docs-bookkeeping`).
   - **Reference Artifacts (`reference_artifacts`, optional)**: Whenever non-lossy external artifacts exist, list their exact repo-relative paths so downstream execution reads the source artifact rather than relying on prose summaries.
2. **Track L Additions** ([templates/plan-schema.md](templates/plan-schema.md)):
   - Write pre-branch plan files strictly under `.dfs/plans/<YYYY-MM-DD>-<slug>.md` (excluded via `.git/info/exclude`) and reference via `"plan_file"` in `.dfs/contract.json`. NEVER create untracked `docs/plans/*` files or edit `docs/plans/README.md` while on `main`.
   - If the target repo archives Track L plans into tracked `docs/plans/`, add both `docs/plans/<name>.md` and `docs/plans/README.md` to M1 `files_allow` so `dfs-exec` promotes and indexes the plan atomically on the feature branch.
   - Slice into cohesive **Milestones** (one module or vertical slice per milestone — **never** 2–5 minute micro-tasks or copy-pasted prompt scaffolds).
   - If relaxing or waiving a mandatory clause of a committed ADR without amending the ADR file, include a `## ADR Waivers` block (`Waives: ADR-XXXX (<clause>) — <rationale>`) in `plan_file`.
   - Quarantine unresolved downstream unknowns in **Fog of War**; record deliberate deferrals in **Deferred Gap Register** (`gap | why deferred | trigger | owner`); backfill **Deviation Table** (`planned | actual | why`) immediately during execution inside private `.dfs/plans/<YYYY-MM-DD>-<slug>.md` (excluded from `files_allow` by `dfs-cli gate`, so zero `SCOPE_VIOLATION`; only tracked `docs/plans/...` after M1 archival are subject to `files_allow`).

### Phase 3: Ledger Initialization & Handoff to `dfs-exec`
1. **Initialize `.dfs/ledger.json`** (mandatory for Track L; optional for multi-turn Track S/M):
   - Track L: write structural `.dfs/contract.json` (`milestones[]` with `passes: false`, `"plan_file": ".dfs/plans/<YYYY-MM-DD>-<slug>.md"`) and run `dfs-cli ledger init --spec-json .dfs/contract.json`. Note: `dfs-cli ledger status` reporting `(off-branch; current=main)` between `dfs-plan` completion and `dfs-exec` branch creation is expected transitional state.
   - Track S/M: `dfs-cli ledger init --milestones M1 --branch <branch> --files-allow <paths> --test-cmd "<cmd>" --gate-cmd "<gate>"`.
   - Re-init safety: `dfs-cli ledger init` auto-archives a prior `status: closed` or `N/N` passed ledger into `.dfs/archive/` before writing the new one, and refuses (`exit 1`) to overwrite an active incomplete ledger without `--force`.
   - A post-seal delta contract starts with `dfs-cli ledger init` to create a fresh `.dfs/ledger.json`, preserving the prior sealed ledger intact in `.dfs/archive/`; never use scripts to hand-edit `.dfs/ledger.json` or `.dfs/contract.json` to append milestones.
2. **Handoff Gate**:
   - **Multi-milestone plans (`>= 2` milestones) or plans preceded by `dfs-spec`**: Recommend starting `/dfs-exec` in a **fresh, clean session** (do NOT nudge immediate in-session execution). End with a copy-pasteable 4–6 line **Fresh Session Launch Block**:
     - Target feature branch (`<type>/<slug>`)
     - ADR / plan doc path(s)
     - `.dfs/ledger.json` path
     - Mandatory `reference_artifacts` (if any; read in full before editing)
     - Starting milestone (`M1`)
   - **Lightweight single-milestone plans (`1` milestone, no prior `dfs-spec`)**: Offer continuing directly in-session with `dfs-exec` or opening a fresh session.

---

## [ANTI] Common Rationalizations & Anti-Patterns

| Rationalization | Real Hazard | Defensive Guard (MUST) |
|---|---|---|
| *"Let me slice one feature into 10 micro-tasks with prompt scaffolds."* | Prefix-cache thrashing and stale markdown checklists. | Slice by cohesive Milestone; keep `.dfs/ledger.json` strictly structural. |
| *"Track S/M still needs a 200-line implementation plan document."* | Bureaucracy takes longer than the implementation itself. | Use an Inline Contract in chat for `<= 5` single-surface files. |
| *"I'll infer existing function signatures without reading the files."* | Phantom coupling to non-existent helpers or wrong paths. | Trace every `Consumes:` signature to its physical `file:line` in Phase 1. |
| *"I found one small ambiguity, so I'll bounce back to `dfs-spec`."* | Ping-pong ceremony stalls momentum on minor decisions. | Resolve a single fork inline with one `-> Recommended` question and log it in `Decisions Closed`. |

---

## Checkable Completion Criterion

- Read-only audit completed: every `Consumes:` symbol and `files_allow` path verified against the physical repository with zero production edits made.
- Active milestones contain zero `TODO`/`TBD` markers and define executable `test_cmd`, `gate_cmd`, `files_allow`, `Interfaces`, and `Test List`.
- Track S/M inline contract confirmed by user, OR Track L milestone contract written and `.dfs/ledger.json` initialized (`dfs-cli ledger init` exit `0`).
