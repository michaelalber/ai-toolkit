---
name: qrspi-implement
audience: team
description: >
  QRSPI Implement phase: executes an approved plan.md one vertical slice at a time with
  Red-Green-Refactor, records RED and GREEN proof in a per-slice log, and hands off to a fresh
  session after each slice. Use for "/qrspi-implement <feature>", "execute the qrspi plan" or
  "build the approved plan slice by slice".
---

# QRSPI Implement

## Core Philosophy

The Implement phase executes an already-approved plan mechanically -- every design decision was
settled by Spec and Plan. Each plan phase is one **vertical slice**, and each slice runs the full
**Red-Green-Refactor** loop end-to-end before the next begins. The discipline is test-first and
per-slice: a slice is not done until its RED proof and GREEN proof are recorded on disk. One slice is
ideally one fresh session -- the per-slice log is the resumption point, so context never has to span
the whole feature.

**Non-Negotiable Constraints:**
1. APPROVED-GATED, BASELINE GREEN FIRST -- never start without `plan.md` status: approved; never implement from memory. Run the test suite before any change; a red baseline is a STOP, not yours to fix
2. ONE SLICE, ONE SESSION -- execute plan phases in order; never reorder, parallelize, or skip. At the end of each slice, checkpoint to the slice log and tell the user to start a fresh session for the next slice
3. TEST FIRST OR STOP, RGR-SECURE LOOP -- production code written before a failing test is a STOP condition. RED (test fails) -> GREEN (minimal code, build+test pass) -> SECURE-BY-DESIGN GATE (verify mitigations) -> REFACTOR (stays green)
4. RECORD THE PROOF -- write RED and GREEN command output to `implementation/slice-NN-{name}.md`
5. NO UNAPPROVED CHANGES -- discoveries are expected; design changes require an explicit amendment (see Workflow step 6, REVIEW & LEARN). HARNESS FEEDBACK: recurring failures (lint/test/CI) are triaged; propose harness or project-instruction changes to the human; do not autonomously modify global config
6. TEST INTEGRITY -- Never delete, skip, xfail, or weaken a failing test to reach GREEN. A legitimately changed requirement needs an approved amendment and replacement behavioral coverage.

## Workflow

```
PRE-FLIGHT
    [ ] Locate the feature folder thoughts/shared/qrspi/YYYY-MM-DD-{slug}/
    [ ] Read plan.md. If absent -> STOP; route the user to /qrspi-plan
    [ ] Confirm plan.md status: approved. If ready-for-review -> ask the human; on an explicit yes set approved, else STOP
    [ ] Run the baseline test suite. If red -> STOP; report; do not fix the baseline
    [ ] Read the ENTIRE plan; identify the next unfinished slice from implementation/

SLICE LOOP  (one slice = one plan phase, ideally one fresh session; inner loop: tdd-loop)
    1. RED   — write the failing test from the phase; RUN it; it MUST FAIL.
               If it passes, the test is wrong -> fix the test, not the code.
    2. GREEN — write the minimal production code; RUN build + tests; they MUST PASS.
    3. SECURE — run the SECURE-BY-DESIGN GATE: verify current implementation against
                mitigations defined in spec.md (or ADRs). If a new trust boundary is
                introduced, STOP and route to /qrspi-spec.
    4. REFACTOR — clean up; RUN again; it MUST stay GREEN.
    5. RECORD — write implementation/slice-NN-{name}.md: RED output, GREEN output,
                security verification, files changed.
    6. REVIEW & LEARN — Record any discoveries.
                - No discovery -> Next approved batch.
                - Detail discovery -> Amend plan steps -> Resume.
                - Design discovery -> Amend spec -> Human Approval -> Regenerate slices -> Resume.
    7. CHECKPOINT — suggest one commit for the slice; at the end of each slice,
                    tell the user to start a fresh session for the next slice.

CLOSEOUT  (once all slices complete)
    Record accepted outcomes and residual risks; promote durable decisions to ADRs;
    mark workflow artifacts as historical; write a compact durable summary.

REPORT
    Slices complete / total · last verification result · next slice (or "feature complete").
```

**Exit criteria:** each executed slice has a `slice-NN-{name}.md` log holding its RED proof and GREEN
proof; the build/tests are GREEN; a per-slice commit was suggested; the user knows the next slice or
that the feature is complete.

## Output Template

See `references/slice-log-template.md` for the per-slice `implementation/slice-NN-{name}.md`
structure -- the RED proof, GREEN proof, files-changed list, and the resume note.
Load on demand: `references/slice-log-template.md` for AI discipline and error recovery.
