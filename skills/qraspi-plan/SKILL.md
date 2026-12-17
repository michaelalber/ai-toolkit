---
name: qraspi-plan
audience: team
description: >
  QRASPI Plan phase for a NEW system: turns the next slice from the skeleton backlog into a
  mechanically executable plan-{slice}.md with exact file paths, a test-first step and a
  verification command that keeps the fitness gates green; refuses horizontal-layer plans. Use
  for "/qraspi-plan <project>", "plan the first slice of new X" or "plan the next increment on
  the skeleton".
---

# QRASPI Plan

## Core Philosophy

Greenfield grows **one vertical slice at a time on top of the green walking skeleton**. Skeleton
already stood the architecture up, landed the fitness gates, and enumerated a slice backlog; Plan
takes the **next unbuilt backlog slice** and makes it mechanically executable -- exact file paths, a
test-first step per phase, an automated verification command -- without re-opening the architecture.
Its one hard gate is **vertical, not horizontal**: a slice plan organized by technical layer (all
models, then all services, then all UI) is rejected before it is written.

**Non-Negotiable Constraints:**
1. SKELETON-GATED -- never plan without `skeleton.md` (status: complete, `ci_green: true`) on disk;
   the slice comes from the skeleton's backlog, never from memory
2. ONE BACKLOG SLICE -- plan the next unbuilt slice from `skeleton.md`'s backlog (default), producing
   `plan-{slice}.md`; never re-plan a built slice or invent scope the backlog does not name
3. VERTICAL OR REFUSE -- if the slice's phases organize by horizontal layer, STOP and re-slice first
4. MECHANICAL, NO SOURCE -- every change names an exact file path; descriptions and illustrative
   snippets only, never full implementations. "The service layer" is not a path.
5. ARCHITECTURE-RESPECTING -- honor the accepted ADRs and fitness gates; a plan whose verification
   would fail a gate is invalid. Do NOT re-open the ADRs -- that is /qraspi-architecture
6. BATCHED DETAIL -- detail only the next one slice (default) or up to three (requested); leave later slices as outcome statements.

## Workflow

```
PRE-FLIGHT
    [ ] Locate the project folder thoughts/shared/qraspi/YYYY-MM-DD-{slug}/
    [ ] Read skeleton.md. If absent -> STOP; route to /qraspi-skeleton
    [ ] Confirm status: complete AND ci_green: true -- else STOP; it must stand up green first
    [ ] Read the SLICE BACKLOG; pick the next unbuilt slice (default) or the one the user named
    [ ] Skim the accepted docs/adr/ + the fitness gates this slice's verification must keep green

RE-SLICE GATE  (the vertical-not-horizontal refusal)
    Inspect the intended phases. If any phase completes a whole layer (all models, then all
    services, then all UI), STOP and re-slice so each phase is an end-to-end increment.

WRITE  (only after the gate passes)
    For the chosen backlog slice: exact file paths · change descriptions · a RED test step before
    the code step · a verification command (tests AND fitness gates) · a security verification step
    mapped from the architecture ADRs · a rollback line ·
    "What we're NOT doing" (scope boundaries). Write plan-{slice}.md, status: ready-for-review.

REPORT
    Artifact path · slice planned · phase list · backlog remaining ·
    "Review/approve, then start a NEW session and run /qraspi-implement"
```

**Exit criteria:** `plan-{slice}.md` holds vertically-sliced phases for ONE backlog slice, each with
exact paths, a test-first step, a verification command that keeps the fitness gates green, and a
rollback; a "What we're NOT doing" list is present; `status: ready-for-review`.

## Output Template

See `references/plan-slice-template.md` for the full `plan-{slice}.md` structure, per-phase shape
(paths, RED/GREEN steps, verification, rollback), and the horizontal-vs-vertical worked example. Load on demand for AI discipline and error recovery.
