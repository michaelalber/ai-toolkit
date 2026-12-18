---
description: "Start the QRSPI Skeleton phase (greenfield only): stand up a runnable walking skeleton from the accepted ADRs, one vertical slice end to end, fitness functions wired as CI gates, proven by a real CI run that exits 0. Usage: /qrspi-skeleton <feature>"
allowed-tools: Bash(ls:*), Bash(date:*), Read
---

<live_state>
Today: !`date +%Y-%m-%d`
QRSPI feature folders and their artifacts:
!`ls -1 thoughts/shared/qrspi/*/ 2>/dev/null || echo "(none yet)"`
</live_state>

Run the QRSPI **Skeleton** phase for the new system: $ARGUMENTS

Use the `qrspi-builder` agent with the `qrspi-skeleton` skill (and `fitness-functions` at its GATE step). Read the feature
folder's `architecture.md` (status `complete`) and the accepted `docs/adr/NNNN-*.md`; if they are
missing, STOP and route me to `/qrspi-spec`. If `questions.md` says `mode: brownfield`, STOP: the
codebase exists, so go to `/qrspi-plan`. The stack comes from the ADRs; never invent it.

Scaffold one vertical slice through every layer, wire each specified fitness function into CI as a
merge-blocking gate, and run the CI/test suite: it must exit 0 (`ci_green` is the captured result,
never a claim). Write `skeleton.md` with the slice backlog, suggest a commit, and tell me to review
before `/qrspi-plan`.
