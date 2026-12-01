---
name: dfs-ship
description: "Plan zero-downtime database schema migrations (Expand/Contract and DDL lint), assess dependency upgrade breaking changes across intermediate versions, or execute semantic release checklists, changelogs, tagging, and post-release verification. NOT for feature architecture (use dfs-spec), general implementation planning (use dfs-plan), writing feature code (use dfs-exec), debugging bugs (use dfs-debug), code review (use dfs-review), or git hook and worktree governance (use dfs-repo)."
license: MIT
metadata:
  version: 4.0.0
  platforms: linux, macos, windows
  hermes:
    tags: [migration, ddl, zero-downtime, dependency-upgrade, release, semver, changelog]
    related_skills: [dfs-plan, dfs-exec, dfs-review, dfs-handoff]
    mcp_tools: [context7, fetch]
---

# DFS-SHIP: High-Risk Delivery (Migrations, Dependency Upgrades & Releases)

Execute irreversible or production-impacting delivery operations with explicit safety gates: zero-downtime database migrations, intermediate-hop dependency upgrades, and exact-commit semantic releases.

## [MUST] High-Risk Delivery Invariants

1. **Explicit Human Confirmation Gate**: Obtain explicit human approval before executing any DDL/migration, modifying package manifests or lockfiles, bumping version files, creating or deleting Git tags, publishing releases, or running `git push`.
2. **Zero-Lock Expand/Contract (Migrations)**: NEVER run destructive or lock-holding DDL (`DROP COLUMN`, in-place `RENAME COLUMN`, synchronous `ADD COLUMN NOT NULL` without default, non-concurrent index creation) on live production tables. Lint every migration with `dfs-cli ship ddl-lint` (`exit 0`) and follow the 5-step Expand/Contract ladder ([references/migrate.md](references/migrate.md)).
3. **Verification-Before-Manifest (Upgrades)**: NEVER edit `package.json`, `go.mod`, `Cargo.toml`, `pyproject.toml`, or lockfiles before auditing **every** intermediate release across `[v_old..v_new]` via `context7`/`fetch` and mapping every breaking delta to physical `file:line` call sites or zero-hit grep proofs ([references/upgrade.md](references/upgrade.md)).
4. **Exact-Commit Pre-Flight & Post-Release Gate (Releases)**: Tag ONLY an exact verified commit with empty `git status --porcelain` and full unpiped green test/packaging receipts. A pushed tag is NOT a release — verify CI producer jobs, published assets, and release notes without blocking the session in a sleep loop ([references/release.md](references/release.md)).

---

## Mode Routing

| Request Signal | Mode | Load Reference | Downstream Handoff |
|---|---|---|---|
| Schema change, DDL, backfill, column rename/drop, index build | **Migrate** (Expand/Contract + DDL Lint) | [references/migrate.md](references/migrate.md) | `docs/migrations/YYYY-MM-DD-<name>.md` -> `dfs-review` (DBA seat) / `dfs-exec` |
| Bump library/runtime/framework version, major upgrade risk | **Upgrade** (Intermediate Hop Impact Analysis) | [references/upgrade.md](references/upgrade.md) | Impact report -> `dfs-plan` |
| Cut SemVer release, draft changelog, tag, verify release pipeline | **Release** (Pre-Flight -> Tag -> Post-Release) | [references/release.md](references/release.md) | `CHANGELOG.md`, annotated tag, release card |

---

## Delivery CLI (`dfs-cli ship`)

- Static DDL lock linter: `dfs-cli ship ddl-lint <path_to_migration.sql> --dialect auto` (`0` safe, `1` critical DDL hazard, `2` error)
- Changelog draft generator: `dfs-cli ship changelog --version X.Y.Z [--write] [--version-file <path>]` (dry-run by default; hand-curate output before committing)

---

## [ANTI] Common Rationalizations & Anti-Patterns

| Rationalization | Real Hazard | Defensive Guard (MUST) |
|---|---|---|
| *"Table is small in dev; I'll run `ADD COLUMN NOT NULL` or `RENAME COLUMN` directly."* | Production metadata lock outages and immediate N-1 binary crashes. | Enforce 5-step Expand/Contract and pass `dfs-cli ship ddl-lint` (`exit 0`). |
| *"I'll bump `package.json`/`go.mod` first and see what compiler errors appear."* | Runtime semantic shifts and silent behavior changes produce no compile error. | Map all `[v_old..v_new]` deltas to `file:line` or zero-hit grep before editing manifests. |
| *"There are minor uncommitted edits, or one flaky test failed, so I'll tag anyway."* | Tainted release binaries and escaped regressions. | Require empty `git status --porcelain` and `exit 0` on exact tagged `HEAD`. |
| *"Rollback is obvious (just revert the commit), so I'll skip the rollback brief."* | Data moves, schema drops, and one-way mobile `versionCode` cannot be code-reverted. | Document all 4 rollback axes (artifact, data, schema, config/channel) explicitly. |
| *"Tagged it — or I'll sit in a 30-minute sleep loop polling CI."* | Orphan tags on red builds, or holding the user's session hostage. | Single non-blocking status check + Post-Release asset/notes verification gate. |

---

## Checkable Completion Criterion

- **Migrate**: Explicit confirmation obtained; `dfs-cli ship ddl-lint` exited `0`; 5-step Expand/Contract plan with chunked backfill invariants, N-1 compatibility check, three-phase temporal regression, and rollback SQL written to `docs/migrations/YYYY-MM-DD-<name>.md`.
- **Upgrade**: Exact `(package, v_old, v_new, intermediate_releases)` audited; every `BC-xx` delta carries physical `file:line` pointers or zero-hit grep receipts; Hop Migration Ladder recorded before any manifest edit; handed off to `dfs-plan`.
- **Release**: Exact `HEAD` clean and pre-flight gates green (`exit 0`); curated changelog + Known Limitations + 4-axis Rollback Brief finalized; explicit user confirmation obtained before tagging/pushing; single non-blocking CI status check reported and published assets/release notes verified once pipeline finishes.
