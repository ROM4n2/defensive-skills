---
name: dfs-debug
description: "Diagnose and fix reproducible failures, stack traces, failing tests, performance bottlenecks, SQL slow queries, data races, and production incidents with containment and regression tests. NOT for new feature implementation or structural refactoring (use dfs-exec), architecture specs (use dfs-spec), multi-file planning (use dfs-plan), or read-only diff review (use dfs-review)."
license: MIT
metadata:
  version: 4.1.0
  platforms: linux, macos, windows
  hermes:
    tags: [debugging, root-cause, reproduction, performance, profiling, race-detection, incident-response]
    related_skills: [dfs-exec, dfs-review, dfs-repo]
    mcp_tools: [system-monitor, chrome-devtools, context7]
---

# DFS-DEBUG: Root-Cause Debugging, Performance Profiling & Incident Triage

Resolve bugs, stack traces, failing tests, data races, latency/SQL regressions, and production outages with physical evidence and zero guesswork.

## [MUST] Inline Iron Laws (Non-Negotiable — Apply Even Before Loading Mode Refs)

1. **Repro Before Fix**: For systematic/runtime bugs (Track 2), **NO production code edits** until a failing test or isolated repro script exhibits the exact reported error and non-zero exit code. For static contract bugs (Track 1.5), write the failing test directly in `tests/` as both reproduction and regression lock.
2. **Perf Baseline Before Optimization**: Never claim a performance improvement without identical-environment before-and-after benchmark numbers from the language's own tooling (`-count=5` + `benchstat`, `pytest-benchmark`, sanitizers). Profile hot paths first; zero data races (`-race` / TSan) permitted ([references/perf.md](references/perf.md)).
3. **Incident Containment First**: In an active P0/P1 production outage, **STOP forensic debugging** and mitigate immediately (rollback, feature flag, shed load). Build timelines, 5-Whys, and blameless postmortems ONLY after service metrics recover ([references/incident.md](references/incident.md)).
4. **No Bundled Refactoring**: Apply a surgical fix touching only the lines identified by the root cause. NEVER swallow errors (`except: pass`, `_ = err`), weaken assertions, or bundle unrelated cleanups. Promote every Track 2 repro into a permanent regression test; codify recurring defect patterns into automated gates via `dfs-repo`.
5. **Runtime Probes & Eval-Wipeout Falsification**: Inspect live state directly with `system-monitor` (ports, CPU/memory, WSL/Docker), `chrome-devtools` (console errors, failed network requests, DOM/layout), and `context7` (library API verification). On 0% evaluation/benchmark wipeouts despite exit `0`, falsify the measurement harness first (`Corpus Hygiene -> Observation Channel -> Span Metric`) with zero-cost probes before modifying model or retrieval code.

---

## Mode Routing & 3-Track Debugging Triage

Classify the failure immediately before touching code:

| Signal / Track | Nature | Protocol & Reference |
|---|---|---|
| **Track 1: Trivial** | Syntax error, typo, missing import, obvious config/path mismatch | Surgical inline fix + run existing tests/linter until `dfs-cli run` is green (no `scratch/repro.*` clutter). |
| **Track 1.5: Contract** | Expressible as a static assertion (missing call, wrong wiring, unregistered route, forbidden tag) | Write failing `tests/test_<topic>.*` directly -> RED -> surgical fix -> GREEN (no `scratch/`). |
| **Track 2: Deep / Systematic** | Race condition, deadlock, state corruption, memory leak, non-obvious runtime failure | Mandatory 4-Step Protocol below + [templates/repro-scaffold.md](templates/repro-scaffold.md). |
| **Performance / Race / SQL** | Latency spike, allocations, CPU hot spots, data races, slow queries | Load [references/perf.md](references/perf.md) (profiling matrix + query plans). |
| **Production Incident** | Live P0/P1 outage, elevated 5xx, SLO burn, active degradation | Load [references/incident.md](references/incident.md) (Containment-First + blameless postmortem). |

---

## The 4-Step Root-Cause Protocol (Track 2)

`Step 1: Evidence & RED Repro` -> `Step 2: Root-Cause Grounding` -> `Step 3: Surgical Fix & Verify` -> `Step 4: Regression Lock & Prevention`

1. **Step 1 — Evidence & Minimal Reproduction**: Capture full stack trace, error output, and environment state (using `system-monitor` / `chrome-devtools` when runtime or UI state is involved). Build minimal repro via [templates/repro-scaffold.md](templates/repro-scaffold.md) (or direct `tests/` file for Track 1.5) and confirm terminal RED output matching the exact error.
2. **Step 2 — Root-Cause Grounding**: Trace the physical call chain and invariants (`AGENTS.md` / repo tests); use `context7` to verify external library contracts, defaults, or version-specific traps before hypothesizing. Distinguish the symptom from the mechanism — a guard that hides the crash is not a root cause.
3. **Step 3 — Surgical Fix & Green Verification**: Patch only the root cause. Re-run the exact Step 1 repro AND the surrounding regression suite through `dfs-cli run <test_target>` (exit `0` with quoted pass counts). If the Stop gate blocks the turn, follow the printed `[BLOCK]` / `[NEXT]` lines; after 3 consecutive blocks, stop and report.
4. **Step 4 — Permanent Regression Lock & Recurring-Defect Prevention**: Promote any `scratch/repro.*` into permanent `tests/` and delete `scratch/`. If the root cause is a recurring defect class across the repository, invoke `dfs-repo` to codify it as a pre-commit or CI mechanical gate.

---

## [ANTI] Common Rationalizations & Anti-Patterns

| Rationalization | Real Hazard | Defensive Guard (MUST) |
|---|---|---|
| *"The stack trace is clear, so I'll edit production code without a repro."* | Coincidental healing leaves edge cases broken. | Verify RED repro (Step 1) before editing production source on Track 2 bugs. |
| *"I added `except Exception: continue` or a fallback default to stop the crash."* | Silent error swallowing turns crashes into data corruption. | Never swallow errors; fix the root cause or propagate typed errors. |
| *"The code compiles and a nearby test passes, so I don't need to re-run the repro."* | Original failure path was never verified fixed. | Re-run the exact failing repro through `dfs-cli run` and confirm exit `0`. |
| *"While fixing this bug, I'll also refactor the surrounding module."* | Conflated diff obscures root cause and risks new regressions. | Keep fixes strictly surgical; defer pure refactoring to `dfs-exec`. |
| *"Let me inspect stack traces while production users are seeing 500s."* | Prolonged MTTR and SLO error-budget drain. | Containment first: rollback, disable flag, or shed load before forensics. |
| *"This looks faster, so I'll skip before/after benchmarks."* | Speculative optimizations frequently regress latency or allocs. | Measure identical-env before/after numbers and pass `-race`. |

---

## Checkable Completion Criterion

- **Bug Fix**: Repro/test observed RED before fix (Track 1.5/2) and GREEN (`dfs-cli run <test_target>` exit `0`) after a surgical fix; permanent regression test committed; surrounding suite green with quoted counts; zero bundled refactoring.
- **Performance / Race**: Identical-command before-and-after metrics recorded from the language profiler; zero data races (`-race` / TSan exit `0`); zero `ALL` full-table scans on SQL tables `> 10k` rows.
- **Incident**: Service restored to healthy SLO via containment before forensic analysis; P0/P1 postmortem written to `docs/postmortems/YYYY-MM-DD-<incident>.md` with concrete preventative action items (codified via `dfs-repo` where recurring).
