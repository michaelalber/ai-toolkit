---
name: design
audience: team
description: >
  Architecture and domain design in five modes: grade an existing .NET, Python, PHP or React
  codebase against its own style (A–F, file:line evidence); critique a design or plan
  Socratically; compare patterns for one decision; record and revisit decisions as ADRs; model a
  domain with DDD (language, bounded contexts, aggregates). Use when asked to review, grade,
  critique or stress-test a design, compare options, write down decisions, or model a domain.
  Not for catching up on recent repo changes (/context-prime).
---

# Design

## Core Philosophy

One skill for architecture judgment, in five modes. Grade finds *what* is wrong in code with
counted evidence; critique, patterns and decisions build the human's judgment about *why*;
domain names the concepts everything else uses. The modes share four rules; each mode's
workflow, state block and templates live in its reference file, loaded on demand.

**Non-Negotiable Constraints:**
1. **Detect or ask before judging** — grade only after language, version, framework and architecture style are known; critique only after the intake; never assume the latest version or a style
2. **Judge against the style in use** — a coherent layered API is never penalized for not being vertical-slice; the finding is incoherence or a leaky boundary, never the choice of style
3. **Evidence or questions, never verdicts from taste** — grade findings cite `file:line` and the grade is counted from the tally; critique asks what breaks rather than asserting it, and every criticism names the component, the load and the failure mode
4. **The human decides** — options come with costs (always including the simplest); accepted tradeoffs are recorded with the conditions that reopen them; ADRs need at least two genuine alternatives; domain terms come from the business, not from you
5. **Architecture, not security** — vulnerabilities go to `owasp-security-review`; note them and route there

## Workflow

Pick the mode from the request, LOAD its file, then follow that file's workflow.

| Mode | When | Load | Workflow |
|---|---|---|---|
| Grade | "review / audit / grade this codebase" (a stack is present or named) | `references/grade.md`, then `references/<lang>.md` | DETECT → SCAN → REPORT → RECOMMEND |
| Critique | "stress-test / challenge / tell me what you think of" a described system | `references/critique.md` | CHALLENGE → ATTEMPT → COMPARE → REFLECT |
| Patterns | one concrete decision between 2–3 designs (Strategy vs switch, events vs calls) | `references/pattern-tradeoffs.md` | user proposes → alternatives with a cost column → user decides |
| Decisions | record an ADR (`docs/adr/NNNN-*.md`) or review past ones | `references/decision-journal.md` | capture → alternatives → consequences as predictions → 30/90/180-day reviews |
| Domain | ubiquitous language, bounded contexts, aggregates, context map | `references/domain-model.md` | LANGUAGE → CONTEXTS → AGGREGATES → MAP → REVIEW |

A vague request ("our architecture feels messy") with code present → grade, then offer critique
for D/F results. Without code → critique. Overdue decision reviews are raised at session start.

Deeper files, loaded when a mode file points at them:
- Grade: `references/dotnet.md`, `references/dotnet-layered-ntier.md`, `references/dotnet-cqrs-patterns.md`, `references/dotnet-framework-detection.md`, `references/dotnet-red-flags.md`, `references/dotnet-review-checklist.md`, `references/python.md`, `references/python-ruff-config.md`, `references/python-mypy-config.md`, `references/python-review-checklist.md`, `references/php.md`, `references/php-conventions.md`, `references/php-review-checklist.md`, `references/react.md`, `references/react-eslint-configuration.md`, `references/react-review-checklist.md`
- Critique: `references/questioning-patterns.md`, `references/evaluation-frameworks.md`, `references/principles-and-recovery.md`, `references/operating-guide.md`
- Patterns: `references/pattern-catalog.md`, `references/tradeoff-matrices.md`
- Decisions: `references/adr-templates.md`, `references/retrospective-prompts.md`

Mode and language files name knowledge-base lookups. If grounded-code-mcp is unavailable, continue and say so.

## Output Template

Each mode's report or session template is in its mode file: the graded report and the A–F
rubric in `references/grade.md`, the vulnerability report and tradeoff acceptance form in
`references/critique.md` (full templates in `references/evaluation-frameworks.md`), the
comparison matrix in `references/pattern-tradeoffs.md`, the ADR template in
`references/decision-journal.md`, and the domain tables in `references/domain-model.md`.
