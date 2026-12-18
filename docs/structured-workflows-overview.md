# Structured Workflows & Spec-Driven Development Overview

The following are some of the ways I'm using AI in my daily software development workflow. The
structured-workflow story has three generations: **RPI** (the original, now removed), **QRSPI**
(its instruction-budget-disciplined replacement for *existing* codebases), and **QRASPI** (the
greenfield counterpart for *new* systems). On 2026-12-16 QRASPI was merged into QRSPI as its
**greenfield mode**: one workflow, one artifact folder per feature, `mode: brownfield | greenfield`.

## RPI (Research-Plan-Implement) — _removed_

> **Deprecated 2026-06-02; removed 2026-06-19.** The four `rpi-*` skills and the
> `rpi-planner`/`rpi-implement` agents were deleted once QRSPI/QRASPI fully replaced them; the early
> sunset pulled the original ~2026-09-01 date forward. The three read-only subagents were renamed
> `research-*` (workflow-neutral) and kept. This section is retained to document the lineage.

A structured workflow that separates complex AI-assisted work into three clean phases — Research,
Plan, Implement — each in its own session with a compact handoff artifact. It worked, but in practice
it leaned on three fragile mechanisms: instruction-budget overflow (frontier models lose consistency
past ~150–200 instructions), magic-word dependencies (the workflow only behaved if you phrased the
request just so), and the plan-reading illusion (a plan that reads well but isn't mechanically
executable). QRSPI exists to fix all three.

---

## QRSPI (Questions-Research-Spec-Plan-Implement)

Correct behavior is the default through **artifact gates** (no magic words): each phase refuses to
run until the prior phase's artifact exists on disk. Artifacts co-locate in
`thoughts/shared/qrspi/YYYY-MM-DD-{slug}/`. The Questions phase sets the **mode** in
`questions.md`, and every later phase reads it:

| Phase | Brownfield (existing codebase) | Greenfield (new system, V0/V1) |
|---|---|---|
| 1. Questions | Size the work (direct / light / full); surface unknowns; stop for answers | Surface unknowns across scope, quality attributes, integration, compliance, deployment, domain, security |
| 2. Research | Ticket-hidden parallel codebase research via the `research-*` subagents | Map the solution landscape from the web (or an inherited repo via the subagents); no recommendation |
| 3. Spec | Design Brain-Dump → human "brain-surgery" loop → vertical-slice Structure Outline (`spec.md`) | **MADR ADRs with ≥ 2 alternatives** (align-before-lock), **C4 Context + Container in Mermaid**, fitness-function spec (`architecture.md`; ADRs in the repo's `docs/adr/`) |
| 4. Skeleton | — | A **runnable walking skeleton** (one slice through every layer), fitness functions as merge-blocking CI gates; exit gate is **CI green** |
| 5. Plan | `plan.md`: vertical slices from the spec, exact paths, test-first; refuse horizontal layers | Same `plan.md`, slices taken from the skeleton backlog; verification keeps the fitness gates green |
| 6. Implement | Slice by slice with strict Red-Green-Refactor, a proof log per slice | Same, with the fitness gates part of GREEN; ends with graduation |

Driven by two agents split by **edit access**: `qrspi-orchestrator` (no edit:
Questions/Research/Spec/Plan) and `qrspi-builder` (edit: Skeleton/Implement/Graduate).
`fitness-functions` stays a separate skill: the Skeleton phase uses it, and a brownfield feature can
add a CI gate with it too.

### Graduation: greenfield → brownfield

Greenfield mode is V0/V1 only. Once the walking skeleton is green and the backlog slices are built,
new features are additions to an existing codebase. Implement's CLOSEOUT makes the seam explicit: it
writes a `graduation.md` that captures the repo, the accepted ADRs, the skeleton state, the live
fitness gates, and the stack, then hands off with the instruction to run `/qrspi-questions` (now in
brownfield mode) in the same repo.

---

## Spec-Driven Development

A discipline of writing explicit behavioral specifications for AI agents and skills *before* building
them — defining vision, boundaries, success criteria, and failure modes upfront. This prevents "it
kind of works" from being mistaken for "it's done." The QRSPI Spec phase, in either mode, is this
discipline applied inside the structured workflow.

---

## Skills

| Skill | Summary |
|---|---|
| `qrspi-questions` … `qrspi-implement` | Six phase skills: Questions, Research, Spec, Skeleton (greenfield only), Plan, Implement. Artifact-gated, ticket-hidden research, vertical-slice plans, per-slice Red-Green-Refactor; greenfield adds MADR ADRs, Mermaid C4, a CI-green walking skeleton and graduation. |
| `fitness-functions` | Authors architectural fitness functions and wires them into CI as merge-blocking gates (NetArchTest, import-linter, Conftest). |

## Agents

| Agent | Summary |
|---|---|
| `qrspi-orchestrator` | No-edit orchestrator for Questions/Research/Spec/Plan in both modes. |
| `qrspi-builder` | Edit-access builder for Skeleton (scaffold + CI green), Implement (per-slice RGR) and Graduate. |
| `research-file-locator` / `research-code-analyzer` / `research-pattern-finder` | Read-only subagents spawned in parallel for codebase research. |
