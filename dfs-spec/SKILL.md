---
name: dfs-spec
description: "Clarify an ambiguous outcome, weigh a design or risk, or decide what to reuse before building. Skip one-off API lookups and implementation sequencing for settled goals."
license: MIT
metadata:
  version: 6.0.3
  platforms: linux, macos, windows
---

# Decide what to build

Start from the user's example, failure or constraint. If the request is for advice, stay read-only. Make the decision smaller before offering a solution.

**Reframe** when a proposed mechanism hides different goals or relies on vague phrasing. "Support Codex" could mean driving an agent with sessions, tools and permission prompts, or calling a model endpoint. Trace who owns the session and where events enter the product. For fuzzy or subjective requests—especially UI, interaction, visual feel or architecture—offer 2 to 5 precise domain terms (borrowing cross-domain analogues where useful, noting where the analogy breaks) with what each term changes in the implementation, then restate the goal in those terms before deciding. Ask only if the remaining distinction changes the answer.

**Sharpen** by naming an observable difference plus the rawest primary source or external verification signal (beyond user or agent opinion) that proves correctness. "Stop streaming" could hide late output on screen while it still reaches history. What should survive reconnect? Separate experiment-settleable choices from subjective preferences: prototype or probe what an experiment or existing contract can settle and recommend based on observed results; ask the user only to settle product or preference choices that no experiment can decide.

## Find the work we can avoid

For a proposed capability, follow the real caller into existing adapters, dependencies and tests. Check for maintained solutions outside the checkout when the gap is a standard protocol or service integration. A missing import says little about available SDKs.

Compare the smallest capability that could disqualify reuse with version-matched evidence. Prefer an existing path, then a supported integration with a narrow adapter. Recommend custom code only for a demonstrated gap or a real constraint such as licensing or deployment. See [protocol and SDK decisions](references/research.md) when the answer depends on external support.

Stress the proposed choice with the costliest plausible failure. For private exports, check which principal can read which records, including the denied case. A one-line policy change can alter the whole decision.

Give the recommendation, what it avoids, the remaining product responsibility and how to tell if it works. Call out uncertainty that would reverse the choice. Use an ADR when requested or needed for a lasting trade-off. Do not turn a decision into an implementation plan without a reason.
