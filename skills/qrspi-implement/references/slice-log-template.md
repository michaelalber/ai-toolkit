# `slice-NN-{name}.md` Template

The Implement phase writes one of these per executed slice to the feature folder's implementation
subdirectory: `thoughts/shared/qrspi/YYYY-MM-DD-{feature-slug}/implementation/slice-NN-{name}.md`.
It is the **resumption point** for the next fresh session -- a later session reads the latest slice
log, not the transcript. Its job is to PROVE the slice ran Red-Green-Refactor, by capturing the
actual command output at the RED and GREEN gates.

```markdown
---
date: YYYY-MM-DDTHH:MM:SS
repository: [repo name]
topic: "[feature, one line]"
tags: [qrspi, implement, slice-NN]
git_commit: [short hash at slice start]
phase: Implement (I)
qrspi_feature: [feature-slug]
plan_artifact: thoughts/shared/qrspi/YYYY-MM-DD-{slug}/plan.md
slice: NN
slice_name: [vertical-slice-name from plan Phase NN]
status: complete        # in-progress while running; complete when GREEN + recorded
---

# Slice NN — [vertical slice name]

Implements **Phase NN** of `plan.md`. [One sentence: the end-to-end increment this slice delivers.]

## RED — failing test first
**Test added:** `path/to/test_file.ext` :: `[test name]`
**Command:** `[test command]`
**Result:** FAIL (expected) — paste the failing assertion / error:
```
[actual RED command output — the proof the test fails before the code exists]
```

## GREEN — minimal code to pass
**Production changes:**
- `path/to/file.ext` — [what changed, briefly]
**Command:** `[build + test command]`
**Result:** PASS (required) — paste the passing summary:
```
[actual GREEN command output — the proof build + tests pass]
```
**Fitness gates (greenfield):** `[fitness gate command]`  →  GREEN (the skeleton's gates still pass)

## REFACTOR — cleanup, stays green
- [What was tidied, or "none — code already clean."]
**Command:** `[test command]` **Result:** still GREEN.

## Files changed
- `path/to/file.ext` (production)
- `path/to/test_file.ext` (test)

## Checkpoint / resume note
- Suggested commit: `git add [files] && git commit -m 'feat: [slice NN description]'`
- Next slice: **Phase NN+1 — [name]**, the next backlog slices via `/qrspi-plan` (greenfield), "feature complete", or "all backlog slices built → graduate".
- Start a fresh session for the next slice.
```

## Authoring rules
- **Proof, not prose:** paste the real RED and GREEN command output. A slice with no captured RED
  output did not prove test-first and is not done.
- **RED must actually be red:** if the first run of the new test passes, the test is wrong — fix the
  test and re-run before writing any production code.
- **One slice per file:** never combine two plan phases into one log; the per-slice file is what
  makes a fresh session cheap.
- **`status: complete` only after GREEN:** while a slice is mid-flight, leave `status: in-progress`
  so a resuming session knows where it stopped.
- **No invention:** if the slice needs something the plan does not describe, STOP and re-run
  `/qrspi-plan`; do not record an improvised change as if it were planned.
- **Gates are part of GREEN (greenfield):** a slice whose code passes the tests but trips a
  skeleton fitness gate is RED, not done — fix it, never disable the gate.


---

## QRSPI Implement Operating Guide

### AI Discipline (WRONG/RIGHT)
- **WRONG:** Fixing the baseline before starting $\rightarrow$ **RIGHT:** Reporting the baseline failure and stopping.
- **WRONG:** Writing code then adding a test $\rightarrow$ **RIGHT:** Writing a failing test, recording the failure, then writing the minimal code to pass.
- **WRONG:** Silently changing the design during implementation $\rightarrow$ **RIGHT:** Recording the discovery, amending the spec, and obtaining human approval.
- **WRONG:** Combining multiple slices into one session $\rightarrow$ **RIGHT:** Checkpointing after every slice to prevent context bloat and preserve the resumption point.

### Error Recovery
- **Test passes on RED step:** The test is either too weak or the behavior already exists. Fix the test or update the plan.
- **Build fails on GREEN step:** The implementation is incomplete or broken. Refactor or fix the code until the build is green.
- **Discovery of a new trust boundary:** STOP immediately. Route to `/qrspi-spec` to evaluate security mitigations before proceeding.
- **Context limit reached:** Checkpoint to the current slice log and tell the user to start a fresh session.
