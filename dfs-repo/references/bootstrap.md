# Bootstrap Mode: Two-Zone Governance, Hook Chaining & Anti-Leak (`references/bootstrap.md`)

Load this reference when `dfs-repo` is initializing repository governance, installing or auditing hook chains, configuring hygiene/structure ratchets, or running binary anti-leak probes.

---

## 1. Two Modes (`overlay` Default vs `owned`)

Always refuse a subdirectory target (`exit 2`); governance initializes strictly at repository root.

| Surface | `--mode overlay` (Default — Forks / External Repos) | `--mode owned` (Neutral Public Scaffold) |
|---|---|---|
| Private runtime state (`.dfs/`, `.worktrees/`) | Listed in `.git/info/exclude` only | Listed in `.git/info/exclude` only (never tracked `.gitignore`) |
| Secret ignores (`.env`, `*.pem`, `*.key`, `credentials.json`, `*.local.json`) | `.git/info/exclude` | Tracked `.gitignore` |
| LF line-ending pins (`*.sh`, hooks) | `.git/info/attributes` | Tracked `.gitattributes` |
| Rules anchor (`AGENTS.md`, 2-line `CLAUDE.md` `@AGENTS.md` pointer) | Never mutates tracked `AGENTS.md`/`CLAUDE.md`; private map lives in `.dfs/repo-map.md` | Tracked, 100% tool-neutral `AGENTS.md` + 2-line `CLAUDE.md` pointer (zero mentions of internal tooling or local paths) |
| Git hooks | `.git/dfs-hooks/` wrapping recorded upstream hooks (`.dfs/upstream-hooks.json`) | Tracked neutral `.githooks/` + optional `.git/dfs-hooks/` proxy pair |
| Tracked tree after init | `git status --porcelain`, `git diff`, `git diff --cached` all **empty** | Only neutral public files added; zero private or machine-specific artifacts |

- **Never use `--assume-unchanged` or `--skip-worktree`**: they silently reset across branch switches. `.git/info/exclude` and `.git/info/attributes` survive `git checkout -- .` and `git reset --hard`.
- **Never generate legacy rule aliases** (`.agent-rules.md`, `.cursorrules`) — single source of truth lives in `AGENTS.md` (`CLAUDE.md` is a 2-line `@AGENTS.md` pointer).

---

## 2. Fail-Fast Chained Hook Proxy Design (MUST)

`core.hooksPath` accepts only one directory. Installing a local hook by repointing `core.hooksPath` without forwarding silently disables the repository's tracked `.githooks/` or `.husky/` checks.

### Mandatory Proxy Pair (`.git/dfs-hooks/pre-commit` & `pre-push`)
Install both proxies atomically as a pair (overlay hook version `2`, LF endings, no BOM, `0755`, redirecting `dfs-cli` diagnostics via `>&2` to `stderr` because Windows Git hooks may have unwritable `stdout`):
1. **`pre-commit` chain order (fail-fast)**:
   - Run fast local `dfs-cli leak-check --staged >&2` **first**, then `dfs-cli repo hygiene --staged >&2` (blocking `[CONFLICT]` and staged hygiene violations); fail closed on any non-zero exit.
   - Always forward next to the repository's tracked/upstream `pre-commit` hook (resolved via `.dfs/upstream-hooks.json`, `.githooks/pre-commit`, `.husky/pre-commit`, or `.git/hooks/pre-commit`). Propagate its exact exit code.
2. **`pre-push` chain order (fail-fast + stdin cache)**:
   - Git sends `<local_ref> <local_sha> <remote_ref> <remote_sha>` on `stdin` **once**. Cache `stdin` to a temp file (`trap 'rm -f "$TMP"' EXIT`) so both stages read every ref line.
   - Run local `dfs-cli leak-check --push < "$TMP" >&2` **first**; exit immediately on non-zero.
   - Forward `< "$TMP"` to the repository's tracked/upstream `pre-push` hook and propagate its exit code.
   - **Never skip silently**: if a configured gate or expected tracked hook is missing, emit an explicit warning to `stderr` so "missing gate" never looks identical to "passed gate".
3. **Hook Adoption & Protection**:
   - Never silently overwrite a project-owned hook without a version marker. Preserve by default, or use `--adopt` (rename original to `<hook>.adopted` and chain to it) with explicit confirmation. Refusing `--adopt` + `--force-hook` together (`exit 2`).
   - Activation of `git config core.hooksPath .git/dfs-hooks` requires explicit user confirmation (and prints the exact revert command).

---

## 3. Anti-Leak Engine (`dfs-cli leak-check`) & Hygiene / Structure Ratchets

### Anti-Leak Classes (`--staged` and `--push`)
- **`--staged`** (pre-commit):
  - `[LINE]` / `[NAME]`: secret content via single batched `git grep --cached` and sensitive filenames (`.env`, `*.pem`, `*.key`, `credentials.json`).
  - `[MAGIC]`: binary keystore headers (`JKS 0xFEEDFEED`, `JCEKS 0xCECECECE`, ASN.1 DER, PEM) inspected on suspicious containers regardless of file extension.
  - `[EOL]`: worktree CRLF scan limited to **staged** executable paths (`.githooks/*` and LF-pinned scripts via one batched `git check-attr --stdin -z` call; unstaged scripts are not scanned by `leak-check --staged`).
  - `[ABS_PATH]`: hardcoded host/user absolute paths.
- **`--push`** (pre-push, harvested from v2 local fingerprint gate):
  - Scans all unpushed commit diffs AND batched commit messages (`git log --no-walk`) without spawning per-line subprocesses.
  - **Identity-bearing patterns only**: `.dfs/leak-allowlist` exempts generalized placeholders (`<user>`, `$HOME`); leak rules target real identity-bearing host paths, never generic tool directory names.
  - **Parent-commit move exemption**: if a matched line already exists verbatim in the commit's parent tree (`git grep -qF`), treat it as a move/refactor rather than a new leak.
  - **Fail-closed time budget**: emit progress every 10 commits; if elapsed time exceeds `--budget-s` (default `180s`), **abort non-zero** with explicit budget message rather than failing open.

### Repository Hygiene & Structure Gates (`dfs-cli repo hygiene` / `structure`)
- **Hygiene (`--staged` / `--all` / `--no-git`)**: `[LARGE]` (`500 KB`), `[BLOAT]` (`1000` lines), `[MODULE_BUDGET]` (per-file contract in `data/module_budgets.json`, not silenceable by inline pragma), `[BUDGET]` (`AGENTS.md` `80` lines / `8 KB`), `[ABS_PATH]`, `[CONFLICT]` (wired into the `pre-commit` proxy via `repo hygiene --staged >&2`, failing with `exit 1` on `stderr`), `[EOL_PIN]` (accepts `.gitattributes` OR `.git/info/attributes`), `[SYMLINK]`, `[SYNTAX]`.
- **Structure (whole-graph Python AST)**: `[CYCLE]` (Tarjan SCC), `[FANOUT]` (`>12`), `[FUNC_LEN]` (`>60`), `[NEST]` (`>4`), `[CLASS]` (`>20`), `[STUB]` (pass/ellipsis/docstring-only/elision phrases/TODO), plus opt-in `[DEAD]`, `[TEST_GAP]`, `[DUP]` (normalized body AST + signature arity, skipping mirrored build trees).
- **Ratchet Discipline**: Never land a gate red on day one on a legacy repo. Self-measure with `--emit-baseline` into scope-granular buckets (`"CATEGORY|scope"`, unlisted bucket = `0` tolerance; correctness classes never ratchetable) and enforce monotonic decrease in CI via `--ratchet-guard`. Always print absorbed `n/total` visibly — never suppress silently.

---

## 4. Binary Verification Probes (HARD GATE)

A clean-tree exit `0` proves only that the hook did not crash. `dfs-cli repo doctor --verify` runs an isolated scratch-repo synthetic secret probe (and an adopted hook-chain probe when `.githooks/pre-commit.adopted` is executable), keeping `stderr` clean on pass and emitting `[GAP]` diagnostics to `stderr` on failure. Run all synthetic probes in an **isolated scratch repository** (`git init` in a temp directory, never mutating a real repository's index or worktree), assembling test tokens at runtime (`'sk-' + '0'*32`, never literal secrets):
1. Clean tree -> `exit 0`.
2. Synthetic secret -> `exit 1` with `[LINE]` on `stderr`.
3. Sensitive filename (`.env`) -> `exit 1` with `[NAME]` on `stderr`.
4. Container magic (`0xFEEDFEED` in `cache.dat`) -> `exit 1` with `[MAGIC]` on `stderr`.
5. Worktree CRLF in a **staged sibling** executable hook (never overwrite the running hook itself) -> `exit 1` with `[EOL]` on `stderr`.
6. Host path / conflict marker reached **through the hook** -> `exit 1` with `[ABS_PATH]` / `[CONFLICT]` on `stderr`.
7. `git rev-parse HEAD` unchanged after every abort (plus `git status --porcelain`, `git diff`, `git diff --cached` all empty in `overlay` mode).
