# Greenfield architecture — qrspi-spec

Load this when `questions.md` says `mode: greenfield`. Formerly the `qraspi-architecture` skill
(merged into `qrspi-spec` 2026-12-16); content moved verbatim, names updated. Output:
`architecture.md` + accepted ADRs instead of `spec.md`.

## Core Philosophy

The Architecture phase is where greenfield finally **chooses**. Research mapped the landscape and
refused to pick; Architecture locks the path-dependent decisions -- the ones expensive to reverse
once code exists -- as **MADR ADRs with real alternatives**, then makes each decision *executable* by
specifying the fitness function that will gate it in CI. The failure mode this phase prevents is the
**fait-accompli ADR**: a record that rationalizes a decision already made instead of weighing options
the human can redirect. So every ADR carries >= 2 considered options, is written `proposed`,
presented, and set `accepted` only after the human aligns -- the greenfield analog of `qrspi-spec`'s
"brain surgery" gate. An ADR that names a measurable quality attribute without a fitness function is
an intention with no teeth; this phase requires both. The domain comes first: a **domain language**
table (terms, invariants, bounded contexts) in `architecture.md` names the concepts the ADRs, C4
containers and code will use -- sized to the domain, a few rows for a simple one.

**Non-Negotiable Constraints:**
1. RESEARCH-GATED -- never start without `research.md` (status: complete) on disk; never design from
   memory. The ADR alternatives come from research's "Options on the table".
2. ADRs WITH ALTERNATIVES -- every ADR is MADR format with >= 2 Considered Options; a fait-accompli
   ADR (< 2 real options) cannot reach WRITE
3. ALIGN BEFORE LOCK -- write ADRs `status: proposed`, STOP and present, loop on the human's
   redirection; set `status: accepted` only after approval (`adrs_aligned: true`)
4. FITNESS FUNCTIONS REQUIRED -- every accepted ADR naming a measurable quality attribute gets
   >= 1 specified fitness function; `fitness_functions_specified` MUST be > 0 (authoring delegates
   to the `fitness-functions` primitive, which lands them as CI gates in Skeleton)

## Workflow

```
PRE-FLIGHT
    [ ] Locate the project folder thoughts/shared/qrspi/YYYY-MM-DD-{slug}/
    [ ] Read research.md (status: complete). If absent -> STOP; route the user to /qrspi-research
    [ ] Read the answered questions.md for quality attributes + hard constraints
    [ ] Determine adr_dir: default <target-repo>/docs/adr/ (overridable via --adr-dir / frontmatter)

DRAFT  (domain first, then decisions as PROPOSED ADRs)
    Draft the Domain language section of architecture.md (references/greenfield-c4-conventions.md): terms from
    the answered questions.md, invariants, and bounded contexts with how they relate

    For each path-dependent decision behind research's "Options on the table":
      write a MADR ADR (references/greenfield-adr-template.md), NNNN-kebab-title.md, >= 2 Considered Options,
      status: proposed
    Draft architecture.md: summary + C4 Context & Container in Mermaid (references/greenfield-c4-conventions.md)
      + a fitness-function spec index (references/greenfield-fitness-spec.md)

ALIGN & LOOP  (the "brain surgery" gate -- mirrors qrspi-spec)
    Present the domain language + proposed ADR set + C4. STOP. The human redirects -> revise -> re-present.
    Loop until approved. Only THEN set each ADR status: accepted; adrs_aligned: true.

FITNESS SPEC  (required output)
    For every accepted ADR naming a measurable quality attribute, specify >= 1 fitness function in
    architecture.md (references/greenfield-fitness-spec.md): attribute, threshold, candidate tool, ADR id.
    SECURE-BY-DESIGN: Use `owasp-security-review` (per-change mode) to identify security risks; add a "Security Mapping"
    table to the ADRs/architecture.md: Risk ID, Threat, Mitigation, Verification.
    Authoring/wiring is the fitness-functions primitive's job in Skeleton; this writes the contract.
    fitness_functions_specified > 0.

WRITE
    <target>/docs/adr/NNNN-*.md   (accepted ADRs -- live in the target repo, QRSPI reads them later)
    thoughts/shared/qrspi/YYYY-MM-DD-{slug}/architecture.md   (status: complete; INDEXES the ADRs)

REPORT
    architecture.md path · accepted ADR list · C4 levels drawn · fitness functions specified ·
    "Review, then start a NEW session and run /qrspi-skeleton"
```

**Exit criteria:** `architecture.md` carries an approved domain language table; every ADR is MADR format with >= 2 alternatives and `status: accepted`;
`adrs_aligned: true`; C4 Context + Container drawn in Mermaid; `architecture.md` written and indexes
the accepted ADRs; `fitness_functions_specified > 0`; user told to review before `/qrspi-skeleton`.

## Output Template

See `references/greenfield-adr-template.md` for the MADR ADR structure (Considered Options required),
`references/greenfield-c4-conventions.md` for the Mermaid `C4Context`/`C4Container` conventions and the
`architecture.md` summary shape, and `references/greenfield-fitness-spec.md` for the fitness-function spec table
that hands off to the `fitness-functions` primitive.
