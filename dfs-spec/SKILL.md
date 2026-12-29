---
name: dfs-spec
description: "Reframe or sharpen fuzzy problems, settle behavior or architecture trade-offs, run evidence-graded research, or record an ADR before planning. Not for UI/visual design."
license: MIT
metadata:
  version: 5.0.0
  platforms: linux, macos, windows
  hermes:
    tags: [spec, requirements, framing, architecture, trade-offs, research, adr, dual-lens]
    related_skills: [dfs-plan, dfs-review, dfs-debug]
    mcp_tools: [context7, fetch]
---

# DFS-SPEC: Requirements, Trade-Off Grilling, Research & ADRs

Turn ambiguous ideas, architecture proposals, or technical unknowns into verified specifications, evidence-graded research briefs, and repo-local Architecture Decision Records (`docs/adr/NNNN-<slug>.md`) before implementation planning starts. If the desired outcome is already settled, use [the routing table](../dfs-plan/SKILL.md#choose-the-entry-by-risk-and-scope): start with `dfs-plan` only when implementation needs a locked contract, or `dfs-debug` for a known bounded failure.

## [MUST] Core Invariants

1. **Spec-First Gate**: Do NOT write production code or scaffold repositories before presenting the spec/decision and receiving explicit human approval.
2. **Single-Direction Pipeline**: Once the decision is approved, use [the routing table](../dfs-plan/SKILL.md#choose-the-entry-by-risk-and-scope). A change to a public contract, permissions, persisted data, or a gate must hand off to `dfs-plan` before implementation; a bounded mechanical change with no behavior or risk expansion does not require a second planning pass solely because it spans files.
3. **Dual-Lens Validation**: Evaluate both **User Value** (real pain vs imagined need, `<= 3` steps to value) and **Systems Rigor** (failure modes, concurrency, and the Reuse Ladder in [references/grill.md](references/grill.md)).
4. **Anti-Fabrication**: Every external technical claim MUST carry a source tier (`A` primary / `B` authoritative secondary / `C` community), a resolvable locator (URL, `file:line`, or RFC), and a version/date pin — or be marked `UNVERIFIED` with the blocker stated.
5. **Repo-Local MADR Discipline**: Use the repo's established ADR directory and naming/index convention if one already exists (e.g., `docs/decisions/`), defaulting to `{repo_root}/docs/adr/NNNN-<slug>.md` and `docs/adr/README.md` only when none exists. Record an ADR only for decisions that are hard to reverse, surprising without context, or involve genuine trade-offs. Always scan the active ADR directory on disk for existing numbered ADRs to compute `NNNN` — never guess from memory.
6. **Durable ADR Waivers**: Relaxing, narrowing, or waiving a mandatory clause of an already-committed ADR MUST NOT remain chat-only consensus. Record either a concise Amendment/Waiver in the ADR itself, or a durable `## ADR Waivers` block (`Waives: ADR-XXXX (<clause>) — <rationale>`) in the active `plan_file`.
7. **Zero Placeholders**: Approved specs and ADRs MUST contain zero `TODO`/`TBD` markers; explicitly quarantine unresolved items under `Fog of War` or `Out of Scope`.

---

## Mode Routing

Select the lightest mode that matches the input and load its reference on demand:

| Input Signal | Mode | Reference / Template | Deliverable |
|---|---|---|---|
| Colloquial/unfamiliar problem needing expert vocabulary, or shallow ask needing depth without scope creep | **Frame** (Reframe / Sharpen) | [references/frame.md](references/frame.md) | Framed Problem Brief (canonical terms, external oracle, empirical vs preference split) |
| Fuzzy idea, new feature, or feasibility spike | **Spark** (Spike / Bounded / Architectural) | [references/spark.md](references/spark.md) | 2–3 sentence probe plan, chat design, or `docs/specs/YYYY-MM-DD-<topic>-design.md` |
| Existing proposal needing adversarial trade-off stress-test | **Grill** (Lightweight Trade-Off vs Watershed ADR) | [references/grill.md](references/grill.md) | In-chat `-> Recommended` consensus (Lightweight) or numbered MADR (Watershed) |
| Unknown library, API, spec, or comparative tech survey | **Research** (Evidence-Graded Retrieval) | [references/research.md](references/research.md) | Graded Research Brief (`A`/`B`/`C`/`UNVERIFIED` + locators) |
| Locked architectural decision ready to document | **ADR** (Repo-Local MADR) | [templates/adr-template.md](templates/adr-template.md) | `{repo_root}/docs/adr/NNNN-<slug>.md` + index update |

- **External Docs Grounding**: Check existing codebase files and dependencies first; use `context7` / `fetch` when available (else official docs/RFCs) before broad web search.
- **Not UI/Visual Design**: Decline layout, typography, color, or styling exploration here; keep focus on functional flows, system boundaries, and contracts.

---

## Four Known Defect Classes Pre-Check (MUST on Architectural Specs & Grills)

Before closing any architectural spec or Watershed ADR grill, explicitly answer or mark N/A with reason:
1. **Error-classification width**: Which failures are permanent vs retryable, and does the caller actually log/read the root cause rather than only a status code?
2. **Cancelled-context teardown**: On cancel/abort paths, does the final status/cleanup write use a detached non-cancelled context?
3. **Progress semantics**: Do progress counters report absolute state rather than per-run deltas (staying accurate across resume and no-op runs)?
4. **One rule, two implementations**: Can a boundary rule or threshold exist in two places and drift?

Full field evidence and the Frontier Round Protocol (1–2 numbered questions/round, always stating `-> Recommended`) live in [references/grill.md](references/grill.md).

---

## Handoff Gate

Once the user approves the spec, grill consensus, or ADR:
- **Lightweight Trade-Off + Plan Opt-In (no new/amended ADR)**: The final Frontier question prompt may include an explicit opt-in cue — replying with options alone outputs the consolidated Spec and pauses for confirmation; replying with options plus an explicit transition cue (e.g., `AA + plan` or `go`) locks the Spec and proceeds directly into `dfs-plan`.
- **Contract-sensitive or coordinated implementation**: After spec/ADR approval, hand off to `dfs-plan` to lock implementation and verification before edits. Preserve the approval pause for consequential requirements and design decisions.
- **Known bounded failure**: Once the expected existing behavior is clear, confirm scope and return to `dfs-debug`. For other low-risk bounded work, use `dfs-exec` only if the implementation contract is already locked.

---

## [ANTI] Common Rationalizations & Anti-Patterns

| Rationalization | Real Hazard | Defensive Guard (MUST) |
|---|---|---|
| *"The idea is obvious; I'll jump straight to scaffolding code."* | Speculative architecture and misaligned rework. | Stop before coding; obtain explicit human approval first. |
| *"I'll dump 10 architectural questions at once to be thorough."* | Cognitive overload produces superficial answers. | Frontier Protocol: ask 1–2 numbered questions per round with `-> Recommended`. |
| *"I'll skip proposing a recommendation to stay neutral."* | Decision paralysis; wastes human review cycles. | Always state a concrete `-> Recommended` option backed by YAGNI. |
| *"I'll ask the human to pick between two measurable technical options instead of testing them."* | Forces blind guessing on empirical questions and wastes human review cycles. | Separate empirical forks (Spike/prototype with observed data) from preference choices; ask humans only what experiments cannot settle. |
| *"It's one line, so I can implement a permission or gate change without a plan."* | A small diff can change who is authorized or what evidence CI accepts. | Use `dfs-plan` for contract-sensitive changes, regardless of diff size. |
| *"I remember this library API / last ADR number without checking."* | API drift, fabricated claims, and ADR numbering collisions. | Verify APIs via `context7`/`fetch` (Tier A) and scan `docs/adr/` on disk for `NNNN`. |
| *"We can skip the ADR or leave edge cases TBD for coding."* | Decision evaporation and mid-implementation blocking bugs. | Watershed ADR grills MUST write `docs/adr/NNNN-*.md` with at least one discarded option and negative consequence; zero `TODO`/`TBD`. |

---

## Checkable Completion Criterion

- **Frame**: Raw files/input inspected; every cited term/prior-art link verified or cut (zero padded citations); external verification oracle named; empirical forks separated from human preference choices; Framed Problem Brief ends with an explicit next route.
- **Spark**: Classification announced (Spike / Bounded / Architectural); zero `TODO`/`TBD` in deliverable; explicit human approval recorded; contract-sensitive or coordinated work handed off to `dfs-plan`.
- **Grill**: Lightweight Trade-Off closes with explicit user-confirmed `-> Recommended` choice in chat; Watershed ADR closes with all 4 Known Defect Classes addressed and a numbered MADR written to `docs/adr/NNNN-<slug>.md`.
- **Research**: Every claim graded `A`/`B`/`C` with locator + version/date pin, or explicitly marked `UNVERIFIED` with blocker; conflicts reported verbatim.
- **ADR**: Physical scan of `docs/adr/` performed; all 5 MADR sections populated (including >=1 discarded option and >=1 negative consequence/guardrail); `docs/adr/README.md` or repo index updated if present.
