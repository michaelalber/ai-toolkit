# Conventions — Principles, Anti-Patterns, Discipline, Recovery, Report

Depth for `dotnet-sql-react-app-scaffold`. Loaded on demand; SKILL.md carries only the summary.
Host-neutral: GitLab and GitHub specifics live in `host-gitlab.md` and `host-github.md`.

## Domain principles

| # | Principle | Why |
|---|-----------|-----|
| 1 | Defaults are checked in | A rule that lives only on one machine is not a rule |
| 2 | Warnings are errors from commit one | Retrofitting strictness to a grown codebase costs orders of magnitude more |
| 3 | Secrets live in the environment, never the repo | A leaked connection string or token in git history is a breach, not a mistake |
| 4 | The stack is fixed, not chosen per project | Every repo looks the same; the scaffold wires the standard stack, it does not debate it |
| 5 | Private feeds are scoped | Org packages come only from the org feed, public ones only from the public/mirrored feed — no dependency confusion |
| 6 | Local and CI builds use the same pins | `global.json`, `.nvmrc`, `packageManager`, lockfiles, `requirements.txt` — same versions everywhere |
| 7 | Say only what is true about CI | A pipeline that does not exist yet is reported as a template, never as running or gating |
| 8 | Verify by running | A captured exit code beats a claim |
| 9 | Test on the production database | Unit, integration and E2E all run on SQL Server with the real migrations; never the EF Core InMemory provider (Microsoft discourages it) |

## AI discipline (WRONG / RIGHT)

| WRONG | RIGHT |
|-------|-------|
| "Add a connection string to appsettings.json for now" | User Secrets locally; masked CI variable once CI is enabled; `.env.example` template in repo |
| "CI will catch it" / "the pipeline is green" | CI is a template until enabled; run every VERIFY command locally and capture exit codes |
| Writing the live CI file (`.gitlab-ci.yml`, `.github/workflows/ci.yml`) directly | Write `ci/<host>-ci.template.yml`; enabling is a separate, approved merge/pull request |
| Putting a registry token in `nuget.config` / `.npmrc` | `%ORG_PACKAGE_TOKEN%` / `${ORG_NPM_TOKEN}` references; the value lives in the shell profile or the CI workflow token |
| Writing the org's real package scope into a shared template | Placeholders (`<org>`, `<org-nuget-feed>`, `<design-system-scope>`) filled from DETECT answers in the target repo only |
| Guessing a host the skill has no file for | Write the CI and settings from the closest host file, mark host-specific lines `# VERIFY:`, and say so in the report |
| TypeScript Playwright suite | Python `pytest-playwright` in `tests/e2e-python/` — the standard stack |
| FluentAssertions / NSubstitute | Shouldly + Moq |
| Scaffolding into a non-empty directory without asking | DETECT first: existing source → stop and route to the `design` skill (grade mode) |

## Anti-patterns

| # | Anti-pattern | Fix |
|---|--------------|-----|
| 1 | Style enforced only in an IDE | `.editorconfig` + `EnforceCodeStyleInBuild` + `dotnet format --verify-no-changes` |
| 2 | NuGet vulnerabilities surface at deploy time | `NuGetAudit` in `Directory.Build.props` (warnings → errors) |
| 3 | Secrets in `appsettings.json` or a committed `.env` | User Secrets / env vars; `.gitignore` the real files |
| 4 | Direct pushes to `main` | Protected branch: merge/pull request only, threads resolved, squash; required CI checks once CI is enabled |
| 5 | Mocking `DbContext` | A real SQL Server test database: never-committed transaction per handler test class, a database per `ApiFactory` |
| 6 | EF Core InMemory or SQLite as a stand-in | Hides constraint, transaction and SQL-translation bugs; test on SQL Server (LocalDB or `TEST_SQL_CONNECTION`) |
| 7 | Unscoped private feed | `packageSourceMapping` + npm scope registry |
| 8 | Playwright image tag ≠ `playwright` pin | Match `mcr.microsoft.com/playwright/python:vX` to `requirements.txt` |
| 9 | React tests by container/class selector | `getByRole` / `getByLabel` web-first assertions |
| 10 | API returns stack traces / SQL errors | `ProblemDetails` responses; HSTS; strict CORS; authz on endpoints |
| 11 | Report or README says "CI green" before CI exists | "CI: template, not enabled" + the enable checklist as open items |

## Error recovery

| Scenario | Recovery |
|----------|----------|
| `dotnet build` fails with SDK-not-found | Install the SDK band pinned in `global.json` |
| `dotnet restore` / `npm ci` 401/403/404 on the org feed | `ORG_PACKAGE_USER`/`ORG_PACKAGE_TOKEN`/`ORG_NPM_TOKEN` unset or the wrong token type; host causes in `host-<host>.md` → "Error recovery" |
| Integration test: "services for database providers … have been registered" | The factory did not remove every registration generic over the context — see `repo-files.md` |
| Tests fail to connect (LocalDB not found, login failed) | Not on Windows or LocalDB missing: set `TEST_SQL_CONNECTION` to a SQL Server Developer instance or container (server only, a login with `dbcreator`) |
| E2E: API never reaches `/health` | Local SQL Server down or migrations not applied; connection string missing from User Secrets; `--no-launch-profile` + `ASPNETCORE_ENVIRONMENT=Development` |
| E2E: page loads but API calls fail | Web built without `VITE_API_BASE_URL=http://127.0.0.1:5000`, or CORS origin `http://127.0.0.1:4173` not allowed |
| `dotnet format --verify-no-changes` fails | `.editorconfig` not at repo root or not `root = true`; run `dotnet format` and commit |
| Existing non-empty directory | STOP; confirm intent; route existing repos to the `design` skill (grade mode) |

## Setup report template

```markdown
# Project setup report — <name>

- Layout created: repo-root files + src/Api, src/web, tests/{Api.UnitTests,Api.IntegrationTests,e2e-python}
- Stack wired: API (vertical-slice | controller-based) · EF Core 10 + SQL Server · Serilog ·
  web (React Aria, TanStack Table, RTK Query, Tailwind v4, design system) · tests (xUnit,
  Shouldly, Moq, SQL Server test databases) · E2E (pytest-playwright)
- Private feeds: nuget.config (<feed>) · .npmrc (<scope>) — tokens via env only
- Host: <GitLab | GitHub | other> · project: <url> · main protected (merge/pull request only,
  threads resolved, squash, approvals: <N or convention>)
- Local verification (captured exit codes):
  - dotnet build -c Release / dotnet test / dotnet format --verify-no-changes: PASS/FAIL
  - npm ci + tsc --noEmit + lint + vitest + build (src/web): PASS/FAIL
  - pytest (tests/e2e-python, local SQL Server, migrations applied): PASS/FAIL
- CI: template (ci/<host>-ci.template.yml), not enabled
- Open items: the host file's "Enabling CI" checklist (runners/images, registry access for the
  CI token, SA_PASSWORD, move the template in a merge/pull request, then required checks);
  <anything else>
```

## Security baseline to verify in code (any host)

- [ ] All SQL via EF Core LINQ/parameters — no string-concatenated SQL
- [ ] Separate privileges for schema migration vs runtime app DB user
- [ ] HTTPS/HSTS on, strict CORS origins, `ProblemDetails` error responses (no stack traces or
      SQL errors in responses), authorization + resource-ownership checks on endpoints
- [ ] Private feeds scoped: `nuget.config` package source mapping and the `.npmrc` scope line, with
      tokens only as `%VAR%` / `${VAR}` references
- [ ] Local hooks: `tsc --noEmit`, ESLint (react + jsx-a11y), `dotnet format --verify-no-changes`
      run via pre-push/pre-commit — the only automated gate until CI is enabled
