# Conventions — Principles, Anti-Patterns, Discipline, Recovery, Report

Depth for `dotnet-sql-react-app-scaffold`. Loaded on demand; SKILL.md carries only the summary.

## Domain principles

| # | Principle | Why |
|---|-----------|-----|
| 1 | Defaults are checked in | A rule that lives only on one machine is not a rule |
| 2 | Warnings are errors from commit one | Retrofitting strictness to a grown codebase costs orders of magnitude more |
| 3 | Secrets live in the environment, never the repo | A leaked connection string or token in git history is a breach, not a mistake |
| 4 | The stack is fixed, not chosen per project | Every repo looks the same; the scaffold wires the standard stack, it does not debate it |
| 5 | Private feeds are scoped | Org packages come only from GitLab, public ones only from the public/mirrored feed — no dependency confusion |
| 6 | Local and CI builds use the same pins | `global.json`, `.nvmrc`, `packageManager`, lockfiles, `requirements.txt` — same versions everywhere |
| 7 | Say only what is true about CI | A pipeline that does not exist yet is reported as a template, never as running or gating |
| 8 | Verify by running | A captured exit code beats a claim |
| 9 | InMemory for speed, SQL Server once for truth | Unit/integration on InMemory; E2E applies migrations and runs on real SQL Server |

## AI discipline (WRONG / RIGHT)

| WRONG | RIGHT |
|-------|-------|
| "Add a connection string to appsettings.json for now" | User Secrets locally; masked CI variable once CI is enabled; `.env.example` template in repo |
| "CI will catch it" / "the pipeline is green" | CI is a template until enabled; run every VERIFY command locally and capture exit codes |
| Writing `.gitlab-ci.yml` directly | Write `.gitlab-ci.template.yml`; enabling is a separate, approved MR |
| Putting a GitLab token in `nuget.config` / `.npmrc` | `%GITLAB_PACKAGE_TOKEN%` / `${GITLAB_NPM_TOKEN}` references; the value lives in the shell profile or `CI_JOB_TOKEN` |
| Writing the org's real package scope into a shared template | Placeholders (`<org>`, `<gitlab-host>`) filled from DETECT answers in the target repo only |
| TypeScript Playwright suite | Python `pytest-playwright` in `tests/e2e-python/` — the standard stack |
| FluentAssertions / NSubstitute from `test-scaffold` defaults | Shouldly + Moq |
| Scaffolding into a non-empty directory without asking | DETECT first: existing source → stop and route to the architecture-checklist skills |

## Anti-patterns

| # | Anti-pattern | Fix |
|---|--------------|-----|
| 1 | Style enforced only in an IDE | `.editorconfig` + `EnforceCodeStyleInBuild` + `dotnet format --verify-no-changes` |
| 2 | NuGet vulnerabilities surface at deploy time | `NuGetAudit` in `Directory.Build.props` (warnings → errors) |
| 3 | Secrets in `appsettings.json` or a committed `.env` | User Secrets / env vars; `.gitignore` the real files |
| 4 | Direct pushes to `main` | Protected branch: MR-only, threads resolved, squash; "Pipelines must succeed" once CI is enabled |
| 5 | Mocking `DbContext` | EF Core InMemory provider in unit/integration tests; real SQL Server in E2E |
| 6 | Trusting InMemory for relational behavior | Constraints, transactions and SQL translation are only proven by the E2E run on SQL Server |
| 7 | Unscoped private feed | `packageSourceMapping` + npm scope registry |
| 8 | Playwright image tag ≠ `playwright` pin | Match `mcr.microsoft.com/playwright/python:vX` to `requirements.txt` |
| 9 | React tests by container/class selector | `getByRole` / `getByLabel` web-first assertions |
| 10 | API returns stack traces / SQL errors | `ProblemDetails` responses; HSTS; strict CORS; authz on endpoints |
| 11 | Report or README says "CI green" before CI exists | "CI: template, not enabled" + the enable checklist as open items |

## Error recovery

| Scenario | Recovery |
|----------|----------|
| `dotnet build` fails with SDK-not-found | Install the SDK band pinned in `global.json` |
| `dotnet restore` 401/404 on the GitLab feed | `GITLAB_PACKAGE_USER`/`GITLAB_PACKAGE_TOKEN` unset or token lacks `read_api`; in CI, the source project's job-token allowlist |
| `npm ci` 401/404 on `@<design-system-scope>/*` | `GITLAB_NPM_TOKEN` unset; `.npmrc` host/project id wrong; in CI, the job-token allowlist — or, for cross-project dependencies, a deploy token as `GITLAB_NPM_TOKEN` |
| Integration test: "services for database providers … have been registered" | The factory did not remove every registration generic over the context — see `repo-files.md` |
| E2E: API never reaches `/health` | Local SQL Server down or migrations not applied; connection string missing from User Secrets; `--no-launch-profile` + `ASPNETCORE_ENVIRONMENT=Development` |
| E2E: page loads but API calls fail | Web built without `VITE_API_BASE_URL=http://127.0.0.1:5000`, or CORS origin `http://127.0.0.1:4173` not allowed |
| `dotnet format --verify-no-changes` fails | `.editorconfig` not at repo root or not `root = true`; run `dotnet format` and commit |
| Existing non-empty directory | STOP; confirm intent; route existing repos to the architecture-checklist skills |

## Setup report template

```markdown
# Project setup report — <name>

- Layout created: repo-root files + src/Api, src/web, tests/{Api.UnitTests,Api.IntegrationTests,e2e-python}
- Stack wired: API (vertical-slice | controller-based) · EF Core 10 + SQL Server · Serilog ·
  web (React Aria, TanStack Table, RTK Query, Tailwind v4, design system) · tests (xUnit,
  Shouldly, Moq, InMemory) · E2E (pytest-playwright)
- Private feeds: nuget.config (<feed>) · .npmrc (<scope>) — tokens via env only
- GitLab project: <url> · protected branches: main (MR-only, threads resolved, squash,
  approvals: <N or convention>)
- Local verification (captured exit codes):
  - dotnet build -c Release / dotnet test / dotnet format --verify-no-changes: PASS/FAIL
  - npm ci + tsc --noEmit + lint + vitest + build (src/web): PASS/FAIL
  - pytest (tests/e2e-python, local SQL Server, migrations applied): PASS/FAIL
- CI: template (.gitlab-ci.template.yml), not enabled
- Open items: the "Enabling CI" checklist (runner/images, job-token allowlist, SA_PASSWORD,
  rename in an MR, then "Pipelines must succeed"); <anything else>
```
