<!-- <AI-Generated START> -->
# Implementation Plan — QRSPI/QRASPI Workflow Modernization

**Date:** 2026-12-12
**Status:** Plan only — no implementation approved or started
**Input:** `thoughts/shared/2026-12-12-qrspi-qraspi-workflow-review.md`
**Scope guard:** no new skills, no renamed state tags, no primitive-count changes, no global-file edits
(`claude/global/`, `opencode/global/`, `pi/global/`). Keep both runtime pairs synchronized on every
file touched. Preserve existing state XML tags.

## Policy Decisions (proposed resolutions — human ratifies before Increment 1 starts)

| # | Decision | Proposed resolution |
|---|----------|---------------------|
| 1 | Full-mode QRSPI plan-approval gate | **Remove** the separate human approval of `plan.md`. Plan becomes a self-checked execution artifact that must trace to the approved `spec.md`; `qrspi-implement` gates on `spec.md status: approved` + plan self-check, not on a second human gate. Light-mode keeps approval because its combined `plan.md` IS the design artifact. |
| 2 | Light-route criteria / syntax / metadata | Route chosen at `/qrspi-questions` from uncertainty + blast radius (never LOC): **Direct** (known, isolated, reversible, existing pattern, no contract/schema/trust-boundary/architectural decision → `tdd-loop`, no artifact folder), **Light** (clear feature, 1–3 slices, existing architecture, targeted reading only → combined `plan.md`), **Full** (default; ambiguous, cross-cutting, public contract, migration, security, unknowns). Syntax: routing recorded in `questions.md` frontmatter `route: direct|light|full` + `route_rationale:`; human may override. Preflight of later phases refuses to continue on a route mismatch. |
| 3 | Closeout: compact in place vs. historical + summary | **Historical + durable summary.** No artifact is edited in place at closeout. `closeout.md` (new, in the feature folder) records accepted outcomes, residual risks, promotes durable decisions to ADRs, marks `questions/research/spec/plan/implementation/*` `retention: historical`, and leaves a ≤40-line summary with pointers. A spec becomes living only by explicit human decision with a named maintenance trigger. No physical deletion without separate approval. |
| 4 | Review batch sizing | `qrspi-plan` details the **next 1 slice fully** (exact paths, RED step, verification, rollback); later slices are one-line outcome statements. Human may request a batch of **up to 3**. After each batch's review/discoveries, the next batch is detailed. Same rule for `qraspi-plan` (`plan-{slice}.md` already does one slice — keep, cap reviewed design portion). |
| 5 | QRASPI disposable spikes / trivial apps | **Route out, don't weaken gates.** `qraspi-questions` preflight explicitly sends disposable spikes and trivial applications to the matching app scaffolder + `tdd-loop` (no QRASPI artifact folder). QRASPI's architecture/Ci-green gates stay mandatory for anything entering the workflow. Additionally `qraspi-questions` asks only unanswered/blocking questions across the six categories — never manufactures a question. |

## Increment 1 — Learning-Loop Foundation (amendment, test integrity, lifecycle, batching)

### 1a. Amendment loop (both workflows)
Replace "INVENTION = STOP / everything settled" with: **"No unapproved invention. Discoveries are expected; design changes require an explicit amendment."**

Files:
- `skills/qrspi-implement/SKILL.md` — replace constraint 7 + SLICE LOOP with `EXECUTE → VERIFY → REVIEW → LEARN`; add discovery-routing table (plan-detail error → amend plan steps, no design change; new behavior/contract/scope/boundary → spec amendment → human re-approval → regenerate affected unstarted slices). Slice log records discoveries incl. "none"; completed logs never rewritten; unstarted slices marked stale until regenerated.
- `skills/qrspi-implement/references/slice-log-template.md` — add `discoveries:`, `amendment_ref:` fields.
- `skills/qraspi-implement/SKILL.md` + `references/implementation-log-template.md` — same loop; QRASPI variants: slice-level → amend/reapprove `plan-{slice}.md`; path-dependent architecture → proposed superseding ADR → human align → update gates → replan.
- `skills/qraspi-architecture/SKILL.md` — add amendment mode: proposed/superseding ADRs, never silent edits of accepted ADRs. `references/adr-template.md` gains `supersedes:` field.
- `skills/qrspi-spec/SKILL.md` — add amendment intake: `spec.md` revisions via `amendments:` log with re-approval; `status` returns to `ready-for-review` on amendment.
- Matching agents: `claude/agents/qrspi-implement.md`, `opencode/agents/qrspi-implement.md`, `claude/agents/qraspi-builder.md`, `opencode/agents/qraspi-builder.md`, `claude/agents/qrspi-orchestrator.md`, `opencode/agents/qrspi-orchestrator.md`, `claude/agents/qraspi-orchestrator.md`, `opencode/agents/qraspi-orchestrator.md` — mirror the routing table and "propose, never autonomously modify harness config" rule.
- Matching commands: `claude/commands/qrspi-{implement,spec}.md`, `qraspi-{implement,architecture}.md` + `opencode/commands/` counterparts.

### 1b. Test-integrity rules (shared text, added verbatim to all three)
Add to `skills/tdd-loop/SKILL.md`, `skills/qrspi-implement/SKILL.md`, `skills/qraspi-implement/SKILL.md`:
- Never delete/skip/xfail/weaken a failing test to reach GREEN. A legitimately changed requirement needs an approved amendment + replacement behavioral coverage.
- Every slice names its observable acceptance behavior and the test that proves it.
- Slice log records exact RED and GREEN commands + results.
- A green suite proves technical behavior, not user value; final outcome acceptance is human/UAT evidence.

### 1c. Artifact lifecycle + closeout
- New shared lifecycle vocabulary (put in `skills/qrspi-questions/references/questions-template.md` and referenced from both workflows): `retention: living|historical` distinct from `status: draft|ready-for-review|approved|complete`. Defaults: questions/research/plan/implementation logs = historical; spec = historical unless human promotes with a named maintenance trigger; ADRs = living until superseded; tests/fitness functions = executable living constraints.
- `skills/qrspi-implement/SKILL.md` — feature-complete path writes `closeout.md` (template added to `references/slice-log-template.md` or new `references/closeout-template.md`).
- `skills/qraspi-graduate/SKILL.md` + `references/graduation-template.md` — graduation performs the same disposition for the QRASPI artifact set.
- `skills/qraspi-questions/SKILL.md` — ask only unanswered/blocking of the six categories; spike/trivial routing per policy 5.

### 1d. Batch sizing (policy 4)
- `skills/qrspi-plan/SKILL.md` + `references/plan-template.md` — detail next slice (or human-requested batch ≤3) fully; later slices = outcome one-liners ("Submit an invitation: form → validation → handler → persistence → confirmation"); fix the mock-API → front-end → database example in `spec`/`plan` references to outcome-based slices. `qrspi-spec/references/stage-mapping.md` and `spec-template.md` updated to match; `skills/qrspi-spec/SKILL.md` constraint 3 reworded from technology-iteration slices to outcome slices.
- `qrspi-implement` state block gains `batch_size: 1|3`.

### 1e. Evals
- `evals.md` — new TC11 (behavioral, workflow): the seven review validation cases (below) as a recorded checklist; note the local gate commands.
- `tools/skill-evals/datasets/routing.jsonl` — add cases: small isolated change must route Direct (`tdd-loop`, not `qrspi-questions`); small-but-risky change (auth/schema/trust boundary) must NOT route Direct; Light feature → single combined `plan.md`, no `spec.md`; discovery mid-slice → amendment artifact + block on unapproved resume.
- `tools/skill-evals/datasets/quality.jsonl` — add cases: slice log must contain discoveries field; closeout marks artifacts historical; plan details ≤3 slices with exact paths only for the batch.

### 1f. Validation for Increment 1
```bash
cd tools/skill-evals && uv run skill-evals lint --baseline baselines/known-defects.yaml
cd tools/skill-evals && uv run skill-evals route --floor 0.85
find skills -name SKILL.md | wc -l                       # must stay 78
ls claude/agents/*.md | wc -l; ls opencode/agents/*.md | wc -l   # parity unchanged
ls claude/commands/*.md | wc -l; ls opencode/commands/*.md | wc -l
# state-tag uniqueness unchanged (no renames)
cd .. && diff CLAUDE.md AGENTS.md                          # untouched, prints nothing
```
Behavioral walkthrough: run one scripted QRSPI feature end-to-end against a scratch repo proving amendment + closeout behavior.

## Increment 2 — Proportional Entry (QRSPI Direct/Light/Full; spec single-gate; QRASPI proportionality)

Land **only after** Increment 1's routing evals exist (guard against both excessive ceremony and unsafe bypassing).

### 2a. Routing at `qrspi-questions` (policy 2)
- `skills/qrspi-questions/SKILL.md` + `references/questions-template.md` — preflight computes route from uncertainty/blast-radius checklist; writes `route:` + `route_rationale:` into `questions.md` frontmatter; Direct → tells user to use `tdd-loop`, writes no artifact folder (or a minimal one-line marker); Light → routes user to `/qrspi-plan` directly after answers (skips research/spec as separate phases but plan must still cite code evidence); Full → current sequence. Human override recorded.
- `skills/qrspi-plan/SKILL.md` — Light mode: consumes answered `questions.md` (not `spec.md`), writes combined `plan.md` (evidence citations + compact design ≤200 lines incl. signatures/call tree/file-tree diff + acceptance tests + execution steps, no bodies); requires human approval since it is the design artifact. Full mode: consumes approved `spec.md`, no separate plan approval (policy 1), details batch per policy 4.
- `skills/qrspi-spec/SKILL.md` — merge Brain-Dump + Structure Outline into one iterative ≤200-line `spec.md` review (policy: single design gate); remove `design_approved` intermediate gate; non-truncation rule (narrow scope if it can't be read comfortably). Update `references/spec-template.md`, `references/stage-mapping.md`; reconcile with `secure-by-design` security-constraints table (kept, inside the 200 lines).
- Agents/commands parity: `claude|opencode/agents/qrspi-{orchestrator,implement}.md`, `claude|opencode/commands/qrspi-{questions,spec,plan,implement}.md` — orchestrator must not say "never skip phases"; it routes.

### 2b. QRASPI proportionality (policy 5)
- `skills/qraspi-questions/SKILL.md` — spike/trivial exit + blocking-only questions (from 1c).
- `skills/qraspi-plan/SKILL.md` + `references/plan-slice-template.md` — cap reviewed design portion; add signatures, call tree, file-tree diff; keep per-slice approval (it is QRASPI's design-review artifact).
- `skills/qraspi-research/SKILL.md` — review surfaces exceptions/open questions rather than ceremonial reading of every fact.

### 2c. Evals for Increment 2
- routing.jsonl: Light case → expect `qrspi-plan` with no spec; Full case → full sequence; risky-small → must not be Direct.
- quality.jsonl: spec ≤200 lines with no hidden appendix; combined Light plan has all six sections.

### 2d. Validation for Increment 2 — same gate block as 1f, plus route floor must not regress.

## Full file footprint

Skills (14 SKILL.md + templates): `skills/qrspi-{questions,research,spec,plan,implement}/*`, `skills/qraspi-{questions,research,architecture,plan,implement,graduate}/*`, `skills/tdd-loop/SKILL.md`, `skills/fitness-functions/SKILL.md` (cross-links only).
Agents (8): `claude|opencode/agents/{qrspi-orchestrator,qrspi-implement,qraspi-orchestrator,qraspi-builder}.md`.
Commands (24): `claude|opencode/commands/qrspi-*.md`, `qraspi-*.md`.
Docs/evals: `evals.md`, `tools/skill-evals/datasets/{routing,quality}.jsonl`, root `AGENTS.md` + `CLAUDE.md` (Persistent Decisions entry + Open Loops; mirror edit, `diff` must stay clean), `pi/SKILLS-local.md` triage rationales for the changed skills.
Not touched: global config trees, primitive counts, state tags, README badges.

## Sequencing rule
Do not combine Increments 1 and 2 into one change. Increment 1 must land, pass the gate block, and get its routing evals recorded before Increment 2 starts.
<!-- <AI-Generated END> -->
