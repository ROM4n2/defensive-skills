---
name: dfs-review
description: "Review an existing change, design, finding or acceptance claim read-only. Check concrete risks and evidence. Skip routine explanations, mock interviews and requests to apply known edits."
license: MIT
metadata:
  version: 6.0.1
  platforms: linux, macos, windows
---

# Review a specific claim

Stay read-only. Identify the candidate, comparison point and requested scope. For a disputed finding, test that claim first. If the user wants a design choice rather than an assessment of an existing proposal, clarify the decision.

Follow changed behavior to an observable consequence. State the trigger, affected caller or data, and the evidence that supports each material finding. Give the location when available. Keep speculation separate from defects. Optional style preferences do not block delivery.

## Challenge a green result

- Did the intended runner discover and execute the relevant case? A clean exit with an empty selection proves little.
- Could the assertion pass if the defect remained? Check unconditional success, swallowed failures, empty loops, mocks of the behavior under test and fixtures derived from the same faulty implementation.
- Do the changed checks still protect the original promise? Inspect changed baselines, exclusions and CI conditions when they affect the conclusion. Authorized maintenance can legitimately touch those files.
- For a performance or model evaluation claim, compare like inputs and look for evidence the proposed mechanism actually ran. A score cannot show the effect of a skill that never loaded.

For a release, sensitive change or disputed CI result, check [candidate and acceptance evidence](references/acceptance.md). A review can identify missing acceptance without running it or altering the candidate.

## Stop at the requested boundary

For a follow-up, recheck the original counterexample and the changed paths that could affect it. Broaden only for new risks, such as a changed authorization boundary, migration, event ordering or acceptance criterion. A local rename does not reopen unrelated findings.

Report material findings first. If none, state the scope checked and meaningful residual uncertainty. Do not invent issues, fix code, authorize a merge or launch another review.
