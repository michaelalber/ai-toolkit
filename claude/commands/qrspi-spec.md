---
description: "Start the QRSPI Spec phase: turn research.md into a design I approve first -- spec.md with a Design Brain-Dump and vertical Structure Outline (brownfield), or MADR ADRs, C4 and fitness functions in architecture.md (greenfield). Usage: /qrspi-spec <feature>"
allowed-tools: Bash(ls:*), Bash(date:*), Read
---

<live_state>
Today: !`date +%Y-%m-%d`
QRSPI feature folders and their artifacts:
!`ls -1 thoughts/shared/qrspi/*/ 2>/dev/null || echo "(none yet)"`
</live_state>

Run the QRSPI **Spec** phase for: $ARGUMENTS

Use the `qrspi-orchestrator` agent with the `qrspi-spec` skill. Read the feature folder's `research.md` (status `complete`) and
`questions.md`; if research is missing, STOP and route me to `/qrspi-research`.

Brownfield: write the Design Brain-Dump, present it and WAIT for my explicit approval before the
Structure Outline. Greenfield: follow `references/greenfield-architecture.md` -- domain language,
proposed ADRs with at least two options each, and the C4; present them and WAIT for my approval
before accepting the ADRs and specifying the fitness functions. Then tell me to review and start a
new session for `/qrspi-plan` (brownfield) or `/qrspi-skeleton` (greenfield).
