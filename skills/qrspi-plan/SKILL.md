---
name: qrspi-plan
audience: team
description: >
  QRSPI Plan phase: turns an approved design (spec.md on the full route, a compact design on the
  light route, or the next slices from skeleton.md's backlog in greenfield) into a mechanically
  executable plan.md of vertical slices with exact file paths, a test-first step and a
  verification command per phase; refuses horizontal-layer plans. Use for "/qrspi-plan
  <feature>", "turn the spec into an implementation plan" or "plan the next slice".
---

# QRSPI Plan

## Core Philosophy

The Plan phase turns the approved design into an implementation contract the Implement phase can
execute WITHOUT judgment, invention, or discovery. The design already settled the approach; Plan
makes each slice mechanical -- exact file paths, exact changes, a test-first step, and an automated
verification command. Its one hard gate is **vertical, not horizontal**: a plan organized by
technical layer (all models, then all services, then all UI) is rejected before it is written.

One `plan.md` per feature folder, in both modes. Where the slices come from:
- **brownfield full:** the Structure Outline in the approved `spec.md`
- **brownfield light:** a compact design section Plan writes into `plan.md` itself
- **greenfield:** the next unbuilt items of `skeleton.md`'s SLICE BACKLOG; the skeleton's fitness
  gates are live, so every verification command also runs them. Later runs append the next slices.

**Non-Negotiable Constraints:**
1. DESIGN-GATED -- never plan without an approved design (approved `spec.md`; a compact design for
   light; `skeleton.md` with `ci_green: true` plus accepted ADRs for greenfield); never from memory
2. VERTICAL OR REFUSE -- if phases organize by horizontal layer, STOP and re-slice before writing
3. MECHANICAL, NO SOURCE -- every change names an exact file path ("the service layer" is not a path);
   change descriptions and illustrative snippets only, never full implementations
4. TESTS FIRST, EVERY PHASE VERIFIABLE -- any phase adding behavior opens with a failing-test step (RED)
   before the code step; each phase carries an automated command (build / test / lint, plus the
   fitness gates in greenfield) and a rollback
5. BATCHED DETAIL -- detail only the next one slice (default) or up to three (requested); leave
   later slices as outcome statements. Never re-plan a built slice or re-open the design here

## Workflow

```
PRE-FLIGHT
    [ ] Locate the feature folder thoughts/shared/qrspi/YYYY-MM-DD-{slug}/
    [ ] Read mode and route from questions.md; absent -> ask the human
    [ ] FULL: read spec.md. Absent -> STOP; route to /qrspi-spec. Needs status: approved AND
        design_approved: true. If ready-for-review -> ask the human; an explicit yes sets approved, else STOP
    [ ] LIGHT: read research.md for citations; plan.md will carry the compact design
    [ ] GREENFIELD: read skeleton.md. Absent, or not status: complete with ci_green: true -> STOP;
        route to /qrspi-skeleton. Pick the next unbuilt backlog slice (or the one the user named);
        skim the accepted docs/adr/ and the fitness gates its verification must keep green
    [ ] plan.md exists? Read it and the implementation/ logs; add only the next unplanned slices

RE-SLICE GATE  (the vertical-not-horizontal refusal)
    Inspect the intended phases. If any phase completes a whole layer (all models, then all
    services, then all UI), STOP and re-slice so each phase is an end-to-end increment.
    Do NOT proceed to WRITE until every phase is a vertical slice.

WRITE  (only after the gate passes)
    LIGHT: draft the compact design section (≤200 lines; contents in references/plan-template.md).
    For each slice/phase: exact file paths · REMOVE/ADD change descriptions · a RED test step
    (the spec's acceptance test first) before the code step · an automated verification command
    (+ fitness gates in greenfield) · a security verification step for the slice's SEC ids or ADR
    mitigations · a rollback line.
    Add "What we're NOT doing" (scope boundaries) and a rollback plan.
    Write plan.md, status: ready-for-review.

REPORT
    Artifact path · phase list (one line each) · backlog remaining (greenfield) ·
    "Review/approve, then start a NEW session and run /qrspi-implement"
```

**Exit criteria:** `plan.md` holds vertically sliced phases, each with exact paths, a test-first
step, an automated verification command (keeping fitness gates green in greenfield), and a
rollback; a "What we're NOT doing" list is present; `status: ready-for-review`; user told to
review/approve before `/qrspi-implement`.

## Output Template

See `references/plan-template.md` for the full `plan.md` structure, frontmatter, per-phase shape
(exact paths, RED/GREEN test steps, verification commands, rollback), the greenfield additions,
and the horizontal-vs-vertical worked example. Load on demand for AI discipline and error recovery.
