# CI Template (`.gitlab-ci.template.yml`) + Enabling CI

## Contents

- Template
- Enabling CI (a separate, approved step — not part of the scaffold)
- CI/CD variables (Settings → CI/CD → Variables)
- Runner images
- E2E database

The scaffold writes the pipeline as **`.gitlab-ci.template.yml`**. GitLab only runs
`.gitlab-ci.yml`, so nothing executes until a human enables it (see "Enabling CI"). Until then
the repo, README and setup report say "CI: template, not enabled" — never "pipeline green" or
"CI enforces".

## Template

Stages: `build` → `test` → `e2e`. Each job runs in a fresh container; the published API,
the EF Core migration bundle and the built web app are handed forward as artifacts.

Pin versions to the repo, not to floating tags:
- `DOTNET_SDK_IMAGE` tag = the exact SDK version in `global.json` (`10.0.100` → `sdk:10.0.100`).
  A floating `sdk:10.0` moves to the next feature band, which `rollForward: latestPatch` rejects.
- The Playwright image tag = the `playwright` pin in `tests/e2e-python/requirements.txt`.

```yaml
stages:
  - build
  - test
  - e2e

# Merge-request pipelines for MRs, branch pipelines otherwise — never both for the same push.
workflow:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH && $CI_OPEN_MERGE_REQUESTS
      when: never
    - if: $CI_COMMIT_BRANCH

variables:
  DOTNET_CLI_TELEMETRY_OPTOUT: "1"
  DOTNET_NOLOGO: "1"
  DOTNET_SDK_IMAGE: mcr.microsoft.com/dotnet/sdk:10.0.100   # = global.json sdk.version
  # Private GitLab feeds (nuget.config / .npmrc read these); the job token, never a stored secret.
  GITLAB_PACKAGE_USER: gitlab-ci-token
  GITLAB_PACKAGE_TOKEN: $CI_JOB_TOKEN
  GITLAB_NPM_TOKEN: $CI_JOB_TOKEN   # 404 on the design system? use a deploy token — see "Enabling CI"

dotnet_build:
  stage: build
  image: $DOTNET_SDK_IMAGE
  script:
    - dotnet tool restore
    - dotnet restore
    - dotnet build --no-restore -c Release
    - dotnet format --verify-no-changes --no-restore
    # Self-contained so the Playwright image can run them without a .NET install.
    - dotnet publish src/Api/Api.csproj -c Release -r linux-x64 --self-contained -o publish/api
    - dotnet ef migrations bundle --project src/Api/Api.csproj --configuration Release --target-runtime linux-x64 --self-contained --output publish/efbundle
  artifacts:
    paths:
      - publish/
    expire_in: 1 day

web_checks:
  stage: build
  image: node:22-bookworm
  script:
    - cd src/web
    - npm ci
    - npx tsc --noEmit
    - npm run lint
    - npm test -- --run
    - VITE_API_BASE_URL=http://127.0.0.1:5000 npm run build
  artifacts:
    paths:
      - src/web/dist/
    expire_in: 1 day

dotnet_tests:
  stage: test
  image: $DOTNET_SDK_IMAGE
  needs: []
  services:
    - name: mcr.microsoft.com/mssql/server:2022-latest
      alias: sqlserver
  variables:
    ACCEPT_EULA: "Y"
    MSSQL_SA_PASSWORD: $SA_PASSWORD   # reference to the masked CI variable, never a literal
  script:
    - export TEST_SQL_CONNECTION="Server=sqlserver,1433;User Id=sa;Password=${SA_PASSWORD};TrustServerCertificate=True"
    - for i in $(seq 1 30); do (echo > /dev/tcp/sqlserver/1433) 2>/dev/null && break; sleep 2; done
    - dotnet test -c Release   # unit + integration on SQL Server; each test database is migrated, then dropped

e2e_python:
  stage: e2e
  image: mcr.microsoft.com/playwright/python:v1.65.3-noble   # = playwright pin
  needs: [dotnet_build, web_checks]
  services:
    - name: mcr.microsoft.com/mssql/server:2022-latest
      alias: sqlserver
  variables:
    ACCEPT_EULA: "Y"
    MSSQL_SA_PASSWORD: $SA_PASSWORD   # reference to the masked CI variable, never a literal
    ASPNETCORE_ENVIRONMENT: Production
    API_CMD: ../../publish/api/Api    # relative to tests/e2e-python
    Cors__AllowedOrigins__0: http://127.0.0.1:4173
    PIP_BREAK_SYSTEM_PACKAGES: "1"    # throwaway container; image Python may be externally managed
  script:
    - export ConnectionStrings__DefaultConnection="Server=sqlserver,1433;Database=AppE2e;User Id=sa;Password=${SA_PASSWORD};TrustServerCertificate=True"
    - for i in $(seq 1 30); do (echo > /dev/tcp/sqlserver/1433) 2>/dev/null && break; sleep 2; done
    - ./publish/efbundle --connection "$ConnectionStrings__DefaultConnection"   # migrations exercised on real SQL Server
    - cd tests/e2e-python
    - python3 -m pip install -r requirements.txt
    - python3 -m pytest --junitxml=report.xml
  artifacts:
    when: always
    paths:
      - tests/e2e-python/test-results/
      - tests/e2e-python/report.xml
    reports:
      junit: tests/e2e-python/report.xml
    expire_in: 7 days
```

The self-contained API and migration bundle need ICU (SqlClient does not support
invariant-globalization mode). The Playwright image gets `libicu74` through WebKit's native
dependencies (`playwright install --with-deps` in its Dockerfile) — inferred from Playwright's
source, not inspected in the image. If the first run fails with an ICU error, add
`apt-get update && apt-get install -y libicu74` to the job.

## Enabling CI (a separate, approved step — not part of the scaffold)

Do these in order; the setup report lists the unchecked ones as open items.

- [ ] A runner is online for the project and can pull every image below (or they are mirrored
      and the `image:`/`services:` names rewritten). Air-gapped: NuGet, npm and PyPI mirrors too.
- [ ] Job token access: in each project the pipeline restores private packages from (the design
      system, any `<Org>.*` NuGet packages), **Settings → CI/CD → Job token permissions** allows
      this project — otherwise `CI_JOB_TOKEN` gets 403/404 on restore. GitLab also documents a
      404 when the job token installs npm packages whose dependencies live in another project;
      if `npm ci` still 404s, create a deploy token with `read_package_registry` on the
      design-system group and store it as `GITLAB_NPM_TOKEN` (table below).
- [ ] CI/CD variable `SA_PASSWORD` created (table below).
- [ ] With the user's approval, in a merge request: `git mv .gitlab-ci.template.yml .gitlab-ci.yml`.
      The MR pipeline must pass before merge.
- [ ] Then turn on **Pipelines must succeed** (`gitlab-setup.md`).

## CI/CD variables (Settings → CI/CD → Variables)

| Variable | Mask | Protect | Purpose |
|----------|------|---------|---------|
| `SA_PASSWORD` | Yes | **No** | SA password for the throwaway SQL Server containers (`dotnet_tests` and E2E). Protected variables are not passed to feature-branch or MR pipelines, so protecting it breaks every MR. Must meet SQL Server complexity and GitLab masking rules (≥ 8 chars, no spaces). |

| `GITLAB_NPM_TOKEN` (only if the job token 404s) | Yes | No | Deploy token, `read_package_registry`, for the design-system npm packages. A project variable overrides the YAML default (`$CI_JOB_TOKEN`). |

Registry access otherwise uses `CI_JOB_TOKEN`; no stored token is needed. Deployment credentials, when
they arrive, are masked **and** protected and scoped to their environment. Never put a real
connection string or password in the YAML, a committed config file, or a log line.

## Runner images

- `mcr.microsoft.com/dotnet/sdk:<global.json version>`
- `node:22-bookworm`
- `mcr.microsoft.com/playwright/python:v<playwright pin>-noble`
- `mcr.microsoft.com/mssql/server:2022-latest` (`dotnet_tests` and E2E)

The self-contained publish and the migration bundle also need the `linux-x64` runtime packs from
NuGet (or the internal mirror).

## Test and E2E databases

The template uses GitLab `services:` SQL Server containers, which need a Docker executor. If
the runner policy forbids service containers, point `TEST_SQL_CONNECTION` (server only, tests
create and drop their own databases, so the login needs `dbcreator`) and
`ConnectionStrings__DefaultConnection` (dedicated E2E database) at a pre-provisioned SQL Server
instead — masked variables — and record that choice in the setup report.
