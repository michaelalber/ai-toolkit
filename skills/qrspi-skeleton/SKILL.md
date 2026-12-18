---
name: qrspi-skeleton
audience: team
description: >
  QRSPI Skeleton phase, greenfield mode only: scaffolds a runnable walking skeleton for a NEW
  system from the accepted ADRs, walks one vertical slice through every layer, wires the fitness
  functions as CI gates, and proves it with a real CI run that exits 0. Use for "/qrspi-skeleton
  <project>", "scaffold the walking skeleton for X" or "stand up V0 of X with CI".
---

# QRSPI Skeleton (greenfield)

## Core Philosophy

The Skeleton phase makes the architecture **executable**. A walking skeleton is a tiny end-to-end
implementation that exercises every architectural layer and carries the build/test/deploy harness --
runnable from day one, grown rather than thrown away (this is what distinguishes it from a spike).
This phase consumes the accepted ADRs + `architecture.md`, selects the matching archetype recipe,
scaffolds a runnable repo around the **one** vertical slice that walks end-to-end, lands the specified
fitness functions as CI gates, and proves it with a real command: CI green, or the phase is not done.
The failure this prevents is the **aspirational skeleton** -- a scaffold that "should run" but was
never executed. `ci_green` is a captured command result, never a claim. This is why Skeleton runs on
the `qrspi-builder` agent (edit access), on the far side of the alignment phases' edit boundary.

**Non-Negotiable Constraints:**
1. ARCHITECTURE-GATED -- never start without `architecture.md` (status: complete) + the accepted
   `docs/adr/NNNN-*.md` on disk; the stack comes from the ADRs, never invented
2. EXECUTABLE, NOT ASPIRATIONAL -- the exit gate is a real CI/test run with exit 0; `ci_green` is a
   captured command result; you CANNOT report COMPLETE with `ci_green: false`
3. ONE WALKING SLICE -- scaffold exactly one vertical slice end-to-end through every layer (delegate
   to a `feature-slice`/`*-scaffold` skill); breadth is later slices, not now
4. FITNESS FUNCTIONS ARE GATES -- every fitness function `architecture.md` specified is wired into CI
   as merge-blocking (delegate to `fitness-functions`); their passing is PART OF CI green
5. RECIPE, NOT RIGID REPO -- archetype recipes are instructions you adapt to the ADRs, never
   copy-paste templates; over-constraint re-introduces the magic-words trap greenfield QRSPI exists to avoid

## Workflow

```
PRE-FLIGHT
    [ ] Locate the project folder thoughts/shared/qrspi/YYYY-MM-DD-{slug}/
    [ ] questions.md says mode: greenfield. brownfield -> STOP; the codebase exists, run /qrspi-plan
    [ ] Read architecture.md (status: complete) + the accepted docs/adr/NNNN-*.md.
        If absent -> STOP; route the user to /qrspi-spec
    [ ] Read the fitness-function spec table from architecture.md
    [ ] DETECT archetype: match the ADR stack declaration to references/archetypes/<archetype>.md by
        name; no match -> the generic "declare-stack-and-generate" recipe

SCAFFOLD  (archetype recipe (+) feature-slice scaffolder)
    Repo layer (archetype recipe): project layout, CI workflow, health check, observability hook,
      secure-by-default config -- the repo+CI scaffold the feature-slice tools do NOT supply
    Slice layer: invoke feature-slice or the matching *-scaffold skill for the ONE vertical slice
      that walks every layer end-to-end

GATE  (land the fitness functions)
    For each fitness function specified in architecture.md: invoke fitness-functions to author it and
    wire it into CI as a merge-blocking gate, traced to its ADR id.

VERIFY  (the exit gate -- a real command, not a claim)
    Run the scaffolded project's CI / test suite via Bash. Require exit 0 (build + unit + lint +
    fitness gates all green). ci_green is the captured result.
    If non-zero -> fix and re-run; never report COMPLETE with ci_green: false.

WRITE
    thoughts/shared/qrspi/YYYY-MM-DD-{slug}/skeleton.md (status: complete): what the skeleton
    instantiates, which layers it walks, CI status, the landed fitness gates, and the SLICE BACKLOG
    for /qrspi-plan.

REPORT
    skeleton.md path · archetype used · layers walked · CI status (green) · fitness gates landed ·
    slice backlog count · "Review, then start a NEW session and run /qrspi-plan"
```

**Exit criteria:** a runnable repo scaffolded from the ADR stack; the one walking slice exercises
every architectural layer; every specified fitness function wired as a merge-blocking CI gate; the
CI/test suite RAN and exited 0 (`ci_green: true`); `skeleton.md` written with the slice backlog; user
told to review before `/qrspi-plan`.

## Output Template

See `references/skeleton-template.md` for the `skeleton.md` structure (what the skeleton instantiates,
CI status, landed gates, slice backlog) and the recipe-not-rigid-repo principle, and
`references/archetypes/<archetype>.md` for the per-archetype repo+CI recipe: `python-mcp-server.md`,
`dotnet-blazor-vertical-slice.md`, `python-fastapi-service.md`, `eval-harness.md`.
