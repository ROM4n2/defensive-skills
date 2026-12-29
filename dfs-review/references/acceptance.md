# Candidate and acceptance evidence

Match the claimed result to the exact tested revision, verifier and criteria. For a dirty tree, HEAD alone does not identify the changes. For CI on a synthetic merge, record what was combined and what was tested. Never transfer a verdict to a new SHA.

| Evidence | What to verify |
|---|---|
| Local feedback | Which behavior ran, which inputs were reused and whether the current tree still matches. A targeted pass cannot supply a Stop receipt. |
| Semantic review | Which diff and failure scenarios were examined. A reviewer reading a result did not independently execute it. |
| Independent acceptance | Trusted CI or a separate verifier tested the intended candidate with the applicable checks. Inspect changes to the checks themselves. |

Use an existing matching result when available. For permission changes require allowed, denied and unauthorized side effects to be covered. For persistence and concurrency look for interruption, replay or conflicting operations where relevant. If evidence is absent, report the gap.

## When separately authorized to verify

Use a clean, independent checkout and the repository's trusted acceptance command. Check tool support and configuration before relying on DFS acceptance. Where supported and configured, `dfs-cli run --acceptance` runs the acceptance command and `dfs-cli check --require-acceptance` checks the receipt in that checkout. The child receives EOF on stdin. A failed or interrupted run stays unresolved. Older hosts can supply trusted CI or repository acceptance evidence.

Identify the job or command, tested SHA, result and source. The receipt alone cannot establish who executed the checks or grant merge authority.
