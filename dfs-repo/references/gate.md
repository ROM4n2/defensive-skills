# Prove a gate can distinguish good from bad

Choose an observable violation and the event that must block it. Reuse the existing runner or hook if it already sees that event. Leave judgments such as design quality to review.

Use an isolated fixture. Pass a valid change through the real entry point. Introduce a minimal violation and check the specific diagnostic and blocking result. Correct the fixture and verify it passes. A missing executable that blocks both cases proves nothing.

For a commit hook, compare the index with the working tree. A staged violation hidden by an unstaged fix must still be detected. For CI, check the event and path filters as well as the job itself. For an empty-test guard, distinguish no tests discovered, no matching cases and an actual passing assertion.

A baseline can describe existing debt. Check that a new violation still fails and that resolving one issue does not silently authorize another. Keep gate behavior unchanged while investigating a blocked delivery.

## Mechanical architecture-gate patterns

Enforce recurring structural invariants inside the repository's normal test suite so local checks and CI run the same rule without a parallel harness. Keep each rule tied to an observable artifact (file paths, exported symbols, import edges or owning-package boundaries) rather than heuristic style or fuzzy code-similarity checks.

| Invariant | Observable test pattern | Fixture proof and debt handling |
|---|---|---|
| Domain-based naming | Walk source/test trees and exported type or module symbols; reject chronological or iteration labels (`wave_*`, `m[0-9]+_*`, `sprint_*`, `*_ux`). | Add a temporary violating filename or export and verify the test fails with the offending path. Freeze legacy exceptions in an exact, shrinking allowlist that rejects new matches. |
| Unidirectional layer DAG | Extract package or module import edges via compiler metadata, AST or dependency graph; assert every edge against an explicit allowed-direction table (for example, core never imports UI and outer layers cross into core only through public entry points). | Introduce one reverse or bypassed import edge in an isolated fixture and confirm the diagnostic names the forbidden edge or cycle. |
| Single-owner security and utility logic | Designate one owning lower-layer package for sensitive or shared primitives (redaction patterns, sanitizers, auth/crypto helpers); fail when UI or outer layers declare parallel definitions or invoke forbidden raw primitives outside that owner. | Place a duplicate helper or raw primitive call in a UI fixture and verify it fails while an import from the owning package passes. Track pre-existing sites in a shrinking baseline and fail on any new site. |

Treat a baseline or allowlist as read-only during unrelated feature work: resolving one entry should shrink it, and adding an entry requires explicit review rather than silent suppression.

## Retire prose once a gate holds

Audit existing agent-facing text (`AGENTS.md`, `CLAUDE.md`, rules and docs) claim-by-claim rather than file-by-file. Classify each claim into one of three buckets:

1. **Restates code, types, or existing lints**: delete it immediately.
2. **Mechanically enforceable**: convert it into a type, a lint whose error message names the replacement, or a test. Verify the new check fails on a real violation, then **delete the replaced prose** so the rule has one owner (never leave duplicate prose beside a passing gate).
3. **Irreducible judgment or operational/security policy**: keep it concise in always-on root files and move task-specific runbooks or SOPs to on-demand skills or references.

Never delete an operational, runtime or security guardrail before real enforcing code exists and passes verification.
