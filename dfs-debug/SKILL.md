---
name: dfs-debug
description: "Diagnose a failure, intermittent bug, incident or performance regression when the cause or proof is unclear. Skip known local fixes with decisive coverage and questions about intended behavior."
license: MIT
metadata:
  version: 6.0.0
  platforms: linux, macos, windows
---

# Diagnose the failure

Establish the expected behavior from a contract or reliable prior result. If the real question is which behavior to choose, settle that distinction first. For diagnosis-only requests, stop with the cause, evidence or next discriminating probe.

## Find the first wrong observation

An existing failing test, CI trace or captured incident can be the reproduction. Check its revision, inputs and actual failure. Repeat only to recover missing information, establish a baseline or compare a fix.

Trace the input to the first point where observed state diverges from the contract. Pick a probe that separates competing causes. If a cancelled response reappears after reload, compare the stored record with the live view. A stale view and a second write require different fixes.

- For timing bugs, force the suspect ordering with a barrier or recorded events. Check terminal state, repeated delivery and recovery. Avoid drawing a conclusion from one lucky run.
- For a slowdown, compare equal work with [performance measurements](references/perf.md).
- For an active outage, prioritize [containment and recovery](references/incident.md) over reproducing it on live data.

## Prove the fix

If authorized, fix the cause and verify the original symptom under comparable conditions. Reuse existing coverage. When coverage is missing, prefer a failing regression first. A useful regression can distinguish the broken behavior even if written after the fix.

Check adjacent failure paths when the cause crosses a boundary. For high-risk changes, preserve the candidate and evidence for independent acceptance. If reproduction remains unreliable, say what was observed and what the proposed fix still cannot establish.
