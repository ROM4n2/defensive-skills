---
name: dfs-spec
description: "Clarify an ambiguous outcome, weigh a design or risk, or decide what to reuse before building. Skip one-off API lookups and implementation sequencing for settled goals."
license: MIT
metadata:
  version: 6.0.0
  platforms: linux, macos, windows
---

# Decide what to build

Start from the user's example, failure or constraint. If the request is for advice, stay read-only. Make the decision smaller before offering a solution.

**Reframe** when a proposed mechanism hides different goals. "Support Codex" could mean driving an agent with sessions, tools and permission prompts, or calling a model endpoint. Trace who owns the session and where events enter the product. Ask only if the remaining distinction changes the answer.

**Sharpen** by naming an observable difference. "Stop streaming" could hide late output on screen while it still reaches history. What should survive reconnect? Check an existing contract or fixture before asking the user to settle a preference.

## Find the work we can avoid

For a proposed capability, follow the real caller into existing adapters, dependencies and tests. Check for maintained solutions outside the checkout when the gap is a standard protocol or service integration. A missing import says little about available SDKs.

Compare the smallest capability that could disqualify reuse with version-matched evidence. Prefer an existing path, then a supported integration with a narrow adapter. Recommend custom code only for a demonstrated gap or a real constraint such as licensing or deployment. See [protocol and SDK decisions](references/research.md) when the answer depends on external support.

Stress the proposed choice with the costliest plausible failure. For private exports, check which principal can read which records, including the denied case. A one-line policy change can alter the whole decision.

Give the recommendation, what it avoids, the remaining product responsibility and how to tell if it works. Call out uncertainty that would reverse the choice. Use an ADR when requested or needed for a lasting trade-off. Do not turn a decision into an implementation plan without a reason.
