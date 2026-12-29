---
name: dfs-ship
description: "Assess or perform a requested dependency upgrade, data migration or release. Skip choosing a new library, drafting release notes alone and routine implementation."
license: MIT
metadata:
  version: 5.1.0
  platforms: linux, macos, windows
---

# Upgrades, migrations and releases

Separate an impact assessment from authorization to change dependencies, mutate data or publish. Identify the installed or deployed version, intended target and last point where rollback is safe.

## Dependency change

Read the resolved version and trace actual callers, including generated clients, transitive consumers and defaults. Check version-matched migration guidance for changes that affect those paths. A changed retry default can duplicate a write even if compilation succeeds.

Inspect intermediate releases when an upgrade path, format transition or breaking change requires them. Otherwise compare the supported endpoints. Verify affected behavior and any compatibility boundary. Explain what reverting the dependency would leave behind.

## Stored data

Use [migration and recovery](references/migrate.md) when old and new readers coexist, data must be rewritten, or locks and recovery matter. Keep a small reversible change proportionate to its actual deployment constraints.

## Release

Match the intended commit to acceptance evidence and the artifacts to be shipped. Check what users must change and how to recover. Publishing, tagging and pushing each require applicable authority.

After an authorized release, verify the published version and a representative consumer path. If publication partially succeeds, inspect existing tags, packages and checksums before retrying. Preserve published history and identify the missing step. Never assume a failed job means nothing shipped.
