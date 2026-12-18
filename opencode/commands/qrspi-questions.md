---
description: "Start the QRSPI Questions phase for a feature in an existing codebase (brownfield) or a new system (greenfield): set the mode, size the work, and write questions.md, then STOP for human answers. Usage: /qrspi-questions <feature>"
agent: qrspi-orchestrator
subtask: true
---

Run the QRSPI **Questions** phase for: $ARGUMENTS

Load the `qrspi-questions` skill. Decide the mode (`brownfield` if the feature extends an existing
codebase, `greenfield` for a new system; ask me if unclear) and, in brownfield, the route (direct,
light or full). Write `thoughts/shared/qrspi/<today>-<feature-slug>/questions.md` with `mode`,
`route` and status `awaiting-answers`; then STOP and tell me to answer the questions inline before
running `/qrspi-research`.

Do not research and do not design anything in this phase -- only ask.
