---
name: modernization-analyzer
audience: team
description: >
  Analyzes legacy codebases and produces phased modernization plans with risk scores and effort
  estimates, for Python (2 to 3.12+, sync to async, Flask/Django to FastAPI, requirements.txt to
  pyproject.toml), React (class components to hooks, CRA to Vite, React 16/17 to 18 to 19, JS to
  TS, Enzyme to RTL, legacy Redux to RTK), Vue (Options to Composition API, Vue 2 to 3, Vue CLI to
  Vite, Vuex to Pinia, Vue Test Utils to Vitest), .NET (.NET Framework to .NET 10, ASP.NET to
  Blazor, breaking changes, NuGet blockers) and Rust (C/C++ to Rust via FFI strangler fig, edition
  upgrades 2015 to 2024, deprecated crates, sync to async). Use when assessing or planning an
  upgrade or legacy migration before doing it. Does NOT perform the migration: it assesses,
  quantifies risk, and plans. Not for grading current code (architecture-checklist).
---

# Modernization Analyzer

> "Big bang rewrites fail. Incremental migration succeeds."
> -- Martin Fowler, *Refactoring*

## Core Philosophy

Legacy codebases accumulate debt in predictable, stack-specific patterns, but the way to assess
them is the same everywhere: inventory, score, sequence, report. This skill assesses, quantifies,
and plans. It does NOT perform the migration; the plan is the deliverable and execution is a
separate task (often a scaffolder or feature-slice skill for the target stack).

**Non-Negotiable Constraints:**
1. **Assess before acting** — never recommend a migration path without evidence from the codebase; a partial assessment produces a partial plan.
2. **Every recommendation cites evidence** — a grep count, a package version, a file path. "This looks like X" is not evidence.
3. **Incremental over big-bang** — every phase is independently deployable, reversible, and leaves the system working (strangler fig over rewrite).
4. **Preserve behavior unchanged** — modernization changes infrastructure, not business logic; characterization tests come before risky changes.
5. **Dependencies are the real blockers** — find the unmaintained package, COM interop, or missing peer support first; a path blocked by one is not viable.
6. **Plan, don't execute** — no code edits; risk and effort are scored per migration path.

## Workflow

```
DETECT   Identify the stack and the migration path(s) from manifests and source:
         package.json / pyproject.toml / requirements.txt / *.csproj / Cargo.toml / C/C++ sources.
         Then load references/<lang>.md for that stack BEFORE scanning. Mixed repos: one pass per stack.
SCAN     Inventory with the stack's commands (versions, frameworks, packaging, tests, coverage,
         deprecated APIs). Record counts, not impressions.
ASSESS   Score each migration path: Effort (S/M/L/XL) · Risk (Low/Med/High) · Blocker potential.
         Use the stack's risk matrix; identify the critical path and quick wins.
PLAN     Phase 0 prerequisites (characterization tests, CI) → low-risk tooling wins → tests →
         version/framework → architecture/components → state & data → types/auth. Each phase:
         scope, effort, risk, success criteria, rollback.
REPORT   Deliver the plan with evidence, risk scores, and effort (Output Template). .NET adds a
         VALIDATE step (team walk-through, blocker mitigations, stakeholder sign-off).
```

| Stack | Detection signal | Entry file | Deeper files |
|---|---|---|---|
| Python | `*.py`, `requirements.txt`, `setup.py`, `pyproject.toml` | `references/python.md` | `references/python-scan-commands.md`, `references/python-migration-risk-matrix.md`, `references/python-domain-principles.md`, `references/python-discipline-and-recovery.md`, `references/python-assessment-summary-template.md`, `references/python-compatibility-patterns.md` |
| React | `react` in `package.json` | `references/react.md` | `references/react-migration-risk-matrix.md`, `references/react-version-migration.md`, `references/react-domain-principles.md`, `references/react-discipline-and-recovery.md`, `references/react-assessment-output-template.md` |
| Vue | `vue` in `package.json`, `*.vue` | `references/vue.md` | `references/vue-migration-risk-matrix.md`, `references/vue-version-migration.md`, `references/vue-domain-principles.md`, `references/vue-discipline-and-recovery.md`, `references/vue-assessment-output-template.md` |
| .NET | `*.csproj` targeting `net4x`, `packages.config`, `System.Web` | `references/dotnet.md` | `references/dotnet-breaking-changes-catalog.md`, `references/dotnet-breaking-changes-4x-to-10.md`, `references/dotnet-migration-decision-matrix.md`, `references/dotnet-package-replacement-map.md`, `references/dotnet-api-replacement-patterns.md`, `references/dotnet-aspnet-to-blazor-patterns.md` |
| Rust / C/C++ | `Cargo.toml` (edition, runtime) or C/C++ sources to rewrite | `references/rust.md` | `references/rust-assessment-principles.md`, `references/rust-discipline-and-recovery.md`, `references/rust-migration-risk-matrix.md`, `references/rust-ffi-patterns.md`, `references/rust-output-templates.md` |

**Exit criteria:** every identified path scored with evidence; blockers listed with mitigations;
phased plan delivered; stack-specific artifacts (e.g. Rust FFI inventory, .NET package
compatibility) included where the entry file requires them.

## State Block

```xml
<modernization-state>
  phase: DETECT | SCAN | ASSESS | PLAN | VALIDATE | REPORT | COMPLETE
  stack: python | react | vue | dotnet | rust | mixed | unknown
  migration_path: [e.g. "Vue 2 → 3", "C → Rust FFI", ".NET Framework 4.8 → .NET 10"]
  details: [stack-specific fields listed in references/<lang>.md]
  migration_paths_identified: 0
  blockers_identified: 0
  last_action: [description]
  next_action: [description]
</modernization-state>
```

## Output Template

Shared skeleton; the stack's entry file names its full template and any extra artifacts.

```markdown
## Modernization Assessment: [project] ([stack])
**Current**: [versions / framework / tooling] | **Target**: [versions] | **Test coverage**: [N% | unknown]

### Migration Paths
| Path | Evidence | Effort (S/M/L/XL) | Risk (Low/Med/High) | Blocker? |
|------|----------|-------------------|---------------------|----------|

### Blockers
| Blocker | Evidence | Mitigation |
|---------|----------|------------|

### Phased Plan
| Phase | Scope | Effort | Risk | Success criteria | Rollback |
|-------|-------|--------|------|------------------|----------|
```

## Integration with Other Skills

| Skill | Relationship |
|-------|-------------|
| `architecture-checklist` | Grade the structure after modernization; this skill plans, that one grades. |
| `owasp-security-review` | Re-review after a framework or version change; security patterns move with it. |
| `ef-migration-manager` / `alembic-migration-manager` / `sqlx-migration-manager` | Database schema migration that a plan calls for. |
| `react-app-scaffolder` / `vue-app-scaffolder` / `fastapi-scaffolder` / `dotnet-vertical-slice` | Scaffold the target structure the plan migrates into. |
| `supply-chain-audit` | Deeper CVE / license analysis when the scan finds vulnerable dependencies. |
