# Handoff File Header & Continuation Card (`templates/continuation-card.md`)

## 1. `.dfs/handoff.md` Header & Structure (Written to Disk After Rotation)

```markdown
---
head_sha: {40-char HEAD SHA}
branch: {git_branch}
ledger_milestone: {M1 | none | closed (<branch>)}
updated_at: {YYYY-MM-DDTHH:MM:SS}
---

# Session Handoff: {Project Name}

## Ground-Truth State
- **Git**: `{branch}` @ `{short_sha}` | Working tree: `{clean | N modified, M untracked}`
- **Ledger Reconciliation**: `{milestone status & rework_count, or "no active .dfs/ledger.json"}`
- **Last Verified Receipt**: `{test_or_gate_cmd}` -> exit `{rc}` (`{pass_count}`)

## Completed (With Evidence)
- {Verb + artifact + receipt}

## Remaining & Next Action
- {Exact next step and entry file/symbol}

## Confirmed Session Corrections
- {Confirmed correction, or "none"}

## Open Risks / Blockers
- {Risk or "none"}
```

---

## 2. Terminal Continuation Card (`<= 100` Tokens / ~75 Words — Pointers Only)

```markdown
### Breakpoint
- `{branch}` @ `{short_sha}` | Ledger: `{M1 | none}` | Tests: `{N passed, exit 0}`

### Done vs Next
- Done: {verb + concise evidence}
- Next: {verb + exact target}

### Corrections
- {concise confirmed correction, or "none"}

### Resume
- State: `.dfs/handoff.md` (prev: `.dfs/handoff.prev.md`) | Ledger: `.dfs/ledger.json`
> Resume `{project_name}` at `{next_task}`: read `.dfs/handoff.md` and run `dfs-cli ledger resume`.
```
