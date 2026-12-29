## Summary

<!-- What changed and why. Keep the scope to the stated change. -->

Fixes #

## Type

- [ ] Skill content (`dfs-*`)
- [ ] Docs (`README*`, `docs/`)
- [ ] Tooling / installer (`install.py`, `skill_integrity.py`)
- [ ] Tests / CI (`.github/`, `tests/`)

## Checklist

- [ ] `python -m pytest tests/ -q` passes.
- [ ] `dfs-cli check --mode ci` passes.
- [ ] Reviewed skill files match `skill-manifest.json` and pass `python skill_integrity.py`.
- [ ] Installer preview passes with `python install.py --target <tmp> --mode copy --dry-run`.
- [ ] No CJK characters inside `dfs-*/`, no personal or machine-local paths, LF line endings.
- [ ] Skill `metadata.version` and README badges are bumped only in release PRs.

## Breaking changes / rollback

<!-- None, or describe the impact and how to roll back. -->
