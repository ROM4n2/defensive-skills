# Track L Milestone Contract Schema (`templates/plan-schema.md`)

Use this lean schema **only for Track L** (`> 5` files, cross-layer, or schema/gate work). Track S/M uses an Inline Contract in chat. Never embed copy-pasted subagent prompt scaffolds or micro-task checklists.

```markdown
# [Feature Name] Milestone Contract

> **Goal**: [One sentence]
> **Spec / ADR**: [Link to `docs/specs/...` or `docs/adr/NNNN-...`]
> **Reference Artifacts (`reference_artifacts`, optional)**: [Repo-relative paths to non-lossy source artifacts — e.g., API schemas, `.proto`/DDL specs, design mockups — that cannot be faithfully summarized in prose]
> **Invariants Anchor**: [Path to `AGENTS.md` / `INVARIANTS.md` — cite, do not restate]
> **Branch**: `<type>/<slug>` (from `main`/`master`, landed via PR; or explicit `release` / `docs-bookkeeping`)
> **Mechanical Gate**: `<gate_cmd>` (e.g. `python scripts/gates/pr_gate.py`)

## Decisions Closed
- [ADR-xxxx or inline fork]: [1-line outcome]

## ADR Waivers (Include Only When Waiving a Committed ADR Clause)
- `Waives: ADR-XXXX (<clause>) — <rationale>`

## Milestones (Executed Warm in Sequence unless Disjoint Parallelism Explicitly Justified)

### M1: [Cohesive Module / Vertical Slice] [Mode: AFK | HITL] [Eval: required | skip-docs-only]
- **Files Allow (`files_allow`)**: `path/to/impl.go`, `path/to/impl_test.go`
- Include repository-mandatory companion files declared in `AGENTS.md` or `.dfs/repo-map.md` (e.g., test baselines, doc indexes, or scope declarations) up front to avoid `dfs-cli gate` post-pass `amend-scope` churn.
- **Interfaces**:
  - Consumes: `<existing signature at file:line>`
  - Produces: `<new or changed public signature>`
- **Test List (Contract First)**:
  1. `<behavior / edge case 1>`
  2. `<failure / error-classification case>`
- **High-Risk Classes**: `none | corruption_dedupe | state_edge | error_class | human_parser | ssot_numeric`
- **Verify (`test_cmd`)**: `<exact targeted test command>`

## Fog of War (Unblocked Only After Upstream Resolves)
- **[Unknown]**: [Blocking question]

## Deferred Gap Register
| Gap | Why Deferred | Trigger Forces Revisiting | Owner |
|---|---|---|---|
| — | — | — | — |

## Deviation Table (Fill Before Merge)
| Planned Contract | Actual Implementation | Why |
|---|---|---|
| — | — | — |
```

## Companion JSON Ledger Input (`.dfs/contract.json` -> `dfs-cli ledger init --spec-json .dfs/contract.json`)

Keep JSON strictly structural (no prose descriptions). `dfs-cli ledger init --spec-json` reads:
- **Top-level**: `milestones` (**required**, non-empty array); optional `branch`, `test_cmd`, `gate_cmd`, `rework_limit` (default `2`), plus metadata `plan_file` and `reference_artifacts` (preserved in `.dfs/contract.json` for `dfs-exec`/`dfs-review`/`dfs-handoff`).
- **Per-milestone (`milestones[]`)**: `id` (**required**); optional `files_allow`, `test_cmd`, `gate_cmd`, `risk_tags`, `eval_required` (default `true`).

```json
{
  "branch": "feat/example",
  "plan_file": ".dfs/plans/YYYY-MM-DD-example.md",
  "test_cmd": "go test ./pkg/... -count=1",
  "gate_cmd": "python scripts/gates/pr_gate.py",
  "rework_limit": 2,
  "reference_artifacts": ["docs/specs/api.proto"],
  "milestones": [
    {
      "id": "M1",
      "files_allow": ["pkg/foo.go", "pkg/foo_test.go"],
      "test_cmd": "go test ./pkg/... -count=1",
      "gate_cmd": "python scripts/gates/pr_gate.py",
      "risk_tags": ["state_edge"],
      "eval_required": true
    }
  ]
}
```
