---
description: "Start the QRSPI Plan phase: turn the approved design (spec.md, a light-route compact design, or the skeleton backlog in greenfield) into a mechanically executable, vertically sliced plan.md. Usage: /qrspi-plan <feature>"
allowed-tools: Bash(ls:*), Bash(date:*), Read
---

<live_state>
Today: !`date +%Y-%m-%d`
QRSPI feature folders and their artifacts:
!`ls -1 thoughts/shared/qrspi/*/ 2>/dev/null || echo "(none yet)"`
</live_state>

Run the QRSPI **Plan** phase for: $ARGUMENTS

Use the `qrspi-orchestrator` agent with the `qrspi-plan` skill. Read `mode` and `route` from the feature folder's `questions.md`.
Full route: `spec.md` must be `approved` with `design_approved: true` (if it is only
`ready-for-review`, ask me to approve it). Light route: plan from `research.md` with a compact design
section. Greenfield: `skeleton.md` must be `complete` with `ci_green: true`; plan the next backlog
slices. If the input is missing, STOP and route me to the prior phase.

Refuse horizontal-layer phases. Each phase gets exact file paths, a failing-test step before the
code step, a verification command (plus the fitness gates in greenfield) and a rollback. Write
`plan.md` (status `ready-for-review`) and tell me to review and approve it before `/qrspi-implement`.
