---
name: architecture-checklist
audience: team
description: >
  Grades an existing .NET, Python, PHP, Rust, React or Vue codebase against a per-language
  checklist with file:line evidence and an A–F grade. Detects language, version, framework and
  architecture style first, then checks boundaries, error handling, config/secrets and tests plus
  the stack's own discipline: .NET controller/handler discipline, EF Core lifetimes and
  layered-vs-vertical-slice coherence; Python mypy/ruff type and complexity checks; Laravel
  service layer and strict typing; Rust clippy, ownership and unsafe justification; React hooks
  discipline and effect correctness; Vue Composition API reactivity. Use when asked to review,
  audit or grade a .NET/Python/PHP/Rust/React/Vue codebase's architecture. Not for Socratic
  critique (architecture-review), security audits (owasp-security-review), or new test-first
  code (tdd-loop).
---

# Architecture Checklist

> "A checklist cannot fly a plane, but a pilot cannot fly safely without one."
> — Atul Gawande

## Core Philosophy

One workflow, one grading rubric and one report shape for every language; the checks themselves
are language-specific and live in `references/<lang>.md`. Six shared values: evidence over
opinion · feature cohesion · dependencies point inward · explicit error handling · config &
secrets hygiene · tests gate change. Each language file has its own "what it means" table.

**Non-Negotiable Constraints:**
1. **Detect before judging** — no checklist item is applied until the language, version, framework, and structure are known
2. **Grade against the style actually used** — detect the architecture style (e.g. layered/N-tier controllers vs vertical-slice CQRS) first and grade the codebase against its own style; a coherent layered API is never penalized for not being vertical-slice. The finding is incoherence or a leaky boundary, never the choice of style
3. **Evidence or it is not a finding** — every finding cites `file:line` and the offending pattern
4. **Version-correct advice only** — never recommend an API the detected version does not have
5. **The grade is counted, not felt** — the A–F grade comes from the tally of findings
6. **Architecture, not security** — vulnerability findings go to `owasp-security-review`; note them and route there

## Workflow

Shared skeleton: `DETECT → SCAN → REPORT → RECOMMEND`.

```
DETECT     Identify the language(s) from the table below, then LOAD references/<lang>.md BEFORE
           scanning — it holds that language's version/framework/style detection, tooling and
           checklist. Record version, framework, structure, style and whether tests exist. If a
           version or style cannot be determined, ask — never assume the latest. Mixed repo (e.g.
           .NET API + React SPA): one full pass per language, one report section each.

SCAN       Run the language checklist section by section. Gather evidence with the language's
           tooling (lint, type checker, analyzers, grep). Every violation becomes a finding with
           file:line and a severity (critical/high/medium/low).

REPORT     Emit the graded report (Output Template). Grade = function of counted findings.

RECOMMEND  Prioritize: critical → quick wins → modernization. Version-gate every recommendation.
           Never propose a cross-style rewrite as a finding; list it as an optional migration
           with an effort estimate.
```

| Language | Detection signal | Entry file | Deeper files |
|---|---|---|---|
| .NET / Blazor | `*.csproj`, `*.sln` | `references/dotnet.md` | `references/dotnet-layered-ntier.md`, `references/dotnet-cqrs-patterns.md`, `references/dotnet-framework-detection.md`, `references/dotnet-red-flags.md`, `references/dotnet-review-checklist.md` |
| Python | `pyproject.toml`, `setup.py`, `requirements*.txt` | `references/python.md` | `references/python-ruff-config.md`, `references/python-mypy-config.md`, `references/python-review-checklist.md` |
| PHP / Laravel | `composer.json` | `references/php.md` | `references/php-conventions.md`, `references/php-review-checklist.md` |
| Rust | `Cargo.toml` | `references/rust.md` | `references/rust-clippy-configuration.md`, `references/rust-review-checklist.md` |
| React | `react` in `package.json` | `references/react.md` | `references/react-eslint-configuration.md`, `references/react-review-checklist.md` |
| Vue | `vue` in `package.json` | `references/vue.md` | `references/vue-eslint-configuration.md`, `references/vue-review-checklist.md` |

Each entry file also carries that language's AI Discipline Rules and grounding notes.

## State Block

```
<arch-checklist-state>
language: dotnet | python | php | rust | react | vue
mode: DETECT | SCAN | REPORT | RECOMMEND | COMPLETE
detected: [version | framework | structure | tests:yes/no — fields per references/<lang>.md]
issues_found: [critical:N high:N medium:N low:N]
last_action: [what was just done]
next_action: [what should happen next]
</arch-checklist-state>
```

.NET adds `architecture_style: layered-controllers | vertical-slice-cqrs | mixed`.

## Output Template

Shared report skeleton. The header line, section names, any extra audit table (Rust `unsafe`,
React hooks/effects, Vue reactivity/watchers) and the **F** examples come from `references/<lang>.md`.

```markdown
## Architecture Checklist: [project] ([Language])
[language header line: version | framework | style | tests]

| Section | Pass | Fail | Warn |
|---------|------|------|------|
| [language sections] | … | … | … |

### Grade: [A–F]

| Severity | Location | Finding | Recommendation |
|----------|----------|---------|----------------|
| CRITICAL | file:line | [pattern] | [version-gated fix] |

[language audit table, if any]
**Quick wins**: [low-effort, high-impact] · **Modernization**: [larger items with effort estimate]
```

Grading: **A** 0 crit/0 high/≤3 med · **B** 0 crit/≤2 high · **C** 0 crit, gaps in one area ·
**D** 1+ crit · **F** fundamental problems (language examples in `references/<lang>.md`).

## Integration with Other Skills

- **`architecture-review`** — When the grade is D/F, escalate to the Socratic critic: this checklist finds _what_ is wrong; `architecture-review` builds _why_.
- **`owasp-security-review`** — Companion for the security dimension.
- **`modernization-analyzer`** — When findings cluster around legacy patterns or an EOL framework, route to a phased modernization plan.
- **`tdd-loop`** — Methodology for adding tests the checklist flags as missing, and for driving any refactor.
- **Language companions** — correct-pattern references (`dotnet-vertical-slice`, `dotnet-controller-api-scaffolder`, `ef-migration-manager`, `python-feature-slice`, `rust-feature-slice`, `react-feature-slice`, `vue-feature-slice`) are named in each `references/<lang>.md`.
