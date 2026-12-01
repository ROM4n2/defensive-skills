# Escalated / Parallel TDD Builder Brief (`templates/tdd-builder-prompt.md`)

Use this brief **only when escalating** (`dfs-cli gate` returned `exit 3` at `rework_count >= 2`, or `>= 2` genuinely disjoint file subtrees justify parallel workers). Standard sequential milestones run in the warm `dfs-exec` main thread without spawning a builder subagent.

## Prompt Template

```python
delegate_task(
    goal=f"""You are an isolated TDD Builder for Milestone {milestone_id}: {milestone_name}.
Follow Contract-First TDD (dfs-exec/references/tdd.md) and enforce strict file ownership.

Base Branch Check (FIRST): `git checkout {branch}` (verify current branch matches target; prefix `GOWORK=off` for Go worktrees).
Owned Files (files_allow ONLY): {target_files}
Test Command: `{test_cmd}`
Mechanical Gate: `{gate_cmd}`

Instructions:
1. Read repo invariants anchor (`{repo_invariants_path}`) once; obey project red lines without restating them.
2. Lock contract tests first and observe initial RED failure before editing production code.
3. Implement minimal cohesive code strictly inside `files_allow` with Guard Clauses (`<= 2` nesting levels).
4. Run `{test_cmd}` and `{gate_cmd}` serially — fix until exit `0`.
5. Run a targeted anti-fake-green probe ONLY if tests passed on first run without code OR logic touches the 4 high-risk classes (corruption/dedupe, state edges, error classification, human parsers) or numeric SSOT: quote failing assertion verbatim (`file:line: expected X, got Y`), revert, confirm green.
6. Mandatory report fields:
   - Quoted test & gate exit receipts + exact pass counts
   - Every file read outside `files_allow` with a one-line reason (ZERO edits outside `files_allow`)
   - What you could NOT validate on this host (Residual Unknowns)
   - Any contradictions or defects spotted outside `files_allow` (report only; do NOT edit).

[AGENT_STATUS]
Milestone: {milestone_id} | Role: Escalated TDD Builder | Mode: Contract-First
Invariants Anchor: {repo_invariants_path}
[/AGENT_STATUS]
"""
)
```

## Runtime Neutrality & Syntax Safety
- **Runtime-neutral path**: `delegate_task(goal=...)`; fallback: `invoke_subagent` with `TypeName: "self"` (see `references/orchestrate.md` §1).
- **Bracket-tag safety**: Keep structural blocks in `[AGENT_STATUS] ... [/AGENT_STATUS]` (never angle-bracket `<tag>` wrappers, which dispatchers reject as unexpanded templates).
