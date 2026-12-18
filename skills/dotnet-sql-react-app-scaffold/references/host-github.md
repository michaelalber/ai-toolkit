# Host: GitHub (github.com)

## Contents

- DETECT answers
- Private feeds (values for `nuget.config` and `.npmrc`)
- CI template (`ci/github-ci.template.yml`)
- Enabling CI (a separate, approved step — not part of the scaffold)
- Secrets (Settings → Secrets and variables → Actions)
- Test and E2E databases
- Repository settings (rulesets)
- Error recovery (GitHub-specific)

Everything GitHub-specific for `dotnet-sql-react-app-scaffold`. The shared files
(`repo-files.md`, `conventions.md`) use host-neutral names; this file fills them in. Sources:
docs.github.com (GitHub Packages NuGet and npm registries, package access control, service
containers, workflows, rulesets), checked 2026-12-18. GitHub Enterprise Server uses different
registry hostnames: take them from that server's docs.

## DETECT answers

Ask for: the owner (user or organization) that publishes the `<Org>.*` NuGet packages and the
design-system npm packages, and the design system's repository. GitHub Packages only supports
scoped npm packages, and the scope is the owner (`@<owner>/<package>`).

## Private feeds (values for `nuget.config` and `.npmrc`)

| Placeholder in `repo-files.md` | GitHub value |
|---|---|
| `<org-nuget-feed>` | `https://nuget.pkg.github.com/<owner>/index.json` |
| `<org-npm-registry>` | `https://npm.pkg.github.com` |
| `<org-npm-registry-host-path>` | `//npm.pkg.github.com/` |
| `<design-system-scope>` | `<owner>` |

Locally: `ORG_PACKAGE_USER` = your GitHub username; `ORG_PACKAGE_TOKEN` and `ORG_NPM_TOKEN` = a
personal access token (classic) with `read:packages`. GitHub Packages only supports classic
tokens for these registries. Keep the token in your shell profile, never in the repo.

## CI template (`ci/github-ci.template.yml`)

GitHub runs only workflow files in `.github/workflows/`, so the template at
`ci/github-ci.template.yml` does nothing until a human enables it (see "Enabling CI"). Until then
the repo, README and setup report say "CI: template, not enabled".

Same jobs as every host: build + format, web checks, .NET tests on SQL Server, Python E2E.
`dotnet_tests` runs on the runner, so it reaches its SQL Server service at `localhost` through a
mapped port; `e2e_python` runs in the Playwright container, so it reaches its service by label
(`sqlserver`). Action versions are the current majors at time of writing; bump them when
Dependabot or the action's README says so.

```yaml
name: ci

on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read
  packages: read      # GITHUB_TOKEN reads the org feeds

env:
  DOTNET_CLI_TELEMETRY_OPTOUT: "1"
  DOTNET_NOLOGO: "1"
  # Private feeds (nuget.config / .npmrc read these); the workflow token, never a stored PAT.
  ORG_PACKAGE_USER: ${{ github.actor }}
  ORG_PACKAGE_TOKEN: ${{ secrets.GITHUB_TOKEN }}
  ORG_NPM_TOKEN: ${{ secrets.GITHUB_TOKEN }}

jobs:
  dotnet_build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-dotnet@v6
        with:
          global-json-file: global.json
      - run: dotnet tool restore
      - run: dotnet restore
      - run: dotnet build --no-restore -c Release
      - run: dotnet format --verify-no-changes --no-restore
      # Self-contained so the Playwright container can run them without a .NET install.
      - run: dotnet publish src/Api/Api.csproj -c Release -r linux-x64 --self-contained -o publish/api
      - run: dotnet ef migrations bundle --project src/Api/Api.csproj --configuration Release --target-runtime linux-x64 --self-contained --output publish/efbundle
      - uses: actions/upload-artifact@v7
        with:
          name: publish
          path: publish/
          retention-days: 1

  web_checks:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: src/web
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version-file: .nvmrc
      - run: npm ci
      - run: npx tsc --noEmit
      - run: npm run lint
      - run: npm test -- --run
      - run: npm run build
        env:
          VITE_API_BASE_URL: http://127.0.0.1:5000
      - uses: actions/upload-artifact@v7
        with:
          name: web-dist
          path: src/web/dist/
          retention-days: 1

  dotnet_tests:
    runs-on: ubuntu-latest
    services:
      sqlserver:
        image: mcr.microsoft.com/mssql/server:2022-latest
        env:
          ACCEPT_EULA: "Y"
          MSSQL_SA_PASSWORD: ${{ secrets.SA_PASSWORD }}
        ports:
          - 1433:1433
    env:
      TEST_SQL_CONNECTION: Server=localhost,1433;User Id=sa;Password=${{ secrets.SA_PASSWORD }};TrustServerCertificate=True
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-dotnet@v6
        with:
          global-json-file: global.json
      - run: for i in $(seq 1 30); do (echo > /dev/tcp/localhost/1433) 2>/dev/null && break; sleep 2; done
        shell: bash
      - run: dotnet test -c Release   # unit + integration on SQL Server; each test database is migrated, then dropped

  e2e_python:
    runs-on: ubuntu-latest
    needs: [dotnet_build, web_checks]
    container: mcr.microsoft.com/playwright/python:v1.65.3-noble   # = playwright pin
    services:
      sqlserver:
        image: mcr.microsoft.com/mssql/server:2022-latest
        env:
          ACCEPT_EULA: "Y"
          MSSQL_SA_PASSWORD: ${{ secrets.SA_PASSWORD }}
    env:
      ASPNETCORE_ENVIRONMENT: Production
      API_CMD: ../../publish/api/Api    # relative to tests/e2e-python
      Cors__AllowedOrigins__0: http://127.0.0.1:4173
      PIP_BREAK_SYSTEM_PACKAGES: "1"    # throwaway container; image Python may be externally managed
      ConnectionStrings__DefaultConnection: Server=sqlserver,1433;Database=AppE2e;User Id=sa;Password=${{ secrets.SA_PASSWORD }};TrustServerCertificate=True
    defaults:
      run:
        shell: bash
    steps:
      - uses: actions/checkout@v7
      - uses: actions/download-artifact@v8
        with:
          name: publish
          path: publish/
      - uses: actions/download-artifact@v8
        with:
          name: web-dist
          path: src/web/dist/
      - run: chmod +x publish/api/Api publish/efbundle   # artifacts do not keep the executable bit
      - run: for i in $(seq 1 30); do (echo > /dev/tcp/sqlserver/1433) 2>/dev/null && break; sleep 2; done
      - run: ./publish/efbundle --connection "$ConnectionStrings__DefaultConnection"   # migrations exercised on real SQL Server
      - run: python3 -m pip install -r requirements.txt
        working-directory: tests/e2e-python
      - run: python3 -m pytest --junitxml=report.xml
        working-directory: tests/e2e-python
      - if: always()
        uses: actions/upload-artifact@v7
        with:
          name: e2e-results
          path: |
            tests/e2e-python/test-results/
            tests/e2e-python/report.xml
          retention-days: 7
```

The ICU note in `host-gitlab.md` → "CI template" applies to the Playwright container here too.

## Enabling CI (a separate, approved step — not part of the scaffold)

Do these in order; the setup report lists the unchecked ones as open items.

- [ ] Package access: `GITHUB_TOKEN` can only read packages from other repositories that grant
      it access. In each package the pipeline restores (the design system, any `<Org>.*` NuGet
      package): **Package settings → Manage Actions access → Add repository**, role Read. If that
      is not possible, store a classic PAT with `read:packages` as a secret and point
      `ORG_PACKAGE_TOKEN` / `ORG_NPM_TOKEN` at it.
- [ ] Secret `SA_PASSWORD` created (table below).
- [ ] Self-hosted or air-gapped runners: they can pull every image, and NuGet, npm and PyPI
      mirrors are configured.
- [ ] With the user's approval, in a pull request: `git mv ci/github-ci.template.yml .github/workflows/ci.yml`.
      The PR run must pass before merge.
- [ ] Then add the CI jobs as required status checks (Repository settings below).

## Secrets (Settings → Secrets and variables → Actions)

| Secret | Purpose |
|--------|---------|
| `SA_PASSWORD` | SA password for the throwaway SQL Server service containers. Must meet SQL Server complexity rules. |

Pull requests from forks do not receive repository secrets, so on a public repository the SQL
Server jobs fail for fork PRs; run them for branches in the repository, or have a maintainer
re-run fork PRs. Registry access otherwise uses `GITHUB_TOKEN`; no stored token is needed. Never
put a real connection string or password in the YAML, a committed config file, or a log line.

## Test and E2E databases

The template uses service containers, which need Linux runners (GitHub-hosted `ubuntu-latest`
works). If service containers are not allowed, point `TEST_SQL_CONNECTION` (server only; tests
create and drop their own databases, so the login needs `dbcreator`) and
`ConnectionStrings__DefaultConnection` (dedicated E2E database) at a pre-provisioned SQL Server
instead — as secrets — and record that choice in the setup report.

## Repository settings (rulesets)

**Settings → Rules → Rulesets → New branch ruleset**, target `main`:

- [ ] **Require a pull request before merging**, with the team's minimum number of approving
      reviews (e.g. 1–2) and "require conversation resolution before merging" on
- [ ] **Block force pushes** (on by default in a ruleset)
- [ ] **Require status checks to pass:** leave OFF while CI is a template. Add the CI jobs as the
      last step of "Enabling CI", once a PR run has passed
- [ ] Merge options (**Settings → General → Pull Requests**): allow squash merging only, for a
      linear history; automatically delete head branches: ON (optional)

Classic branch protection rules work too: "Require pull request reviews before merging",
"Require conversation resolution before merging", "Require status checks before merging"; force
pushes are blocked by default. <!-- VERIFY: which ruleset and approval features a private repository on GitHub Free gets; the docs read did not say -->

Create the ruleset after the initial commit is pushed.

## Error recovery (GitHub-specific)

| Scenario | Recovery |
|----------|----------|
| `dotnet restore` 401/403 on `nuget.pkg.github.com` | `ORG_PACKAGE_USER`/`ORG_PACKAGE_TOKEN` unset, or the PAT is fine-grained or lacks `read:packages`; in CI, the package has not granted this repository Actions access |
| `npm ci` 401/404 on `@<owner>/*` | `ORG_NPM_TOKEN` unset; `.npmrc` scope is not the owner; in CI, the package's "Manage Actions access" does not list this repository |
| E2E: `Permission denied` running `publish/api/Api` | The `chmod +x` step is missing after `download-artifact` |
