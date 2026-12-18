---
name: dotnet-sql-react-app-scaffold
audience: team
description: >
  Scaffolds a new .NET 10 + SQL Server + React/TypeScript repo for self-hosted GitLab on a fixed
  house stack (EF Core, FreeMediator, React Aria, RTK Query, Tailwind; xUnit + Shouldly + Moq,
  Vitest, Playwright in pytest), with root config files, private NuGet/npm feeds, branch
  protection and a CI template that is not yet enabled. Use when starting a new full-stack .NET
  + MS SQL + React project on GitLab.
---

# .NET + SQL + React App Scaffold (Self-Hosted GitLab)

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
            design grade mode. Ask for the org's
            GitLab host, the npm scope of the design system, and the NuGet group/project id.

SCAFFOLD    Create the repo layout and root files (references/repo-files.md):
              Directory.Build.props · .editorconfig · global.json · .nvmrc · .gitignore
              nuget.config · .config/dotnet-tools.json (dotnet-ef) · App.slnx
              .gitlab-ci.template.yml (NOT .gitlab-ci.yml — see constraint 6)
              src/Api · src/web (.npmrc, .env.example) · tests/Api.UnitTests
              tests/Api.IntegrationTests · tests/e2e-python

API+WEB     src/Api: ASP.NET Core Web API via feature-slice (FreeMediator +
            FluentValidation + Mapster); Serilog from configuration; `/health` mapped; CORS
            origins from `Cors:AllowedOrigins`. Use feature-slice's
            controller endpoint scope if the team's API is controller-based. src/web: a Vite + strict TS
            app (Vitest, RTL, ESLint), then add React Aria, TanStack Table, RTK Query, Tailwind v4 and the design-system
            packages (repo-files.md → "Web packages"). Wire web → API via VITE_API_BASE_URL.

TESTS       Solution + xUnit projects (Shouldly, Moq; integration via WebApplicationFactory on
            a per-factory SQL Server database) with one passing test each; Python E2E suite (pytest +
            pytest-playwright) whose conftest starts the API and the built web app
            (repo-files.md → "Solution and test projects", "E2E suite").

DB          EF Core 10 + SqlServer provider, initial DbContext and first migration via
            migration-manager; connection string from User Secrets — never hardcoded.
            All tests run on SQL Server with migrations applied, never EF Core InMemory:
            LocalDB on Windows, else TEST_SQL_CONNECTION (Developer edition or container).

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
local_checks: build=_ tests=_ web=_ e2e=_   # pass | fail | not-run, from exit codes
push_approved: true | false
next_action: [the next step, or the blocker when BLOCKED]
</dotnet-sql-react-scaffold-state>
```

## Output Template

- **Standard stack, root files, registry config, solution/test projects, E2E suite** — `references/repo-files.md`.
- **`.gitlab-ci.template.yml` + enable checklist + CI variables + runner notes** — `references/gitlab-ci.md`.
- **GitLab project settings checklist (branches, merge requests, security baseline)** — `references/gitlab-setup.md`.
- **Depth: principles, anti-patterns, discipline rules, error recovery, setup report template** — `references/conventions.md`.
