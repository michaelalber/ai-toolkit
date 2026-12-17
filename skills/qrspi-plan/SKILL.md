---
name: qrspi-plan
audience: team
description: >
  QRSPI Plan phase: turns an approved spec.md (Full route), or a compact design (Light route),
  into a mechanically executable plan.md of vertical slices with exact file paths, a test-first
  step and a verification command per phase; refuses horizontal-layer plans. Use for
  "/qrspi-plan <feature>" or "turn the spec into an implementation plan".
---

# QRSPI Plan

## Core Philosophy

The Plan phase turns the approved spec into an implementation contract the Implement phase can
execute WITHOUT judgment, invention, or discovery. The spec already settled the design and the
vertical slices; Plan makes each slice mechanical -- exact file paths, exact changes, a test-first
step, and an automated verification command. Its one hard gate is **vertical, not horizontal**: a
plan organized by technical layer (all models, then all services, then all UI) is rejected before
it is written. Each phase must deliver an end-to-end testable increment, inherited from the spec's
slices.

**Non-Negotiable Constraints:**
1. DESIGN-GATED -- never plan without an approved design (approved `spec.md` for Full, or a compact design section in `plan.md` for Light); never plan from memory
2. VERTICAL OR REFUSE -- if phases organize by horizontal layer, STOP and re-slice before writing
3. MECHANICAL, NO SOURCE -- every change names an exact file path ("the service layer" is not a path);
   change descriptions and illustrative snippets only, never full implementations
4. TESTS FIRST, EVERY PHASE VERIFIABLE -- any phase adding behavior opens with a failing-test step (RED)
   before the code step; each phase carries an automated command (build / test / lint) and a rollback
5. BATCHED DETAIL -- detail only the next one slice (default) or up to three (requested); leave later slices as outcome statements

## Workflow

```
PRE-FLIGHT
    [ ] Locate the feature folder thoughts/shared/qrspi/YYYY-MM-DD-{slug}/
    [ ] Read `route:` from questions.md (light | full); absent -> ask the human
    [ ] If FULL: Read spec.md. If absent -> STOP; route the user to /qrspi-spec
        Confirm spec.md status: approved AND design_approved: true.
        If ready-for-review -> ask the human to approve; on an explicit yes set status: approved, else STOP
    [ ] If LIGHT: Prepare to incorporate compact design into plan.md. Read research.md for citations.

RE-SLICE GATE  (the vertical-not-horizontal refusal)
    Inspect the intended phases. If any phase completes a whole layer (all models, then all
    services, then all UI), STOP and re-slice so each phase is an end-to-end increment.
    Do NOT proceed to WRITE until every phase is a vertical slice.

WRITE  (only after the gate passes)
    If LIGHT: draft the compact design section (≤200 lines; contents in references/plan-template.md).
    For each slice/phase: exact file paths · REMOVE/ADD change descriptions · a RED test step
    (the spec's acceptance test first) before the code step · an automated verification command ·
    a security verification step for the slice's SEC ids · a rollback line.
    Add "What we're NOT doing" (scope boundaries) and a rollback plan.
    Write plan.md, status: ready-for-review.

REPORT
    Artifact path · phase list (one line each) · "Review/approve, then start a NEW session and run /qrspi-implement"
```

**Exit criteria:** `plan.md` holds vertically sliced phases, each with exact paths, a test-first
step, an automated verification command, and a rollback; a "What we're NOT doing" list is present;
`status: ready-for-review`; user told to review/approve before `/qrspi-implement`.

## Output Template

See `references/plan-template.md` for the full `plan.md` structure, frontmatter, per-phase shape
(exact paths, RED/GREEN test steps, verification commands, rollback), and the horizontal-vs-vertical
worked example. Load on demand for AI discipline and error recovery.
