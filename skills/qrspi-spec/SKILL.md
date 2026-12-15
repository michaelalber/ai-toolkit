---
name: qrspi-spec
audience: team
description: >
  QRSPI Spec phase -- a Design Brain-Dump the human redirects ("brain surgery"), followed by a
  vertically-sliced Structure Outline. Use for "/qrspi-spec <feature>", "design discussion for X",
  "structure outline for X", "spec out X from the research". Do NOT use for an open-ended design
  chat (use spec-coach); this phase consumes research.md and produces an approved spec.md.
---

# QRSPI Spec

> "Plans are worthless, but planning is everything."
> -- Adapted from Dwight D. Eisenhower

## Core Philosophy

The Spec phase turns objective research into an agreed design BEFORE any plan or code exists. It
runs two movements: a **Design Brain-Dump** the human performs "brain surgery" on, then a
**Structure Outline** of signatures and vertical slices. The hard human gate between them is the
point -- catching a wrong approach here costs minutes; catching it in code costs hours. Spec maps
the source workflow's stages 3 (Design Discussion) and 4 (Structure Outline); see
`references/stage-mapping.md`.

**Non-Negotiable Constraints:**
1. RESEARCH-GATED -- never start without an objective `research.md` on disk; never design from memory
2. BRAIN-DUMP FIRST, STOP -- present the Design Brain-Dump and WAIT; do not write the Structure
   Outline until the human approves (`design_approved: true`)
3. VERTICAL SLICES -- the Structure Outline slices work mock-API -> front-end -> database with a
   checkpoint per slice; never organize by horizontal layer
4. SIGNATURES, NOT IMPLEMENTATIONS -- the outline is a "C header file": types and signatures, no bodies
5. CONTEXT BUDGET: keep utilization under 40%. At 60%, write `spec.md` with progress and tell the
   user to start a fresh session.

## Workflow

```
PRE-FLIGHT
    [ ] Locate the feature folder thoughts/shared/qrspi/YYYY-MM-DD-{slug}/
    [ ] Read research.md (status: complete). If absent -> STOP; route the user to /qrspi-research
    [ ] Read the answered questions.md for design intent

BRAIN-DUMP  (movement 1 -- the design, no signatures yet)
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
```

**Exit criteria:** `spec.md` holds an approved Brain-Dump (with domain language and security
constraints) plus a vertically-sliced Structure Outline with one acceptance test per slice;
`status: ready-for-review`; `design_approved: true`; user told to review before `/qrspi-plan`.

## State Block

```
<qrspi-spec-state>
phase: PRE-FLIGHT | BRAIN-DUMP | STOP-LOOP | STRUCTURE-OUTLINE | REPORT | COMPLETE
feature_folder: thoughts/shared/qrspi/YYYY-MM-DD-{slug}/
research_present: true | false      # MUST be true to proceed
design_approved: true | false       # MUST be true before the Structure Outline
brain_dump_revisions: [count]
slices_outlined: [count]
context_budget: under-40 | approaching-60 | checkpoint-now
status: draft | ready-for-review | approved
</qrspi-spec-state>
```

## Output Template

See `references/spec-template.md` for the full `spec.md` structure and frontmatter, and
`references/stage-mapping.md` for the 8-stage source -> 5-phase QRSPI mapping.

## Integration with Other Skills

| Skill | Relationship |
|-------|-------------|
| `qrspi-research` | Prior phase. Its objective `research.md` is the factual ground for the Brain-Dump. |
| `qrspi-plan` | Next phase. Consumes the approved `spec.md`; refuses to plan without it. |
| `owasp-security-review` | Per-change Secure-by-Design mode: expert provider for risk identification and mitigation mapping in the Structure Outline. |
| `dotnet-vertical-slice` / `python-feature-slice` / `rust-feature-slice` | Stack scaffolders for the vertical slices the Structure Outline defines. |
| `spec-coach` | Use instead for an open-ended interactive design chat; `qrspi-spec` is a gated brain-dump -> outline. |
