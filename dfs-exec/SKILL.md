---
name: dfs-exec
description: "Plan implementation for a settled goal, coordinate changes across boundaries, or execute an approved plan. Keep plan-only requests read-only. Skip routine edits and unresolved design choices."
license: MIT
metadata:
  version: 6.0.1
  platforms: linux, macos, windows
---

# Implementation planning and execution

Respect the requested stopping point. "How would we roll this out?" calls for a plan. Approval of a design alone does not authorize implementation. When asked to execute an existing plan, start at its first unfinished outcome within scope. Use the original artifacts, including older plans, without migrating them to a new format.

## Plan only as far as the evidence supports

Check the actual producer, consumer and existing verification path before promising a change. Use dependencies and independently observable outcomes to choose the order. Say what can break between versions and what would let the next step proceed. Keep a small plan in chat. Save one shared plan when work must survive a handoff or the user asks for it.

**Fog of War** applies when a downstream choice depends on an upstream result. Resolve facts you can inspect now. For the rest, identify the observation that unlocks the decision and which work can safely proceed. When the observation arrives, settle just that branch. Do not invent detailed tasks behind it or add an empty section to every plan.

For example, cancellation behavior is agreed but the adapter might replay a terminal event after reconnect. Implement and test the existing event path first. Replay a disconnect after the final write. If the store already deduplicates by event identity, reuse it. If duplicates survive, address that write boundary before rollout. Either way, client rendering work can proceed against the agreed terminal state.

## Before authoring new files, types or packages

Confirm four checks in the plan or before creating new code:

- **SDK built-ins.** Check primitives already provided by the active UI or runtime SDK before writing custom widgets, matchers, dialogs or routing helpers.
- **Repository reuse.** Check existing lower-layer shared utilities and any repository reuse index; place shared helpers in their owning layer instead of duplicating them across features or batches.
- **Mature OSS fit.** For non-trivial reusable logic with no SDK or local fit, evaluate an established, permissively licensed library and request approval before adding a dependency rather than hand-rolling a replacement.
- **Domain naming.** Name every new file, package, test module and exported type for a cohesive domain responsibility rather than a chronological sprint, milestone or wave label (such as `wave_*`, `mN_*` or `*_ux`).

## Execute against the acceptance goal

Follow the approved scope. Reuse working adapters, tests and relevant results. When an assumption fails, distinguish a local implementation choice from a change to the user's promise. Resolve the former locally. Surface the latter before committing to it.

- **Behavior change.** Exercise the affected consumer and the case most likely to distinguish the new behavior from the old. For a missing regression or a requested test-first workflow, see [TDD and discriminating tests](references/tdd.md).
- **Refactor.** Reuse behavior tests. After moving code, verify that mocks still intercept the production call and errors still reach the caller. Widen checks when dependencies or public boundaries change.
- **Visual change.** Compare the running surface with the supplied reference at the relevant viewport and state. A build cannot establish interaction or layout parity.
- **Sensitive change.** For access control, persisted data or concurrency, exercise denial, interruption or conflicting operations as applicable. Require independent acceptance of the exact candidate. Keep gaps explicit even if local checks pass.

Follow repository gates. Reuse evidence while it covers the final candidate and conditions. Check for intervening failures or changed inputs before relying on an earlier pass. A role or turn change alone adds no reason to rerun checks. When `dfs-cli run` unexpectedly falls back to a full suite, diagnose it read-only with `dfs-cli inspect --impact --json` (and verify the installed CLI with `dfs-cli --version` if behavior differs across releases). Treat `.dfs.toml` as a protected file—never edit it unapproved to bypass a fallback or gate; use read-only `dfs-cli inspect --schema` (or `dfs-cli inspect --toml`) to draft proposed `[tests.scopes]` or `[tests.cache]` (`env_keys` / `strict_env`) changes for user approval. Report the changed behavior, evidence and material gaps.
