---
name: dotnet-sql-react-app-scaffold
audience: team
description: >
  Scaffolds a complete new .NET 10 + SQL Server + React + TypeScript project on a self-hosted
  GitLab instance: repo layout with shared builds props and editorconfig, GitLab CI pipeline with
  .NET build/test, React type-check/lint/unit, and Playwright E2E stages, protected-branch and
  masked-CI-variable setup, and a TDD/security baseline. Use when starting a new full-stack .NET
  project with MS SQL and React on self-hosted GitLab, "set up a new project repo with CI",
  "stand up dotnet sql react gitlab", or "bootstrap a new web app with pipeline". Do NOT use for
  an existing repo (use dotnet-architecture-checklist / react-architecture-checklist), for
  GitHub Actions instead of GitLab, or for a single feature in an existing codebase
  (use dotnet-vertical-slice / react-feature-slice).
---

# .NET + SQL + React App Scaffold (Self-Hosted GitLab)

> "You can't enforce in the pipeline what you never wrote down in the repo. The first commit is
> the constitution."
> -- adapted from CI/CD practice

## Core Philosophy

A new full-stack project fails slowly when its defaults are implicit: warnings that build on one
machine, secrets in a config file, a pipeline that nobody can reproduce locally. This skill makes
the defaults **explicit and checked in** — `Directory.Build.props`, `.editorconfig`, `global.json`,
and `.gitlab-ci.yml` at the repo root — so every developer machine and every GitLab Runner enforces
the exact same rules from the first commit. GitLab-specific concerns (protected branches, masked CI
variables, runner network access to container images, SQL Server service or Testcontainers policy)
are configured deliberately, not discovered when the pipeline first fails. The scaffold produces a
repo that builds, tests, and lints in CI on both the .NET and React sides, with TDD and a security
baseline as the working method, not a later retrofit.

**Non-Negotiable Constraints:**
1. ROOT-OWNED RULES — compiler/style/tool versions live in repo-root files (`Directory.Build.props`, `.editorconfig`, `global.json`, `.nvmrc`/`packageManager`), never only on a dev machine or only in CI.
2. WARNINGS ARE ERRORS — `TreatWarningsAsErrors` + `EnforceCodeStyleInBuild` + `NuGetAudit` in `Directory.Build.props`; the pipeline also runs `dotnet format --verify-no-changes`.
3. SECRETS NEVER IN REPO — connection strings and tokens go to masked GitLab CI/CD variables (protected only when used solely on protected branches); the repo carries only `.env.example`-style templates.
4. PIPELINE MUST SUCCEED — protected branches require green pipelines and resolved threads before merge; squash on merge for a linear history.
5. VERIFY BY RUNNING — the exit gate is commands actually executed locally (dotnet build/test, tsc, lint, unit tests) with captured exit codes, never a claim. CI green on GitLab is the final gate, but local runs come first.
6. RUNNER NETWORK IS A DECISION — confirm the GitLab Runner can pull the SDK/Node/Playwright/SQL images (or that they are mirrored internally) BEFORE relying on the pipeline; document the Testcontainers/dind policy for integration tests.

The full principle set, GitLab settings checklist, discipline rules, anti-patterns, and recovery
steps live in `references/conventions.md`.

## Workflow

```
DETECT      Check dotnet and node availability (`dotnet --version`, `node -v`) and whether the
            target holds code. An empty dir, or an empty GitLab project (no commits, or only
            README/LICENSE/.gitignore), proceeds. Existing source → STOP and route to
            dotnet-architecture-checklist / react-architecture-checklist.

SCAFFOLD    Create the repo layout and root files:
              repo-root/
              ├── Directory.Build.props   (net10.0, nullable, warnings-as-errors, NuGetAudit)
              ├── .editorconfig           (C# 4-space, TS/JSON 2-space, IDE/CA rules as errors)
              ├── global.json             (SDK pin, rollForward latestPatch)
              ├── .nvmrc + packageManager pin in src/web/package.json
              ├── .gitlab-ci.yml          (build → test → e2e stages; see references/)
              ├── .gitignore              (bin/obj/node_modules/secrets patterns)
              ├── App.slnx                (solution: Api + both test projects)
              ├── src/Api/                (ASP.NET Core project)
              ├── src/web/                (React + TS app via react-app-scaffolder)
              └── tests/ (Api.UnitTests, Api.IntegrationTests, e2e Playwright)
            Full file contents: references/repo-files.md.

API+WEB     Scaffold src/Api (minimal API or controller style — ask which; default minimal API
            via minimal-api-scaffolder) with `/health` mapped and CORS origins read from
            `Cors:AllowedOrigins`, and src/web via react-app-scaffolder (Vite + strict TS +
            Vitest + RTL + ESLint jsx-a11y). Wire web → API base URL via VITE_* env template.
            Then create the solution and both xUnit test projects (one passing test each) and
            the Playwright suite with its config + smoke test (references/repo-files.md →
            "Solution and test projects", "E2E suite"). `dotnet build` must exit 0 here.

DB          Add EF Core + SqlServer provider to src/Api, an initial DbContext, and the first
            migration via ef-migration-manager; connection string from configuration
            (User Secrets locally, GitLab CI variable in pipeline) — never hardcoded.

GITLAB      Configure the GitLab project (references/gitlab-setup.md): protected branches
            (main/develop) with merge-request-only + approvals + all-threads-resolved + pipeline
            must succeed + squash; masked CI/CD variables, protected only when used solely on
            protected branches (SA_PASSWORD stays unprotected so MR pipelines get it); runner
            image-pull/network check and mirror plan; document the integration-test Docker
            policy (dind vs dedicated daemon vs SQL service).

CI          Land .gitlab-ci.yml (references/gitlab-ci.md): workflow:rules (MR pipelines, no
            duplicate branch pipelines), dotnet_build (restore, build Release, dotnet format
            --verify-no-changes, self-contained API publish artifact), react_checks (npm ci,
            tsc --noEmit, lint, vitest run), dotnet_unit_tests, dotnet_integration_tests (SQL
            Server service or Testcontainers per runner policy), playwright_e2e (starts API +
            web preview against SQL Server) with report artifacts.

VERIFY      Run locally and capture exit codes: dotnet build -c Release · dotnet test ·
            npm ci && npx tsc --noEmit && npm run lint && npm test -- --run (in src/web) ·
            npx playwright test (in tests/e2e). Non-zero → fix and re-run.
            Then ASK the user before any push. With approval, push the initial commit (main is
            still unprotected in an empty project) or, once protection is on, a feature branch
            + merge request — never a direct push to a protected branch. Watch the pipeline;
            red → fix, push, re-run until green.

REPORT      Produce the setup report (references/conventions.md → "Setup Report"): layout created,
            GitLab settings applied, CI variables to add (names only), commands run + results,
            open items (runner mirroring, approvals count).
```

**Exit criteria:** repo layout + root config files created; API + web + tests scaffolded; local
build/test/typecheck/lint/E2E all pass with captured exit codes; GitLab project configured per
`references/gitlab-setup.md`; `.gitlab-ci.yml` landed and the first pipeline **green**; setup
report emitted. A red or not-run pipeline (push not approved, runner can't pull images) is not
done: set `phase: BLOCKED`, record the blocker in `next_action` and the report — never `COMPLETE`.

## State Block

```
<dotnet-sql-react-scaffold-state>
phase: DETECT | SCAFFOLD | API+WEB | DB | GITLAB | CI | VERIFY | REPORT | BLOCKED | COMPLETE  # COMPLETE requires first_pipeline: green
project_name: [name]
target_dir: [path]
existing_repo_detected: true | false
api_style: minimal-api | controller-based
db_provider: sqlserver | other
web_scaffolded: true | false
gitlab_project_url: [url]
protected_branches_configured: true | false
ci_variables_documented: true | false   # names only, never values
runner_image_access: confirmed | mirrored | unresolved
integration_test_policy: dind | dedicated-daemon | sql-service | testcontainers
local_build: pass | fail | not-run
local_tests: pass | fail | not-run
local_web_checks: pass | fail | not-run
local_e2e: pass | fail | not-run
push_approved: true | false
first_pipeline: green | red | not-run
last_action: [description]
next_action: [description]
</dotnet-sql-react-scaffold-state>
```

## Output Template

- **Root files (`Directory.Build.props`, `.editorconfig`, `global.json`, `.gitignore`, repo tree)** — `references/repo-files.md`.
- **`.gitlab-ci.yml` full pipeline + variable list + runner/network notes** — `references/gitlab-ci.md`.
- **GitLab project settings checklist (branches, approvals, CI/CD variables, runner policy)** — `references/gitlab-setup.md`.
- **Depth: principles, anti-patterns, discipline rules, error recovery, setup report template** — `references/conventions.md`.

## Integration with Other Skills

| Skill | Relationship |
|-------|-------------|
| `react-app-scaffolder` | Scaffolds `src/web` (Vite + React + strict TS + Vitest + ESLint) inside this layout. |
| `minimal-api-scaffolder` / `dotnet-controller-api-scaffolder` | Scaffolds `src/Api` endpoints, matching the API style chosen in DETECT. |
| `dotnet-vertical-slice` | Use when the team chooses CQRS/vertical-slice for the API instead of minimal/controller style. |
| `ef-migration-manager` | Creates and reviews the EF Core + SQL Server migrations for the DB phase. |
| `tdd-loop` | The inner loop for all domain logic once the skeleton is up. |
| `test-scaffold` | .NET test conventions for the unit/integration test projects. |
| `dotnet-security-review` / `react-security-review` | Run after the security baseline lands to verify it. |
| `security-review-federal` | Overlay if the project is federal/CUI (runner network and data handling change). |
| `fitness-functions` | Wire architecture rules (e.g. layering) as CI gates on the GitLab pipeline. |
| `qraspi-skeleton` | If this project is a brand-new system being designed first, run QRASPI and let its Skeleton phase produce this layout from ADRs. |
| `dotnet-architecture-checklist` / `react-architecture-checklist` | Grade the finished scaffold — or an existing repo, instead of this skill. |
