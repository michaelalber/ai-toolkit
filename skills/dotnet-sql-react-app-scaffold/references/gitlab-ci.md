# `.gitlab-ci.yml` + CI Variables + Runner Notes

## Pipeline

Stages: `build` → `test` → `e2e`. Every job runs in a fresh container, so each .NET job restores
for itself; only the published API is handed forward (as an artifact) to the E2E job.

Pin two versions to the repo, not to a floating tag:
- `DOTNET_SDK_IMAGE` tag = the exact SDK version in `global.json` (`10.0.100` → `sdk:10.0.100`).
  A floating `sdk:10.0` moves to the next feature band (10.0.2xx), which `rollForward:
  latestPatch` will not accept. Bump both together.
- The Playwright image tag = the exact `@playwright/test` version in `tests/e2e/package.json`.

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

# SQL Server for jobs that need a database. SA_PASSWORD is a masked, NOT protected,
# variable so feature-branch and MR pipelines receive it.
.sqlserver:
  services:
    - name: mcr.microsoft.com/mssql/server:2022-latest
      alias: sqlserver
  variables:
    ACCEPT_EULA: "Y"
    MSSQL_SA_PASSWORD: $SA_PASSWORD   # reference to the masked CI variable, never a literal
  before_script:
    # Exported in the script (not a YAML/project variable) so it always points at this job's service.
    - export ConnectionStrings__DefaultConnection="Server=sqlserver,1433;Database=AppCi;User Id=sa;Password=${SA_PASSWORD};TrustServerCertificate=True"
    - for i in $(seq 1 30); do (echo > /dev/tcp/sqlserver/1433) 2>/dev/null && break; sleep 2; done

dotnet_build:
  stage: build
  image: $DOTNET_SDK_IMAGE
  script:
    - dotnet restore
    - dotnet build --no-restore -c Release
    - dotnet format --verify-no-changes --no-restore
    # Self-contained so the Playwright image can run it without a .NET install.
    - dotnet publish src/Api/Api.csproj -c Release -r linux-x64 --self-contained -o publish/api
  artifacts:
    paths:
      - publish/api/
    expire_in: 1 day

react_checks:
  stage: build
  image: node:22-bookworm
  script:
    - cd src/web
    - npm ci
    - npx tsc --noEmit
    - npm run lint
    - npm test -- --run

dotnet_unit_tests:
  stage: test
  image: $DOTNET_SDK_IMAGE
  needs: []
  script:
    - dotnet test tests/Api.UnitTests/Api.UnitTests.csproj -c Release

# Adjust to the runner's Docker policy — see "Integration-test policy" below
dotnet_integration_tests:
  extends: .sqlserver
  stage: test
  image: $DOTNET_SDK_IMAGE
  needs: []
  script:
    - dotnet test tests/Api.IntegrationTests/Api.IntegrationTests.csproj -c Release

playwright_e2e:
  extends: .sqlserver
  stage: e2e
  image: mcr.microsoft.com/playwright:v1.50.0-noble   # = @playwright/test version
  needs: [dotnet_build]
  variables:
    CI: "true"
    API_CMD: ../../publish/api/Api
    Cors__AllowedOrigins__0: http://127.0.0.1:4173
  script:
    - (cd src/web && npm ci && VITE_API_BASE_URL=http://127.0.0.1:5000 npm run build)
    - cd tests/e2e
    - npm ci
    - npx playwright test   # playwright.config.ts starts the API + web preview (references/repo-files.md)
  artifacts:
    when: always
    paths:
      - tests/e2e/playwright-report/
      - tests/e2e/test-results/
    expire_in: 7 days
```

`.sqlserver` sets job-level `variables:`; a job that `extends` it and adds its own `variables:`
gets both maps merged. `# VERIFY:` the Playwright image ships `libicu` (the self-contained API
needs it; SqlClient does not support invariant-globalization mode) — if not, add
`apt-get install -y libicu74` to the job.

## CI/CD variables to create (GitLab: Settings → CI/CD → Variables)

Turn **Mask variable** on for every secret. Turn **Protect variable** on **only** for variables
used solely by jobs on protected branches (e.g. deploy credentials): protected variables are
not passed to pipelines on unprotected feature branches or their merge requests, so a protected
`SA_PASSWORD` leaves the SQL Server service without a password and every MR pipeline goes red.

| Variable | Protect? | Purpose |
|----------|----------|---------|
| `SA_PASSWORD` | No | SQL Server SA password for the throwaway CI service container. Must meet SQL Server complexity and GitLab masking rules (≥ 8 chars, no spaces). |
| Deployed-environment connection strings | Yes, scoped to the environment | App connection string for deployed environments — never used by test jobs |
| Registry tokens (e.g. internal mirror pull secrets) | As needed | Runner/pipeline image pulls, if not handled by runner config |

Do not define `ConnectionStrings__DefaultConnection` as a project variable: project variables
override job-level YAML, and the test jobs export their own pointing at the `sqlserver` service.
Never put a real connection string or password in the YAML, a committed config file, or a log line.

## Runner network / image access

On a self-hosted (possibly air-gapped) GitLab instance, the runner must reach — or have mirrored —
these images. Verify before first pipeline; if the instance is behind a firewall, push them to the
internal container registry and rewrite the `image:`/`services:` names:

- `mcr.microsoft.com/dotnet/sdk:<global.json version>`
- `node:22-bookworm`
- `mcr.microsoft.com/playwright:v1.50.0-noble` (match your Playwright version)
- `mcr.microsoft.com/mssql/server:2022-latest` (integration + E2E tests)

The self-contained publish also needs the `linux-x64` runtime packs from NuGet (or the internal
NuGet mirror).

## Integration-test policy (pick one, document it)

| Policy | How | When |
|--------|-----|------|
| GitLab `services:` SQL container (shown above) | Works on runners with a shared Docker executor | Default for simple setups |
| Testcontainers with `docker:dind` | Requires privileged dind — a deliberate security decision | When tests need per-test DBs |
| Testcontainers against a dedicated/isolated Docker daemon | Runner configured with a separate daemon | Air-gapped / hardened runners |
| Pre-provisioned SQL Server service on the network | Connection string via CI variable | Enterprise networks with a managed SQL instance |

The scaffold ships the `services:` variant; switch and document if the runner policy requires it.
