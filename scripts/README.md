# Shipped scripts

All shipped scripts use the Python standard library.

## Repository tooling

| Script | Purpose |
|---|---|
| [`scripts/sync_from_ssot.py`](sync_from_ssot.py) | One-way sync of the 9 `dfs-*` skills from the upstream SSOT, LF normalisation, leak scan, skill manifest refresh, `dfs-cli check --mode ci`, and opt-in commit/tag/push. |

## Gates

There are no vendored gate scripts in this repository. Hygiene, structure, repo-map freshness, and leak scanning come from the `dfs-cli` on `PATH`:

```bash
dfs-cli check --mode ci
```

`sync_from_ssot.py` runs the same command after every sync, so a green sync means a green gate.

## Skill payload manifest

The installation manifest is generated automatically for an explicit SSOT sync. For a direct skill change, review the intended files and run `python skill_integrity.py --refresh` from the repository root; commit the resulting `skill-manifest.json` together with the skill edits. `python skill_integrity.py` verifies without rewriting. Use a trusted checkout; do not regenerate hashes to accept unknown changes. Keep bundled text line endings deterministic using `.gitattributes` so the byte hashes agree across platforms.
