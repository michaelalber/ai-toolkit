---
name: qraspi-questions
audience: team
description: >
  QRASPI Questions phase for a NEW system (greenfield): writes the blocking unknowns across
  scope, quality attributes, integration, compliance, deployment, domain and security to
  questions.md, then stops for the human. Use for "/qraspi-questions <project>", "new project
  from scratch", "greenfield X" or "questions for a brand-new system".
---

# QRASPI Questions

## Core Philosophy

The Questions phase is the first alignment gate of QRASPI's greenfield (V0/V1) path. Before any
domain research, architecture, or skeleton, the agent surfaces every unknown about the new system
as a targeted question and STOPS for the human to answer. Greenfield has no codebase to constrain
the answers, so the danger is a *narrow* question set that silently commits the design to one
shape. This phase defends against that by identifying all blocking unknowns across key
greenfield concerns. Rather than a mandatory checklist, this phase focuses on what is actually
unknown or blocking to ensure a proportional start.

**Non-Negotiable Constraints:**
1. ASK, never answer -- this phase produces questions, not solutions, research, or architecture
2. Proportional Coverage -- assess all six greenfield categories (functional scope · quality
   attributes · integration · compliance · deployment · domain), but only emit questions that are
   actually unanswered or block the architecture phase
3. STOP after writing `questions.md` -- the human answers inline before Research begins
4. One project folder per project -- every QRASPI artifact co-locates there

## Workflow

```
PRE-FLIGHT
    [ ] Determine the project slug (kebab-case) and today's date
    [ ] Project folder = thoughts/shared/qraspi/YYYY-MM-DD-{slug}/   (create if absent)
    [ ] If an ANSWERED questions.md already exists here, this phase is DONE -> route to /qraspi-research

SURFACE
    Walk the six greenfield categories in order; for EACH, identify if there are unknowns
    or blocking information missing:
      functional scope · quality attributes (-ilities) · integration / external systems ·
      compliance / regulatory · deployment / runtime target · data & domain model
      · SECURITY & TRUST BOUNDARIES (Identity, auth, PII/CUI, threat surface)
    Only write a question if the information is actually missing or blocks the architecture phase.
    Do not manufacture a question for information already supplied.
    Mark any question that BLOCKS architecture as [BLOCKING]
    Use `owasp-security-review` (per-change Secure-by-Design mode) to help identify the correct security questions to ask.

WRITE
    Create thoughts/shared/qraspi/YYYY-MM-DD-{slug}/questions.md
    Use references/questions-template.md
    Set status: awaiting-answers

STOP
    Tell the user: answer the questions inline in questions.md, then start a NEW session
    and run /qraspi-research. Do NOT proceed to Research yourself.
```

**Exit criteria:** `questions.md` written with status `awaiting-answers`; all six greenfield
categories assessed for missing/blocking information with blocking items flagged; user told to answer inline and
start a fresh Research session.

## Output Template

See `references/questions-template.md` for the full `questions.md` structure and frontmatter.
