---
description: "Start the QRSPI Research phase: map facts, never recommendations, into research.md -- the existing codebase ticket-hidden (brownfield) or the solution landscape (greenfield). Needs an answered questions.md. Usage: /qrspi-research <feature>"
allowed-tools: Bash(ls:*), Bash(date:*), Read
---

<live_state>
Today: !`date +%Y-%m-%d`
QRSPI feature folders and their artifacts:
!`ls -1 thoughts/shared/qrspi/*/ 2>/dev/null || echo "(none yet)"`
</live_state>

Run the QRSPI **Research** phase for: $ARGUMENTS

Use the `qrspi-orchestrator` agent with the `qrspi-research` skill. Read the feature folder's `questions.md`; if it is missing, not
answered, or has an unanswered `[BLOCKING]` item, STOP and route me back to `/qrspi-questions`.

Brownfield (or a greenfield component inside an existing repo): derive a NEUTRAL topic string,
never the ticket, and pass only that string to `research-file-locator`, `research-code-analyzer`
and `research-pattern-finder` in parallel. Greenfield: survey the solution landscape with cited
sources and make no recommendation. Write `research.md` (status `complete`), then tell me to review
it and start a new session for `/qrspi-spec` (full route or greenfield) or `/qrspi-plan` (light).
