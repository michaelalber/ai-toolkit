---
name: qrspi-research
audience: team
description: >
  QRSPI Research phase: maps facts, never recommendations, into research.md. Brownfield: what an
  existing codebase contains, ticket-hidden, through three parallel read-only subagents, with
  file:line citations. Greenfield: the solution landscape (libraries, prior art, patterns,
  constraints) from cited sources. Needs an answered questions.md. Use for "/qrspi-research
  <feature>" or "map what exists for X before designing".
---

# QRSPI Research

## Core Philosophy

Research maps what EXISTS -- never what the feature wants. The failure it prevents depends on the
mode in `questions.md`:
- **brownfield -- the biased map.** Loading the ticket or feature goal steers the map toward a
  predetermined design. Run three read-only subagents on a NEUTRAL topic string and synthesize one
  objective artifact.
- **greenfield -- the premature solution.** Quietly picking a stack before Spec has weighed a single
  trade-off. Catalog libraries, prior art, patterns and constraints; turn every comparative judgment
  into an open question for Spec. Sub-mode (`references/greenfield-landscape-vs-codebase.md`):
  **external-domain** (no codebase; web sources) or **inherited-repo** (a new component inside an
  existing repo; the brownfield subagent path).

**Non-Negotiable Constraints:**
1. FIREWALL -- brownfield and inherited-repo: never load the ticket or feature description; pass
   ONLY a neutral topic string (areas and component names) to the subagents. Greenfield: no
   recommendations, no stack pick (`recommendations_made: false`)
2. OBJECTIVE only -- facts, no opinions or design; convert any judgment into an open question
3. PARALLEL subagents -- spawn `research-file-locator`, `research-code-analyzer` and
   `research-pattern-finder` concurrently via the subagent tool (Agent in Claude Code, task in
   OpenCode); never serially. With NO subagent support (Pi), run the SEQUENTIAL FALLBACK
4. CITE every claim -- `file:line` for code, source + credibility for the web; uncited claims are dropped

## Workflow

```
PRE-FLIGHT
    [ ] Locate the feature folder thoughts/shared/qrspi/YYYY-MM-DD-{slug}/
    [ ] Read questions.md. Absent -> STOP; route to /qrspi-questions. Status not answered, or a
        [BLOCKING] item without an answer -> STOP; ask the human to answer it first
    [ ] Read mode (brownfield | greenfield). Greenfield: DETECT external-domain vs inherited-repo
    [ ] Derive a NEUTRAL topic string (areas, components, domain terms only)
    [ ] Record the current commit if a repo exists: git log --oneline -1

GATHER
    brownfield / inherited-repo -- spawn concurrently, passing ONLY the neutral topic string:
      @research-file-locator   -- "Find all files related to: {neutral topic}"
      @research-code-analyzer  -- "Analyze the implementation of: {neutral topic}"
      @research-pattern-finder -- "Find patterns and conventions related to: {neutral topic}"
      Wait for ALL THREE before synthesizing
    SEQUENTIAL FALLBACK (no subagents, e.g. Pi) -- the same three passes in order, each written
      to the folder before the next, then synthesize from those files:
      LOCATE -> research-locate.md · ANALYZE -> research-analyze.md · PATTERN -> research-pattern.md
    greenfield external-domain -- survey libraries, prior art, patterns and constraints via
      web search/fetch; score source credibility; facts + citations

SYNTHESIZE
    brownfield: overview, findings, code references, patterns, open questions
    greenfield: overview, landscape findings, options on the table (NOT a pick), constraints,
      open questions
    Convert every opinion into an open question. Compact to <= ~200 lines.

WRITE
    thoughts/shared/qrspi/YYYY-MM-DD-{slug}/research.md   status: complete
    brownfield: references/research-template.md · greenfield: references/greenfield-research-template.md

REPORT
    Artifact path · 3-5 key facts · open questions · next, in a NEW session:
    /qrspi-spec (full route or greenfield) or /qrspi-plan (light route)
```

**Exit criteria:** `research.md` written objective-only; every claim cited; brownfield: all three
subagent outputs incorporated; greenfield: sub-mode recorded and `recommendations_made: false`;
open questions surfaced; user told to review before the next phase.

## Output Template

`references/research-template.md` (brownfield) and `references/greenfield-research-template.md`
(greenfield) hold the `research.md` structure; `references/greenfield-landscape-vs-codebase.md`
holds sub-mode detection and the per-mode evidence rules.
