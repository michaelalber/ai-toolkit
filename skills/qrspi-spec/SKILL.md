---
name: qrspi-spec
audience: team
description: >
  QRSPI design phase: turns research.md into an agreed design the human approves first.
  Brownfield: a Design Brain-Dump, then a vertically sliced Structure Outline with one acceptance
  test per slice, in spec.md. Greenfield: MADR ADRs with at least two alternatives, a C4 Context
  and Container in Mermaid, and fitness functions, in architecture.md. Use for "/qrspi-spec
  <feature>", "spec out X" or "write the ADRs for new X".
---

# QRSPI Spec

## Core Philosophy

The Spec phase turns objective research into an agreed design BEFORE any plan or code exists. The
hard human gate is the point -- catching a wrong approach here costs minutes; catching it in code
costs hours. Read `mode` from `questions.md`:
- **brownfield:** two movements in `spec.md` -- a **Design Brain-Dump** the human performs "brain
  surgery" on, then a **Structure Outline** of signatures and vertical slices. Maps the source
  workflow's stages 3 and 4 (`references/stage-mapping.md`).
- **greenfield:** the system finally **chooses**. Lock the path-dependent decisions as MADR ADRs
  with real alternatives, draw the C4, and specify the fitness functions that will gate them.
  Load `references/greenfield-architecture.md` and follow its workflow instead of the one below.

Both modes start from a **domain language** table (terms, invariants, bounded contexts) and a
**security** table from `owasp-security-review` (per-change Secure-by-Design mode). For deeper
domain modeling use the `design` skill's domain mode.

**Non-Negotiable Constraints:**
1. RESEARCH-GATED -- never start without an objective `research.md` on disk; never design from memory
2. PROPOSE, STOP, THEN LOCK -- present the Brain-Dump (brownfield) or the proposed ADR set
   (greenfield) and WAIT; only explicit human approval sets `design_approved: true` /
   `adrs_aligned: true`
3. VERTICAL SLICES -- the Structure Outline slices work end to end with a checkpoint per slice;
   never organize by horizontal layer
4. SIGNATURES, NOT IMPLEMENTATIONS -- the outline is a "C header file": types and signatures, no bodies
5. ALTERNATIVES REQUIRED (greenfield) -- every ADR carries >= 2 considered options; a measurable
   quality attribute gets >= 1 fitness function

## Workflow

```
PRE-FLIGHT
    [ ] Locate the feature folder thoughts/shared/qrspi/YYYY-MM-DD-{slug}/
    [ ] Read research.md (status: complete). If absent -> STOP; route the user to /qrspi-research
    [ ] Read the answered questions.md for design intent and mode
    [ ] mode: greenfield -> load references/greenfield-architecture.md; follow it; STOP here

BRAIN-DUMP  (brownfield movement 1 -- the design, no signatures yet)
    Write spec.md Movement 1 (status: draft, design_approved: false): current state (cited),
    desired behavior, DOMAIN LANGUAGE (terms, invariants, bounded context touched -- reuse the
    codebase's names), design decisions with rejected options, and a SECURITY CONSTRAINTS table
    (trust boundaries, threats, mitigations) from `owasp-security-review` per-change mode.

STOP-LOOP  (the human gate)
    Present Movement 1 and WAIT. Revise and re-present on every redirection.
    Only an explicit human approval sets design_approved: true.

STRUCTURE-OUTLINE  (movement 2 -- only after design_approved: true)
    Signatures/types named in the domain language (no bodies); VERTICAL slices, smallest valuable
    increment first, each with an acceptance test stated as behavior (given/when/then) that
    becomes the slice's first RED test; each security mitigation mapped to the slice that verifies it.
    Set status: ready-for-review.

REPORT
    Artifact path · slice list · "Review, then start a NEW session and run /qrspi-plan"
    (greenfield: "... run /qrspi-skeleton")
```

**Exit criteria:** brownfield -- `spec.md` holds an approved Brain-Dump (domain language, security
constraints) plus a vertically sliced Structure Outline with one acceptance test per slice,
`status: ready-for-review`, `design_approved: true`. Greenfield -- the exit criteria in
`references/greenfield-architecture.md` (accepted ADRs, C4, `fitness_functions_specified > 0`).

## Output Template

Brownfield: `references/spec-template.md` (the `spec.md` structure) and
`references/stage-mapping.md` (source stages -> QRSPI phases). Greenfield:
`references/greenfield-architecture.md` (the workflow), `references/greenfield-adr-template.md`
(MADR, Considered Options required), `references/greenfield-c4-conventions.md` (Mermaid C4 and the
`architecture.md` shape) and `references/greenfield-fitness-spec.md` (the fitness-function spec
table that hands off to `fitness-functions`).
