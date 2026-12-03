# Conventions — Principles, Anti-Patterns, Discipline, Recovery, Report

Depth for `dotnet-sql-react-app-scaffold`. Loaded on demand; SKILL.md carries only the summary.

## Domain principles

| # | Principle | Why |
|---|-----------|-----|
| 1 | Defaults are checked in | A rule that lives only on one machine or only in CI is not a rule |
| 2 | Warnings are errors from commit one | Retrofitting strictness to a grown codebase costs orders of magnitude more |
| 3 | Secrets live in the environment, never the repo | A leaked connection string in git history is a breach, not a mistake |
| 4 | The pipeline must be able to block merges | A green-check that cannot block is decoration |
| 5 | Local and CI builds must be identical | `global.json`, `.nvmrc`, `packageManager`, lockfiles — same versions everywhere |
| 6 | Runner network is part of the design | On self-hosted/air-gapped GitLab, image pulls and SQL access are deliberate setup, not luck |
| 7 | Verify by running | A captured exit code beats a claim; local first, CI second |
| 8 | TDD + security baseline at the start | Test-first domain logic and parameterized SQL are cheap now, expensive later |

## AI discipline (WRONG / RIGHT)

| WRONG | RIGHT |
|-------|-------|
| "Add a connection string to appsettings.json for now" | User Secrets locally, masked GitLab CI variable in the pipeline, `.env.example` template in repo |
| "The pipeline will pass, trust me" | Run `dotnet build/test`, `tsc`, `lint`, `vitest` locally; capture exit codes; then watch the first GitLab pipeline |
| "Warnings can be fixed later" | `TreatWarningsAsErrors` + `dotnet format --verify-no-changes` in the pipeline from day one |
| `docker:dind` assumed for Testcontainers | Ask which Docker policy the runner allows; pick and document one of the four integration-test policies |
| Scaffolding into a non-empty directory without asking | DETECT first: existing repo → stop and route to the architecture-checklist skills |
| Committing `bin/`, `node_modules/`, or `.env` "just this once" | `.gitignore` covers them; secrets are never committed |

## Anti-patterns

| # | Anti-pattern | Fix |
|---|--------------|-----|
| 1 | Style enforced only in an IDE | `.editorconfig` + `EnforceCodeStyleInBuild` + `dotnet format --verify-no-changes` in CI |
| 2 | NuGet vulnerabilities surface at deploy time | `NuGetAudit` in `Directory.Build.props` (warnings → errors) |
| 3 | Secrets in `appsettings.json` or a committed `.env` | GitLab masked/protected CI variables; `.gitignore` the real files |
| 4 | Direct pushes to `main` | Protected branch: MR-only, approvals, threads resolved, pipeline must succeed, squash |
| 5 | Integration tests mock the DbContext for query logic | Test against real SQL Server (service container or Testcontainers per policy) |
| 6 | Playwright image tag ≠ installed version | Match `mcr.microsoft.com/playwright:vX` to `tests/e2e/package.json` |
| 7 | React tests by container/class selector | `getByRole` / `getByLabel` web-first assertions |
| 8 | API returns stack traces / SQL errors | `ProblemDetails` responses; HSTS; strict CORS; authz on endpoints |
| 9 | CI variables unmasked or unprotected | Mask on; protect on for protected-branch-only secrets |
| 10 | Runner can't pull images discovered at first pipeline | Pre-flight the runner's network/registry access; mirror if air-gapped |

## Error recovery

| Scenario | Recovery |
|----------|----------|
| `dotnet build` fails with SDK-not-found locally | Install the SDK pinned in `global.json`; `rollForward: latestPatch` keeps patch lines aligned |
| `npm ci` fails in CI but works locally | `packageManager`/`package-lock.json` mismatch — pin both, commit the lockfile |
| Pipeline red: runner can't pull image | Check runner network; mirror the image to the internal registry and rewrite `image:` |
| Integration tests can't reach SQL | Verify the `services:` alias, `ACCEPT_EULA`, masked `SA_PASSWORD`; or switch integration-test policy |
| `dotnet format --verify-no-changes` fails in CI but not locally | `.editorconfig` not at repo root or not `root = true`; run `dotnet format` locally and commit |
| Playwright version mismatch | Align container tag with `@playwright/test` version; run `npx playwright install` locally to sanity-check |
| Existing non-empty directory | STOP; confirm intent; route existing repos to the architecture-checklist skills |

## Setup report template

```markdown
# Project setup report — <name>

- Layout created: repo-root files + src/Api, src/web, tests/{Unit,Integration,e2e}
- API style: minimal-api | controller-based · DB: SQL Server (EF Core) · web: Vite + React + TS
- GitLab project: <url> · protected branches: main (MR-only, N approvals, threads resolved,
  pipeline must succeed, squash) · variables created (names only): <list>
- Runner image access: confirmed | mirrored at <registry> | UNRESOLVED — blocker: <what>
- Integration-test policy: dind | dedicated-daemon | sql-service | testcontainers
- Local verification (captured exit codes):
  - dotnet build -c Release: PASS/FAIL
  - dotnet test: PASS/FAIL
  - tsc --noEmit + eslint + vitest (src/web): PASS/FAIL
  - npx playwright test (tests/e2e): PASS/FAIL
- First GitLab pipeline: green | red (<job>) | not-run — anything but green means status BLOCKED, not complete
- Open items: <runner mirroring, approval count, deploy env>
```
