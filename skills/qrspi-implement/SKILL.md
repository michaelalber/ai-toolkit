---
name: qrspi-implement
audience: team
description: >
  QRSPI Implement phase: executes an approved plan.md one vertical slice at a time with
  Red-Green-Refactor, records RED and GREEN proof in a per-slice log, and hands off to a fresh
  session after each slice. In greenfield it also keeps the skeleton's fitness gates green and,
  once every backlog slice is built, graduates the system to brownfield (graduation.md). Use for
  "/qrspi-implement <feature>", "execute the qrspi plan" or "V1 is done, hand off".
---

# QRSPI Implement

## Core Philosophy

The Implement phase executes an already-approved plan mechanically -- every design decision was
settled by Spec and Plan. Each plan phase is one **vertical slice**, and each slice runs the full
**Red-Green-Refactor** loop end-to-end before the next begins; the inner loop is `tdd-loop`. A
slice is not done until its RED proof and GREEN proof are recorded on disk. One slice is ideally
one fresh session -- the per-slice log is the resumption point. In **greenfield** mode the
skeleton's fitness gates are live: GREEN means tests pass *and* gates stay green.

**Non-Negotiable Constraints:**
1. APPROVED-GATED, BASELINE GREEN FIRST -- never start without `plan.md` status: approved; never
   implement from memory. Run the test suite (+ fitness gates in greenfield) before any change; a
   red baseline is a STOP, not yours to fix
2. ONE SLICE, ONE SESSION -- execute plan phases in order; never reorder, parallelize, or skip. At
   the end of each slice, checkpoint to the slice log and tell the user to start a fresh session
3. TEST FIRST OR STOP, RGR-SECURE LOOP -- production code written before a failing test is a STOP
   condition. RED -> GREEN (minimal code; build + tests + gates pass) -> SECURE-BY-DESIGN GATE ->
   REFACTOR (stays green). A tripped fitness gate is fixed, never disabled
4. RECORD THE PROOF -- write RED and GREEN command output to `implementation/slice-NN-{name}.md`
5. NO UNAPPROVED CHANGES -- design changes need an explicit amendment (step 6). Recurring
   lint/test/CI/gate failures: propose harness or project-instruction changes to the human; never
   modify global config yourself
6. TEST INTEGRITY -- never delete, skip, xfail, or weaken a failing test to reach GREEN. A changed
   requirement needs an approved amendment and replacement behavioral coverage

## Workflow

```
PRE-FLIGHT
    [ ] Locate the feature folder thoughts/shared/qrspi/YYYY-MM-DD-{slug}/; read mode from questions.md
    [ ] Read plan.md. If absent -> STOP; route the user to /qrspi-plan
    [ ] Confirm plan.md status: approved. If ready-for-review -> ask the human; on an explicit yes set approved, else STOP
    [ ] GREENFIELD: skeleton.md status: complete AND ci_green: true, else STOP; route to /qrspi-skeleton
    [ ] Run the baseline suite (+ fitness gates). If red -> STOP; report; do not fix the baseline
    [ ] Read the ENTIRE plan; identify the next unfinished slice from implementation/

SLICE LOOP  (one slice = one plan phase, ideally one fresh session; inner loop: tdd-loop)
    1. RED   — write the failing test from the phase; RUN it; it MUST FAIL.
               If it passes, the test is wrong -> fix the test, not the code.
    2. GREEN — write the minimal production code; RUN build + tests (+ fitness gates); ALL MUST PASS.
    3. SECURE — SECURE-BY-DESIGN GATE: verify the implementation against the mitigations in
                spec.md (brownfield) or the ADRs (greenfield). A new trust boundary -> STOP;
                route to /qrspi-spec.
    4. REFACTOR — clean up; RUN again; it MUST stay GREEN.
    5. RECORD — write implementation/slice-NN-{name}.md: RED output, GREEN output, gate result,
                security verification, files changed.
    6. REVIEW & LEARN — Record any discoveries.
                - No discovery -> next approved slice.
                - Detail discovery -> amend plan steps -> resume.
                - Design discovery -> amend spec (brownfield) or propose a superseding ADR
                  (greenfield) -> human approval -> regenerate slices -> resume.
    7. CHECKPOINT — suggest one commit for the slice; tell the user to start a fresh session.

CLOSEOUT  (once all slices complete)
    Record accepted outcomes and residual risks; promote durable decisions to ADRs;
    mark workflow artifacts as historical; write a compact durable summary.
    GREENFIELD, every backlog slice built: GRADUATE -- write graduation.md and hand the system to
    brownfield mode (references/graduation.md, references/graduation-template.md). Never mid-workflow.

REPORT
    Slices complete / total · last verification result · next slice (/qrspi-plan for the next
    backlog items in greenfield), "feature complete", or graduation.md written -> new features
    start with /qrspi-questions in brownfield mode.
```

**Exit criteria:** each executed slice has a `slice-NN-{name}.md` log holding its RED proof and GREEN
proof; build/tests (and fitness gates) are GREEN; a per-slice commit was suggested; the user knows
the next slice, that the feature is complete, or that the system graduated.

## Output Template

See `references/slice-log-template.md` for the per-slice `implementation/slice-NN-{name}.md`
structure (RED proof, GREEN proof, gate result, files changed, resume note) plus AI discipline and
error recovery; `references/graduation.md` and `references/graduation-template.md` for graduation.
