# Skill Quality Scoring Rubric (Lean Layout)

Parsed at run time by `skill-evals scorecard` (L4).

House rules (2026-12-15): a skill earns its place only if the model gets the task wrong without it,
it is a repeatable workflow, it cannot be a script or template, and it beats no skill on a measured
task (L2/L3). Required sections are Core Philosophy and Workflow; State Block, Output Template,
Integration and `references/` are optional.

Apply each dimension independently. Apply each dimension independently.
Assign an integer 1–5 based on the evidence criteria below. The rubric scores a full-template skill
against the 5-section lean layout: lean SKILL.md, depth in `references/`.

**Applicability — minimal/exempt-tier skills:** Dimensions 3–8 each assume the skill is attempting
the 5-section layout (Dimension 3 grades the layout as a whole; 4, 5, 6, 7 each grade one specific
section — Workflow, State Block, Output Template, Integration; 8 grades depth relocated to
`references/`, which only exists once the layout was attempted). A skill with **zero** of the five
canonical section headings (a minimal-tier mode switch, a conversational skill like `grilling`, a
vocabulary provider like `domain-model`) was never attempting this layout by design — grading it
against these six dimensions is a category error, not a finding. Score it on Dimensions 1, 2, 9, 10
only, and rescale the verdict thresholds below to the applicable max (5 points × dimensions
scored) instead of the full 50. A minimal-tier skill that *does* adopt all 5 sections by choice
(the QRSPI/QRASPI phase drivers, `tdd-loop`) is graded on all 10 as normal —
applicability is decided by measured section count, never by tier label alone.

**Score thresholds:**

| Total | Verdict | Action |
|-------|---------|--------|
| 45–50 | EXEMPLARY | No action required. |
| 35–44 | PASS | Minor improvements welcome but not blocking. |
| 25–34 | REVISE | List specific defects. Schedule revision. |
| < 25 | DEPRECATE | Draft a replacement spec before revising. |

---

## Dimension 1 — Trigger Precision

Does the `description:` field trigger correctly and only in the right scenarios?

| Score | Criteria |
|-------|----------|
| 5 | Domain-specific nouns and action verbs. Would not trigger on adjacent skills. Includes "Do NOT use when..." with ≥ 2 specific negative scenarios and named alternatives. |
| 4 | Strong positive trigger. Negative clause present but only 1 scenario named, or alternative not specified. |
| 3 | Moderately specific positive trigger. Negative clause present but vague. |
| 2 | Generic positive trigger (e.g., "use for .NET development"). No negative clause. |
| 1 | Missing, one sentence only, or only hedging language. No negative trigger. |

## Dimension 2 — Core Philosophy + Non-Negotiable Constraints

Does Core Philosophy set hard boundaries and absorb the Critical/High principles as constraints?

| Score | Criteria |
|-------|----------|
| 5 | 3–5 numbered Non-Negotiable Constraints as imperatives; each testable. The skill's Critical/High principles are represented here (full table lives in references). |
| 4 | Constraints present but ≤ 2, or some stated as preferences rather than hard rules. |
| 3 | Philosophy present but no explicit constraints list; rules embedded in narrative. |
| 2 | Purely narrative, no actionable constraints. |
| 1 | Missing, or one-sentence description only. |

## Dimension 3 — Lean Layout Discipline

Does SKILL.md follow the 5-section layout and stay within budget?

| Score | Criteria |
|-------|----------|
| 5 | Core Philosophy and Workflow present; any optional sections (State Block, Output Template, Integration) in canonical order; no other `##` sections. SKILL.md ≤ 200 lines. No inline principle/anti-pattern/error-recovery tables. |
| 4 | Required sections present; ≤ 250 lines; at most one heavy table still inline. |
| 3 | 1–2 extra sections, or 250–320 lines, or depth that belongs in references still inline. |
| 2 | Still on the legacy 10-section shape, or 320–400 lines. |
| 1 | > 400 lines, or depth fully inline with no references offload. |

## Dimension 4 — Workflow Completeness

Is the Workflow a deterministic decision tree an agent can execute?

| Score | Criteria |
|-------|----------|
| 5 | Every step is an imperative; all conditionals have explicit branches; exit criteria stated. Long decision trees/step prose are offloaded to references with a pointer. |
| 4 | Most steps imperative; one or two open-ended; exit criteria present. |
| 3 | Mixes imperatives and narrative; no exit criteria. |
| 2 | Numbered list of phases with minimal detail; no branching. |
| 1 | Missing, or describes what the skill does rather than how to execute it. |

## Dimension 5 — State Tracking

Can a multi-turn run be resumed, without a state block the skill does not need?

| Score | Criteria |
|-------|----------|
| 5 | No state block because progress is already recorded in a file on disk or the skill is single-turn; or a 3–5 field block with a unique tag derived from the skill name. |
| 4 | State block present and unique, but carries more fields than resuming needs. |
| 3 | State block present but its tag does not derive from the name, or it duplicates a progress file. |
| 2 | Tag conflicts with another skill outside a declared family (potential collision). |
| 1 | Multi-turn skill with no way to resume: no state block and no progress file. |

## Dimension 6 — Output Template as Pointers

Is the output format stated, with long templates named by pointer rather than inlined?

| Score | Criteria |
|-------|----------|
| 5 | Every emitted template/pattern catalog is named with a relative `references/...` pointer; no full templates inline. |
| 4 | Pointers present; one small template still inline. |
| 3 | Mix of pointers and inline templates. |
| 2 | Templates inline in SKILL.md rather than referenced. |
| 1 | No output guidance at all. |

## Dimension 7 — Handoff Declaration

Are the skills this one hands off to named, and do they exist?

| Score | Criteria |
|-------|----------|
| 5 | Every skill this one hands off to or depends on is named (a table is optional), and every name resolves. No implicit handoffs. |
| 4 | Handoffs named; one implied but not stated. |
| 3 | Some handoffs named; others left for the model to guess. |
| 2 | Names skills without saying when to hand off. |
| 1 | Names a skill that does not exist, or hands off with no target named. |

## Dimension 8 — References Value

Does the depth (inline or in `references/`) hold only what the model would get wrong without it?

| Score | Criteria |
|-------|----------|
| 5 | Every reference file carries only what the model would get wrong without it: house conventions, project rules, decision tables. No generic tutorial content. |
| 4 | Mostly house-specific; one section restates what the model already knows. |
| 3 | Half house-specific, half generic background. |
| 2 | Mostly generic content the model already knows. |
| 1 | Depth the skill needs is missing (neither inline nor in references), or references are padding. |

## Dimension 9 — Reference Hygiene

If `references/` exists, is every file named well, pointed at, and navigable?

| Score | Criteria |
|-------|----------|
| 5 | Every reference file is descriptively named and pointed at from SKILL.md; files over 100 lines open with a table of contents. Or no references/ at all because SKILL.md carries everything. |
| 4 | All files pointed at; one long file lacks a table of contents. |
| 3 | A file is present but not pointed at, or names are vague (`notes.md`). |
| 2 | Several files unpointed or redundant with each other. |
| 1 | A pointer names a file that does not exist. |

## Dimension 10 — AI-First Phrasing

Is the prose written for an AI agent — imperatives, no hedging, concrete anchors?

| Score | Criteria |
|-------|----------|
| 5 | Imperatives throughout; no hedging ("you might", "consider"); a concrete example wherever a rule is easy to misread. |
| 4 | Mostly imperative; occasional hedging. |
| 3 | Mix of imperative and narrative; few concrete anchors. |
| 2 | Largely narrative; open-ended conditionals ("use your judgment"). |
| 1 | Narrative throughout; no actionable phrasing. |
