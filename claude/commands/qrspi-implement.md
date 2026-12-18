---
description: "Start the QRSPI Implement phase: execute an approved plan.md slice by slice with strict Red-Green-Refactor and a per-slice proof log; in greenfield keep the fitness gates green and graduate once every backlog slice is built. Usage: /qrspi-implement <feature>"
allowed-tools: Bash(ls:*), Bash(date:*), Read
---

<live_state>
Today: !`date +%Y-%m-%d`
QRSPI feature folders and their artifacts:
!`ls -1 thoughts/shared/qrspi/*/ 2>/dev/null || echo "(none yet)"`
</live_state>

Run the QRSPI **Implement** phase for: $ARGUMENTS

Use the `qrspi-builder` agent with the `qrspi-implement` and `tdd-loop` skills. Read the feature folder's `plan.md`; if it is
missing, STOP and route me to `/qrspi-plan`; if it is only `ready-for-review`, ask me to approve it.
In greenfield, `skeleton.md` must have `ci_green: true`.

Run the baseline suite first (plus fitness gates in greenfield); if it is red, STOP and report.
Then run the next slice: RED (the test must fail), GREEN (build and tests pass), the
secure-by-design check, REFACTOR (still green). Record the real RED and GREEN output in
`implementation/slice-NN-{name}.md`, suggest one commit, and tell me to start a fresh session for
the next slice. Anything the plan does not cover is a STOP, not an improvisation. In greenfield,
once every backlog slice is built, write `graduation.md` and hand the system to brownfield mode.
