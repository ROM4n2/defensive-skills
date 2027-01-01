---
name: dfs-repo
description: "Use for explicit repository governance, hook design or installation, onboarding maps and worktree maintenance. Skip ordinary code exploration and diagnosis of a failing job."
license: MIT
metadata:
  version: 6.0.2
  platforms: linux, macos, windows
---

# Repository governance

Match the requested operation. Advice, inspection or gate design leaves the repository and host unchanged.

## Map only what will be used

For onboarding, trace a representative change from entry point to owning module, tests and delivery boundary. Distinguish repository policy from local tooling. Prefer a short path through existing documentation to a second map that will drift.

## Install or change enforcement

Find the actual enforcement point, configuration and current hook owner. For DFS wiring see [installation and host behavior](references/bootstrap.md). For a new rule or architecture gate see [gate design, proof and prose retirement](references/gate.md). When CI, a lockfile or configuration is the approved target, protect unrelated checks and follow applicable authorization rules.

## Maintain worktrees

Inspect the registered path, branch, dirty and untracked files, ownership and commits missing from the intended base. A merged branch can still contain unsaved work. A missing directory may be a disconnected volume. Distinguish stale registration from a live checkout.

Show the affected paths and what would be lost before destructive action. Leave uncertain or unrelated work intact. After authorized maintenance, verify that expected worktrees and references remain usable.
