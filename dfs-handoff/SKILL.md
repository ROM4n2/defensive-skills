---
name: dfs-handoff
description: "Save or resume engineering work across sessions when explicitly requested. Skip ordinary progress updates, chat summaries and end-of-turn reporting."
license: MIT
metadata:
  version: 6.0.1
  platforms: linux, macos, windows
---

# Continue across sessions

## Save a breakpoint

Check the current branch, HEAD, worktree and uncommitted changes. Distinguish completed work from the last verified candidate. Preserve the user's latest decisions and constraints that would change the next action.

Leave the shortest useful path back to the work. Point to the existing plan or evidence instead of copying it. Include the first unfinished action, any unresolved dependency and what would settle it. Mark gaps in local verification and independent acceptance separately. Keep secrets and personal paths out of the handoff.

Use the requested destination or the repository's existing private convention. For a DFS file, confirm `.dfs/handoff.md` is excluded and untracked. When available, run `dfs-cli handoff rotate` strictly after the final commit, checkout or merge so the generated frontmatter binds to the current branch and HEAD while preserving the prior breakpoint. Retain the generated header when writing the new body and run `dfs-cli handoff verify` to check file identity, freshness and exclusion. This checks the handoff, not the product.

## Resume

Compare the saved branch, commit and dirty state with the current checkout. Inspect intervening changes before trusting old evidence. Continue the approved work at the first unresolved outcome. If the user asked only for context, describe the breakpoint and stop there.
