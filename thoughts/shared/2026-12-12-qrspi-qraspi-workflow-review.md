<!-- <AI-Generated START> -->
# QRSPI/QRASPI Workflow Modernization Review

**Date:** 2026-12-12  
**Status:** Analysis only — implementation has not been approved or started  
**Purpose:** Input for a fresh-session implementation-planning exercise  
**Scope:** QRSPI, QRASPI, their supporting skills, and the Claude Code/OpenCode agents and commands that enforce them

## Next-Session Brief

Read this document together with `AGENTS.md`, `intent.md`, `constraints.md`, and `evals.md`.
Inspect the current skills, references, agents, and commands before planning; this analysis is a
snapshot, not a substitute for the source files.

Create a phased, testable implementation plan from these recommendations. **Do not implement the
workflow changes during that planning session.** The plan should name exact file paths, artifact
schema changes, cross-platform parity work, validation commands, and behavioral eval cases.

Policy decisions the plan must resolve explicitly:

1. Whether full-mode QRSPI removes the separate human plan-approval gate, leaving the approved
   design and slice diffs as the required human reviews.
2. The exact Light-route criteria, invocation syntax, artifact metadata, and preflight behavior.
3. Whether closeout compacts an existing spec in place or leaves it intact as history and adds a
   durable summary with pointers.
4. How review batches are selected, with one slice as the default and three as the maximum.
5. How QRASPI routes disposable spikes and trivial applications without weakening its architecture
   and CI-green skeleton gates for durable new systems.

## Bottom Line

The source analysis is directionally right, but the toolkit is **not waterfall in its construction
model**: vertical slices, RED-GREEN-REFACTOR, fresh-session checkpoints, CI gates, and per-slice
implementation already exist.

The bigger problems are:

1. **Approved artifacts are treated as fixed contracts.** Implementation stops on discoveries, but
   there is no explicit learning-and-amendment protocol.
2. **QRSPI stacks several review gates.** Capping the spec will not reduce review load if humans
   must still approve the brain-dump, complete spec, and plan separately.
3. **Every invocation gets essentially the same ceremony.** The orchestrators explicitly say never
   to skip phases.
4. **Artifacts have approval statuses but no retention lifecycle.**

QRASPI is already closer to the desired model: one backlog slice at a time, aligned ADRs, executable
fitness gates, and graduation. Preserve that shape rather than redesigning either workflow around a
new framework.

## Assessment of the Seven Recommendations

| Recommendation | Current state | Recommended change |
|---|---|---|
| **1. Size before Questions** | Missing. Both orchestrators require every phase; QRASPI requires all six question categories. | Add risk-aware routing at the existing Questions entry points. Do not create separate `qrspi-lite` skills. |
| **2. Compact, reviewable design** | Partially present. QRSPI's Brain-Dump targets ~200 lines, but the Structure Outline is additional. | Make the **entire reviewed design** approximately 200 lines, including the program design. Keep mechanical execution detail outside that review budget. |
| **3. Vertical slices, reviewed in batches** | Strongly present, but some examples are really “contract → front-end → database” technology iterations. QRASPI already plans exactly one slice. | Define slices by observable outcomes, fix examples, and add an explicit code-review gate after one slice—or a human-requested batch of at most three. |
| **4. Explicit amendment loop** | The clearest gap. Current language says every design decision is settled and anything unplanned returns to Plan or Architecture. | Add a first-class discovery → amend → reapprove → replan → resume loop. |
| **5. Artifact lifecycle** | Missing. Existing `draft/approved/complete` statuses govern workflow, not whether content remains authoritative. | Default workflow artifacts to historical records. Preserve only durable decisions, constraints, and risks as living artifacts. |
| **6. Tests as acceptance criteria** | Mostly implemented: plans require RED steps; Implement requires RED/GREEN proof; `tdd-loop` owns the inner loop. | Add explicit test-integrity rules and require each slice to name its observable acceptance behavior. |
| **7. Move recurring failures into the harness** | QRASPI already does this for architecture through `fitness-functions`. QRSPI lacks a general feedback route. | Add a recurring-failure triage step covering tests, linters, CI/fitness gates, and project instructions—with human approval for harness changes. |

## Proposed QRSPI Shape

### 1. Add Routing to `qrspi-questions`

Routing should depend on **uncertainty and blast radius**, not estimated lines of code. A tiny
authentication change can still require the full workflow.

| Route | Appropriate when | Process |
|---|---|---|
| **Direct** | Known, isolated, reversible change following an existing pattern; no contract, schema, trust-boundary, or architectural decision | Use `tdd-loop`; no QRSPI artifact folder |
| **Light** | Clear medium-sized feature, normally 1–3 slices, using existing architecture and requiring only targeted code reading | Produce one combined `plan.md` containing evidence citations, compact design, acceptance tests, and execution steps |
| **Full** | Ambiguous requirements, several viable designs, cross-cutting behavior, public contracts, migrations, security/compliance impact, or substantial unknowns | Current QRSPI sequence, with the review and amendment changes below |

The human can override the recommendation.

For **Light**, `qrspi-plan` would accept the request without a standalone `spec.md`, but would still
read and cite the code. “Light” means fewer artifacts and agent phases—not planning from memory.

### 2. Make Spec the Single Full-Mode Design Gate

`skills/qrspi-spec/SKILL.md` currently has a Brain-Dump approval followed by another complete-spec
approval. Replace that with one iterative design review:

- Brain-Dump and Structure Outline are drafted as one coherent, compact `spec.md`.
- Target: **≤200 lines for the reviewed design**.
- Include:
  - new/changed types and signatures;
  - a call-stack or interaction tree;
  - a file-tree diff;
  - errors and boundaries;
  - acceptance behavior;
  - observable vertical slices.
- No function bodies or mechanical step lists.
- Human feedback revises the whole design until approved.

The 200-line limit must not become a truncation or appendix-hiding rule. If the essential design
cannot be read comfortably, narrow the scope or split the feature.

### 3. Stop Treating Full-Mode Plan as Another Design Approval

Currently:

- `qrspi-plan` writes `status: ready-for-review`;
- `qrspi-implement` refuses to run until the human sets `status: approved`.

That creates a second design-review ceremony. Instead, make Plan a **checked execution artifact**:

- It must trace back to the approved design.
- It must contain exact paths, behavioral tests, verification commands, and rollback.
- It is self-checked for completeness and consistency.
- Humans may inspect it, but no separate design approval is required.
- Any planning choice not settled by the approved spec returns to Spec rather than being silently
  approved inside Plan.

For **Light**, the combined plan remains the design artifact, so its approval is still required.

### 4. Detail Only the Next Implementation Batch

Rather than mechanically detailing every future slice up front:

- Detail the next **one slice by default**, or up to three when the human requests a batch.
- Leave later slices as short outcome statements.
- After review and discoveries, detail the next batch.

This reduces speculative planning and avoids a late discovery invalidating pages of tightly coupled
future instructions.

Examples should describe outcomes such as:

> “Submit an invitation: form → request validation → handler → persistence → observable confirmation.”

—not three slices named “mock API,” “front-end,” and “real persistence.”

## Proposed Amendment Loop

Both implementation skills should become:

```text
EXECUTE → VERIFY → REVIEW → LEARN
                         │
                         ├─ no discovery → next approved batch
                         │
                         └─ discovery → classify → amend → resume
```

Every slice log records discoveries, including “none.”

### Discovery Routing

| Discovery | Required action |
|---|---|
| Incorrect path, command, or implementation detail within the approved design | Record it and amend the affected plan steps; no design change |
| New behavior, changed contract, altered scope, or changed boundary | Add a concise spec amendment, return the spec to review, obtain human approval, and regenerate affected unstarted slices |
| QRASPI slice-level detail | Amend and reapprove `plan-{slice}.md` |
| QRASPI path-dependent architecture decision | Create a proposed superseding ADR, align with the human, update affected architecture/gates, then replan |

Important safeguards:

- The implementer must not silently amend the design to match code already written.
- Completed slice logs remain historical evidence; do not rewrite them to conceal the discovery.
- Affected unstarted plan slices become stale until regenerated.
- Requirements changes may require test changes, but never test weakening merely to obtain GREEN.

This replaces the current “everything is settled / no invention” philosophy with a better constraint:

> **No unapproved invention. Discoveries are expected; design changes require an explicit amendment.**

## QRASPI-Specific Changes

Do **not** clone QRSPI's three modes into QRASPI. QRASPI exists for a durable new V0/V1 system; a
disposable spike or trivial application can use the appropriate app scaffolder plus `tdd-loop`.

Instead:

- **`qraspi-questions`:** assess all six categories, but ask only unanswered or blocking questions.
  Do not manufacture a question for information already supplied.
- **`qraspi-architecture`:** add an amendment mode using proposed/superseding ADRs rather than
  silently editing accepted decisions.
- **`qraspi-plan`:** keep per-slice approval—the slice plan is QRASPI's design-review artifact. Cap
  its reviewed design portion and add signatures, call trees, and file-tree diffs.
- **`qraspi-implement`:** add REVIEW/LEARN after the checkpoint and the amendment routing above.
- **`qraspi-graduate`:** become the artifact-lifecycle closeout, not just a pointer collection.
- **Research and Skeleton:** largely unchanged. Research review should surface exceptions and open
  questions rather than require ceremonial reading of every fact.

## Artifact Lifecycle

Use approval status and retention lifecycle as separate concepts.

Recommended defaults:

- **Questions, research, plans, and implementation logs:** historical records.
- **Feature specs:** historical by default; living only by explicit human decision.
- **ADRs:** living until superseded.
- **Tests and fitness functions:** executable living constraints.
- **Risks requiring ongoing treatment:** moved to the project's owned risk/POA&M/documentation
  mechanism.

A living spec should require a named maintenance trigger; otherwise it will decay.

At QRSPI completion, add a short closeout that:

1. records accepted outcomes and residual risks;
2. promotes durable decisions to ADRs when warranted;
3. marks workflow artifacts historical;
4. leaves a compact durable summary rather than implying the entire implementation spec remains
   current.

QRASPI Graduation should perform the equivalent disposition for its artifact set. No physical
deletion should occur without separate approval.

## Test and Harness Additions

Add to `tdd-loop` and both Implement skills:

- Never delete, skip, xfail, or weaken a failing test to reach GREEN.
- A legitimately changed requirement needs an approved amendment and replacement behavioral
  coverage.
- Every slice names its observable acceptance behavior and the test that proves it.
- Report the exact RED and GREEN commands and results.
- A green suite proves technical behavior, not user value; final outcome acceptance remains
  human/UAT evidence.

For recurring failures, route to the smallest effective correction:

1. behavioral regression → test;
2. mechanically detectable convention violation → lint/static analysis;
3. architectural violation → `fitness-functions`;
4. repeated misunderstanding without a mechanical check → project instructions or skill
   clarification.

The agent should **propose** harness or instruction changes, not autonomously modify global
configuration or add CI dependencies.

## Repository Change Footprint When Approved

This cannot be implemented correctly by editing only the twelve SKILL.md files. The agents and
commands duplicate many of the same gates and would otherwise override the new behavior.

The coordinated change would include:

- QRSPI Questions/Spec/Plan/Implement skills and templates;
- QRASPI Questions/Architecture/Plan/Implement/Graduate skills and templates;
- `tdd-loop` and the `fitness-functions` integration links;
- matching Claude Code and OpenCode agents and commands;
- `evals.md` plus routing/quality scenarios;
- the project Persistent Decisions entry and relevant Pi triage rationales.

No new skills, renamed state tags, primitive-count changes, or global-file edits are recommended.

Validation should include `skill-evals lint` plus behavioral cases proving:

- small tasks do not receive the full ceremony;
- risky small tasks cannot take the Direct route;
- Light uses one combined design/plan artifact;
- discoveries amend the proper artifact and block unapproved resumption;
- failing tests are not weakened;
- recurring failures produce harness recommendations;
- closeout preserves durable decisions while retiring historical artifacts.

## Recommended Implementation Sequence

Land the work in two coherent increments:

1. **Learning-loop foundation:** amendment/review/test-integrity/lifecycle corrections in both
   workflows, including their agents, commands, templates, and behavioral evals.
2. **Proportional entry:** QRSPI sizing and Light mode, plus QRASPI proportionality, after routing
   evals exist to prevent both excessive ceremony and unsafe bypassing.

Do not combine these into an unreviewable rewrite. Preserve existing skill and agent state XML tags,
keep both runtime pairs synchronized, and do not edit global configuration as part of this work.

## Source Locations Reviewed

The analysis was based on the current repository contents, especially:

- `skills/qrspi-{questions,research,spec,plan,implement}/`
- `skills/qraspi-{questions,research,architecture,skeleton,plan,implement,graduate}/`
- `skills/tdd-loop/` and `skills/fitness-functions/`
- `claude/agents/{qrspi-orchestrator,qrspi-implement,qraspi-orchestrator,qraspi-builder}.md`
- matching files under `opencode/agents/`
- QRSPI/QRASPI commands under both `claude/commands/` and `opencode/commands/`
- `intent.md`, `constraints.md`, `evals.md`, and `tools/skill-evals/datasets/routing.jsonl`

The external historical narrative supplied with the original analysis was treated as input, not
independently fact-checked. At the time of the review, no workflow files were changed and no evals
were run.
<!-- <AI-Generated END> -->
