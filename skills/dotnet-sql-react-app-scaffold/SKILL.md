---
name: dotnet-sql-react-app-scaffold
audience: team
description: >
  Scaffolds a new .NET 10 + SQL Server + React/TypeScript project for self-hosted GitLab on a
  fixed stack: ASP.NET Core Web API with EF Core 10, FreeMediator, FluentValidation, Mapster and
  Serilog; React with React Aria, TanStack Table, RTK Query and Tailwind v4; xUnit + Shouldly +
  Moq, Vitest + RTL, and Playwright E2E in Python (pytest). Writes root config files, private
  GitLab NuGet/npm registry access, protected-branch setup, and a ready-to-enable CI template.
  Use when starting a new full-stack .NET + MS SQL + React project on self-hosted GitLab, "stand
  up dotnet sql react gitlab", or "bootstrap a new web app repo". Do NOT use for an existing
  repo (use dotnet-architecture-checklist / react-architecture-checklist), for GitHub Actions,
  or for a single feature in an existing codebase (use dotnet-vertical-slice / react-feature-slice).
---

# .NET + SQL + React App Scaffold (Self-Hosted GitLab)

> "You can't enforce in the pipeline what you never wrote down in the repo. The first commit is
> the constitution."
> -- adapted from CI/CD practice

## Core Philosophy

A new full-stack project fails slowly when its defaults are implicit: warnings that build on one
machine, secrets in a config file, a dependency pulled from the wrong feed. This skill makes the
defaults **explicit and checked in** — `Directory.Build.props`, `.editorconfig`, `global.json`,
`nuget.config`, `.npmrc` at the repo root — so every machine builds the same way from the first
commit. The stack is fixed (see `references/repo-files.md` → "Standard stack"); the skill wires
it, it does not choose it. CI is shipped as a **template that is not yet enabled**: the exit gate
is local verification, and nothing in the repo or the report claims a pipeline runs.

**Non-Negotiable Constraints:**
1. ROOT-OWNED RULES — compiler/style/tool versions live in repo-root files (`Directory.Build.props`, `.editorconfig`, `global.json`, `.nvmrc`/`packageManager`, `.config/dotnet-tools.json`), never only on a dev machine.
2. WARNINGS ARE ERRORS — `TreatWarningsAsErrors` + `EnforceCodeStyleInBuild` + `NuGetAudit` in `Directory.Build.props`; `dotnet format --verify-no-changes` runs locally.
3. SECRETS NEVER IN REPO — connection strings in User Secrets locally; registry tokens via environment variables; the repo carries only templates (`.env.example`, `nuget.config`/`.npmrc` with `%VAR%`/`${VAR}` placeholders).
4. PRIVATE FEEDS ARE SCOPED — org packages restore only from the GitLab registry (NuGet `packageSourceMapping`, npm scope registry); everything else from the public or mirrored feed.
5. VERIFY BY RUNNING — the exit gate is commands actually executed locally with captured exit codes, never a claim.
6. NO PHANTOM PIPELINE — the CI file ships as `.gitlab-ci.template.yml`. Never describe it as running, green, or gating merges; enabling it is a separate, approved step (`references/gitlab-ci.md` → "Enabling CI").

The full principle set, discipline rules, anti-patterns, and recovery steps live in
`references/conventions.md`.

## Workflow

```
DETECT      Check `dotnet --version`, `node -v`, `python3 --version`, and whether the target
            holds code. An empty dir, or an empty GitLab project (no commits, or only
            README/LICENSE/.gitignore), proceeds. Existing source → STOP and route to
            dotnet-architecture-checklist / react-architecture-checklist. Ask for the org's
            GitLab host, the npm scope of the design system, and the NuGet group/project id.

SCAFFOLD    Create the repo layout and root files (references/repo-files.md):
              Directory.Build.props · .editorconfig · global.json · .nvmrc · .gitignore
              nuget.config · .config/dotnet-tools.json (dotnet-ef) · App.slnx
              .gitlab-ci.template.yml (NOT .gitlab-ci.yml — see constraint 6)
              src/Api · src/web (.npmrc, .env.example) · tests/Api.UnitTests
              tests/Api.IntegrationTests · tests/e2e-python

API+WEB     src/Api: ASP.NET Core Web API via dotnet-vertical-slice (FreeMediator +
            FluentValidation + Mapster); Serilog from configuration; `/health` mapped; CORS
            origins from `Cors:AllowedOrigins`. Use dotnet-controller-api-scaffolder for the
            endpoints if the team's API is controller-based. src/web: react-app-scaffolder,
            then add React Aria, TanStack Table, RTK Query, Tailwind v4 and the design-system
            packages (repo-files.md → "Web packages"). Wire web → API via VITE_API_BASE_URL.

TESTS       Solution + xUnit projects (Shouldly, Moq; integration via WebApplicationFactory on
            EF Core InMemory) with one passing test each; Python E2E suite (pytest +
            pytest-playwright) whose conftest starts the API and the built web app
            (repo-files.md → "Solution and test projects", "E2E suite").

DB          EF Core 10 + SqlServer provider, initial DbContext and first migration via
            ef-migration-manager; connection string from User Secrets — never hardcoded.
            InMemory serves unit/integration tests; E2E runs the real API on SQL Server with
            migrations applied, so the schema is exercised once.

GITLAB      Protected branches + merge-request settings (references/gitlab-setup.md). Leave
            "Pipelines must succeed" OFF until CI is enabled.

VERIFY      Run locally and capture exit codes: dotnet build -c Release · dotnet test ·
            dotnet format --verify-no-changes · (src/web) npm ci, tsc --noEmit, lint,
            npm test -- --run, npm run build · (tests/e2e-python) pytest against a local SQL
            Server with migrations applied. Non-zero → fix and re-run. Then ASK before any
            push; with approval push the initial commit (main is unprotected while the
            project is empty), afterwards only feature branches + merge requests.

REPORT      Setup report (references/conventions.md → "Setup report"): layout, stack wired,
            GitLab settings applied, commands run + exit codes, CI status "template, not
            enabled" + the enable checklist as open items.
```

**Exit criteria:** layout + root files created; API, web, tests and E2E scaffolded; every
VERIFY command exits 0 with captured exit codes; GitLab branch/MR settings applied;
`.gitlab-ci.template.yml` present and reported as not enabled; setup report emitted. A failing
command, or a missing local SQL Server for E2E, sets `phase: BLOCKED` with the blocker in
`next_action` — never `COMPLETE`.

## State Block

```
<dotnet-sql-react-scaffold-state>
phase: DETECT | SCAFFOLD | API+WEB | TESTS | DB | GITLAB | VERIFY | REPORT | BLOCKED | COMPLETE
project_name: [name]
target_dir: [path]
existing_repo_detected: true | false
api_style: vertical-slice | controller-based
private_feeds_configured: true | false   # nuget.config + .npmrc, tokens via env only
web_scaffolded: true | false
gitlab_project_url: [url]
protected_branches_configured: true | false
local_build: pass | fail | not-run
local_tests: pass | fail | not-run
local_web_checks: pass | fail | not-run
local_e2e: pass | fail | not-run
push_approved: true | false
ci: template-not-enabled                 # this skill never enables CI
last_action: [description]
next_action: [description]
</dotnet-sql-react-scaffold-state>
```

## Output Template

- **Standard stack, root files, registry config, solution/test projects, E2E suite** — `references/repo-files.md`.
- **`.gitlab-ci.template.yml` + enable checklist + CI variables + runner notes** — `references/gitlab-ci.md`.
- **GitLab project settings checklist (branches, merge requests, security baseline)** — `references/gitlab-setup.md`.
- **Depth: principles, anti-patterns, discipline rules, error recovery, setup report template** — `references/conventions.md`.

## Integration with Other Skills

| Skill | Relationship |
|-------|-------------|
| `dotnet-vertical-slice` | Scaffolds `src/Api` features (FreeMediator + FluentValidation + Mapster) — the default. |
| `dotnet-controller-api-scaffolder` | Endpoints instead, when the team's API is controller-based. |
| `react-app-scaffolder` | Scaffolds `src/web` (Vite + strict TS + Vitest + RTL + ESLint); this skill adds the stack packages. |
| `ef-migration-manager` | Creates and reviews the EF Core + SQL Server migrations for the DB phase. |
| `tdd-loop` | The inner loop for all domain logic once the skeleton is up. |
| `test-scaffold` | .NET test structure and naming — with Shouldly instead of FluentAssertions and Moq instead of NSubstitute. |
| `dotnet-security-review` / `react-security-review` | Run after the security baseline lands to verify it. |
| `security-review-federal` | Overlay if the project is federal/CUI (runner network and data handling change). |
| `fitness-functions` | Wire architecture rules (e.g. layering) as gates once CI is enabled. |
| `qraspi-skeleton` | If this project is a brand-new system being designed first, run QRASPI and let its Skeleton phase produce this layout from ADRs. |
| `dotnet-architecture-checklist` / `react-architecture-checklist` | Grade the finished scaffold — or an existing repo, instead of this skill. |
