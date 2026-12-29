# Frame Mode: Problem Reframing & Depth Sharpening (`references/frame.md`)

Load this reference when `dfs-spec` receives a colloquially described, domain-unfamiliar, or shallowly scoped ask — to name the real problem with expert vocabulary (**Reframe**), deepen rigor without expanding scope (**Sharpen**), or run both in sequence (`Reframe -> Sharpen`) before Spark, Grill, or `dfs-plan`.

---

## 1. Sub-Lens Routing (Pick Lightest Path)

| Input Signal | Sub-Lens | Focus |
|---|---|---|
| Colloquial wording, unfamiliar domain, or ask could name multiple distinct problems | **Reframe** | Disambiguate problem class, surface high-leverage terms & analogies, name blind spots |
| Problem is already named, but ask feels shallow or risks generic "good-enough" output | **Sharpen** | Deepen rigor inside existing scope, name rawest inputs & external oracle, split empirical vs preference choices |
| Both unfamiliar domain and shallow task framing | **Reframe -> Sharpen** | Name the problem first, then deepen it and separate experiments from human decisions |

- **Start from Raw Artifacts**: Read the operator's actual files, code, logs, or raw description — never a second-hand summary.
- **Skip When Clear**: Bypass Frame Mode when the problem is already accurately named with clear scope and verification criteria; go straight to Spark, Grill, or `dfs-plan`.

---

## 2. Lens A — Reframe (Problem Disambiguation & Expert Vocabulary)

1. **Disambiguate First**: If the ask could name more than one known problem, list 2–3 candidate problems — each with **the one canonical term** and **the distinguishing sign** separating it from the others. Pick the most likely one and state why.
2. **High-Leverage Domain Terms (5–10 ranked)**: Rank strictly by how much each term changes what gets built (drop filler terms). For each term, give:
   - Term and a one-sentence plain meaning
   - Which part of the user's code or ask it names
   - One real project, paper, RFC, or system using it that way, with a verified locator
   - What design move or question it unlocks
3. **Neighboring-Field Analogies (1–3 fields)**: Pick adjacent fields that solved the same shape of problem under different names. For each, state what transfers, **where the analogy breaks**, and which terms carry back.
4. **Unmentioned Blind Spots**: Name concrete domain risks, invariants, or failure modes omitted from the ask.
5. **Citation Verification Gate**: Aligned with Core Invariant #4 (`Anti-Fabrication`) — open or inspect every external link or reference to confirm it uses the term that way. **Cut any citation that cannot be confirmed**; never pad or fabricate links.

---

## 3. Lens B — Sharpen (Deeper, Not Bigger)

Answer four diagnostic questions strictly within the existing scope (never inflate feature count):

1. **Expert Delta**: What would a top practitioner in this field do here that the ask omits?
2. **Rawest Source Material**: What rawest primary material should work start from (source code, AST, wire bytes, raw traces, RFCs, real data) instead of digested summaries?
3. **Specific Methods & Tools**: Which concrete domain methods, invariants, or tooling apply?
4. **External Verification Oracle**: What — **other than the user or the agent's opinion** — will objectively prove the result is right (reference implementation, differential test, RFC test vector, property invariant, trace replay, or benchmark baseline)?

### Empirical vs. Preference Split (MUST)
- **Empirical choices**: Any fork a cheap prototype, probe, or benchmark can settle MUST be routed to a Spike/prototype pass so the agent brings back observed evidence and a data-backed recommendation — never ask the human to guess.
- **Product / preference choices**: Separate value, UX, scope, and risk-appetite choices that no experiment can settle for the human to decide.

---

## 4. Compact Framed Problem Brief Schema

Deliver the brief directly in chat (or save under `docs/specs/` only when accompanying an Architectural spec). If the user explicitly asks for a copy-pasteable task prompt, append a compact **Sharpened Prompt** derived from this brief.

```markdown
# Framed Problem Brief: {Title}

## 1. Problem Framing & Disambiguation
- **Chosen Problem Class**: {Canonical term} — {Why selected from raw files/input}
- **Ruled-Out / Sibling Problems**: {1–2 candidate terms + distinguishing sign, or "Single clear class"}

## 2. High-Leverage Vocabulary & Cross-Domain Map *(when Reframe ran)*
| Term | Plain Meaning | Maps To (Ask / Code) | Verified Reference (Locator) | Design Move Unlocked |
|---|---|---|---|---|
| {Term} | {1 sentence} | {Quote or file:line} | {URL / RFC / file:line — verified or omitted} | {Concrete question or constraint} |

- **Neighboring Analogies**:
  - *{Field}*: transfers {what}; **breaks at** {where}; borrowed term(s): {terms}.
- **Unmentioned Blind Spots**: {Concrete risks, invariants, or failure modes omitted from the ask}

## 3. Depth Upgrade *(when Sharpen ran)*
- **Expert Delta**: {What a top practitioner does here that the ask omits}
- **Rawest Primary Inputs**: {Exact source files, traces, wire captures, specs, or data}
- **Methods & Tools**: {Concrete domain techniques and tooling}
- **External Verification Oracle**: {Objective check independent of author/agent opinion}

## 4. Decision Split
- **Settle Empirically (Spike / Prototype)**: {Measurable forks to test before recommending}
- **Human Product / Preference Choices**: {Value, UX, scope, or risk-appetite forks only humans can settle}

## 5. Reframed Problem Statement & Next Route
- **Statement**: {Tight restatement using canonical vocabulary, constraints, and external oracle}
- **Next Route**: `Spark` | `Grill` | `Research` | `dfs-plan` — {1-line rationale}
```
