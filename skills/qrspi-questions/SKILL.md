---
name: qrspi-questions
audience: team
description: >
  QRSPI Questions phase, first step for a feature in an existing codebase (brownfield) or a new
  system from scratch (greenfield): sets the mode, sizes the work and writes the unknowns as
  answerable questions to questions.md, then stops for the human. It asks; it does not answer.
  Use for "/qrspi-questions <feature>", "what don't we know about X" or "new project from scratch".
---

# QRSPI Questions

## Core Philosophy

The Questions phase is the first alignment gate of QRSPI. Before any research or design, the agent
surfaces every unknown as a targeted question and STOPS for the human to answer. A skipped question
becomes a wrong assumption; a wrong assumption cascades into wrong code. This phase makes the
unknowns explicit and cheap to correct -- one edit in `questions.md`, not a rewrite later.

**Mode** (recorded as `mode:` in `questions.md`; every later phase reads it):
- **brownfield:** a feature in an EXISTING codebase. Research maps the code; Spec writes `spec.md`.
- **greenfield:** a NEW system (V0/V1), no codebase yet. Research maps the solution landscape;
  Spec writes ADRs + `architecture.md`; a Skeleton phase runs before Plan; Implement ends with
  graduation to brownfield. The danger is a narrow question set that silently commits the design.

**Route** (brownfield only, by uncertainty and blast radius; greenfield is always full):
- **Direct:** known, isolated, reversible change on an existing pattern; no contract, schema,
  trust-boundary or architectural decision -> `tdd-loop`, no QRSPI artifacts.
- **Light:** clear 1–3 slice feature on existing architecture -> `qrspi-research`, then
  `qrspi-plan` writes a combined design/plan (no `spec.md`).
- **Full:** ambiguous requirements, several viable designs, public contracts, migrations,
  security/compliance impact or substantial unknowns -> the full sequence.

**Non-Negotiable Constraints:**
1. ASK, never answer -- this phase produces questions, not solutions, designs, or research
2. PROPORTIONAL COVERAGE -- assess every area for the mode; emit only questions that are actually
   unanswered or block design; never manufacture one for information already supplied
3. STOP after writing `questions.md` -- the human answers inline before Research begins
4. One feature folder per feature -- every QRSPI artifact co-locates there, in either mode

## Workflow

```
PRE-FLIGHT
    [ ] Determine the feature slug (kebab-case) and today's date
    [ ] Feature folder = thoughts/shared/qrspi/YYYY-MM-DD-{slug}/   (create if absent)
    [ ] If an ANSWERED questions.md already exists here, this phase is DONE -> route to /qrspi-research
    [ ] MODE: populated codebase the feature extends -> brownfield; new system -> greenfield.
        Unclear -> ask. The human can override.

ROUTE  (brownfield)
    Recommend one route (the human can override):
      DIRECT: no QRSPI artifacts, route to `tdd-loop` and STOP.
      LIGHT: route to /qrspi-research then /qrspi-plan.
      FULL: route to /qrspi-research.

SURFACE
    brownfield areas: domain language (terms, invariants, bounded context) · data model ·
      API contract · UI/UX · integration points · auth · testing (acceptance behavior) ·
      edge cases · migration · SECURITY & TRUST BOUNDARIES
    greenfield areas: functional scope · quality attributes (-ilities) · integration / external
      systems · compliance / regulatory · deployment / runtime target · data & domain model ·
      SECURITY & TRUST BOUNDARIES (identity, auth, PII/CUI, threat surface)
    For each unknown, write a specific, answerable question -- never a vague prompt
    Group by area; mark any that BLOCK design as [BLOCKING]
    Use `owasp-security-review` (per-change Secure-by-Design mode) to find the security questions.

WRITE
    thoughts/shared/qrspi/YYYY-MM-DD-{slug}/questions.md
    brownfield: references/questions-template.md (route: direct | light | full)
    greenfield: references/greenfield-questions-template.md (route: full)
    Set mode: brownfield | greenfield, status: awaiting-answers

STOP
    Tell the user: answer the questions inline in questions.md, then start a NEW session
    and run /qrspi-research. Do NOT proceed to Research yourself.
```

**Exit criteria:** `questions.md` written with `mode`, `route` and status `awaiting-answers`;
every area for the mode assessed, blocking items flagged; user told to answer inline and start a
fresh Research session.

## Output Template

`references/questions-template.md` (brownfield) and `references/greenfield-questions-template.md`
(greenfield) hold the `questions.md` structure and frontmatter, plus AI discipline and error
recovery.
