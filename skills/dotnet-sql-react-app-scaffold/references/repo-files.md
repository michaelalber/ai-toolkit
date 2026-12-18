# Repo Files — Standard Stack, Root Config, Tests, E2E

## Contents

- Standard stack
- Repo layout
- `Directory.Build.props`
- `.editorconfig`
- `global.json`
- `.nvmrc` + package manager pin
- Private registries (consume only)
- `.gitignore` (additions beyond the SDK defaults)
- `.env.example` (web)
- API packages
- Web packages
- Solution and test projects
- E2E suite (`tests/e2e-python/`)

Full contents for what the scaffold creates. Pin versions to the current stable at scaffold time;
never leave a placeholder version in a committed file. `<org>`, `<Org>`, `<gitlab-host>` and the
ids are placeholders — fill them in from the answers collected in DETECT.

## Standard stack

| Tier | Stack |
|------|-------|
| API | C# 13 / .NET 10, ASP.NET Core Web API, EF Core 10 (SQL Server), FreeMediator, FluentValidation, Mapster, Serilog; Elsa 3 for workflows — add it with the first workflow, not in the skeleton |
| .NET tests | xUnit + Shouldly + Moq; SQL Server for unit and integration tests (LocalDB or `TEST_SQL_CONNECTION`), never EF Core InMemory |
| Web | React 18+ / TypeScript, Vite, React Aria, TanStack Table, RTK Query, Tailwind v4 + the org design system (`@<design-system-scope>/*`) |
| Web tests | Vitest + React Testing Library |
| E2E | Playwright for **Python** (`pytest` + `pytest-playwright`) in `tests/e2e-python/` |
| Packages | GitLab Package Registry — NuGet and npm (`@<org>/<domain>-react`); this scaffold consumes them, it does not publish |

## Repo layout

```text
repo-root/
├── Directory.Build.props
├── .editorconfig
├── global.json
├── .nvmrc
├── .gitignore
├── nuget.config                 # nuget.org + GitLab feed, scoped by packageSourceMapping
├── .config/dotnet-tools.json    # dotnet-ef pinned as a local tool
├── .gitlab-ci.template.yml      # NOT enabled — see gitlab-ci.md → "Enabling CI"
├── App.slnx
├── src/
│   ├── Api/                     # ASP.NET Core Web API (Api.csproj)
│   └── web/                     # React + TS (Vite); .npmrc, .env.example
└── tests/
    ├── Api.UnitTests/
    ├── Api.IntegrationTests/
    └── e2e-python/              # requirements.txt, pytest.ini, conftest.py, tests/
```

## `Directory.Build.props`

```xml
<Project>
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>

    <!-- Fail builds on any compiler or analyzer warning -->
    <TreatWarningsAsErrors>true</TreatWarningsAsErrors>
    <AnalysisLevel>latest</AnalysisLevel>
    <AnalysisMode>Recommended</AnalysisMode>
    <EnforceCodeStyleInBuild>true</EnforceCodeStyleInBuild>

    <!-- Surface vulnerable NuGet packages as warnings -> promoted to errors -->
    <NuGetAudit>true</NuGetAudit>
    <NuGetAuditMode>all</NuGetAuditMode>
    <NuGetAuditLevel>high</NuGetAuditLevel>
  </PropertyGroup>
</Project>
```

## `.editorconfig`

```ini
root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
indent_style = space
indent_size = 2

[*.cs]
indent_size = 4
dotnet_style_qualification_for_field = false: warning
dotnet_style_qualification_for_property = false: warning
dotnet_style_qualification_for_method = false: warning
csharp_prefer_braces = true: error
csharp_style_var_when_type_is_apparent = true: suggestion
csharp_style_var_for_built_in_types = true: suggestion
csharp_style_var_elsewhere = true: suggestion

# Treat key IDE/CA code-quality diagnostics as errors
dotnet_diagnostic.IDE0005.severity = error   # Unnecessary usings
dotnet_diagnostic.CA1062.severity = error   # Validate public method arguments

[*.py]
indent_size = 4

[*.{ts,tsx,js,jsx,json,yml,yaml}]
indent_size = 2
```

## `global.json`

```json
{
  "sdk": {
    "version": "10.0.100",
    "rollForward": "latestPatch"
  }
}
```

`latestPatch` accepts only the pinned feature band (10.0.1xx here); a machine with only 10.0.2xx
fails. The CI template pins its image tag to this exact version (`DOTNET_SDK_IMAGE` in
`gitlab-ci.md`) — bump both in the same commit.

## `.nvmrc` + package manager pin

- `.nvmrc` at repo root: the Node LTS major (e.g. `22`).
- `src/web/package.json` gets a `"packageManager"` field with an exact version — the output of
  `npm -v` (e.g. `"npm@10.9.2"`); ranges like `npm@10.x` are invalid there. Commit
  `package-lock.json`; installs use `npm ci`.

## Private registries (consume only)

`nuget.config` (repo root). Package source mapping sends `<Org>.*` packages only to GitLab and
everything else only to nuget.org — no dependency confusion between feeds. On an air-gapped
network, replace the nuget.org URL with the internal mirror.

```xml
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <packageSources>
    <clear />
    <add key="nuget.org" value="https://api.nuget.org/v3/index.json" />
    <add key="gitlab" value="https://<gitlab-host>/api/v4/groups/<group-id>/-/packages/nuget/index.json" />
  </packageSources>
  <packageSourceMapping>
    <packageSource key="nuget.org">
      <package pattern="*" />
    </packageSource>
    <packageSource key="gitlab">
      <package pattern="<Org>.*" />
    </packageSource>
  </packageSourceMapping>
  <packageSourceCredentials>
    <gitlab>
      <add key="Username" value="%GITLAB_PACKAGE_USER%" />
      <add key="ClearTextPassword" value="%GITLAB_PACKAGE_TOKEN%" />
    </gitlab>
  </packageSourceCredentials>
</configuration>
```

`src/web/.npmrc` — the design-system scope resolves from GitLab; everything else from the
default registry:

```ini
@<design-system-scope>:registry=https://<gitlab-host>/api/v4/projects/<design-system-project-id>/packages/npm/
//<gitlab-host>/api/v4/projects/<design-system-project-id>/packages/npm/:_authToken=${GITLAB_NPM_TOKEN}
```

Both files hold only `%VAR%` / `${VAR}` references. Locally, set `GITLAB_PACKAGE_USER` to your
username and `GITLAB_PACKAGE_TOKEN` / `GITLAB_NPM_TOKEN` to a personal access token with
`read_api` scope (in your shell profile, never in a file in the repo). In CI the job token is
used instead (`gitlab-ci.md`). If several org projects in one group publish npm packages, the
group-level endpoint (`/api/v4/groups/<group-id>/-/packages/npm/`) replaces the project-level
one in both lines; GitLab documents both for installs.

## `.gitignore` (additions beyond the SDK defaults)

```gitignore
# Never commit secrets or local env
.env
.env.*
!.env.example
appsettings.*.json.User
*.pfx

# Build output
bin/
obj/
node_modules/
dist/
publish/

# Python E2E
.venv/
__pycache__/
.pytest_cache/
test-results/
```

## `.env.example` (web)

Templates only — no real values:

```text
# src/web/.env.example
VITE_API_BASE_URL=https://localhost:5001
```

Connection strings live in **User Secrets** locally (`dotnet user-secrets`) — never in
`appsettings.json` or any committed file.

## API packages

```bash
dotnet add src/Api package Microsoft.EntityFrameworkCore.SqlServer
dotnet add src/Api package Microsoft.EntityFrameworkCore.Design
dotnet add src/Api package Serilog.AspNetCore
dotnet new tool-manifest && dotnet tool install dotnet-ef   # pinned in .config/dotnet-tools.json
```

FreeMediator, FluentValidation and Mapster arrive with `feature-slice`. Serilog reads its
sinks and levels from the `Serilog` section of `appsettings.json`; never log connection strings,
tokens or PII. Program reads the connection string **inside** the `AddDbContext` lambda, so the
integration-test factory can replace the provider before any connection string is needed.

## Web packages

```bash
cd src/web
npm install react-aria-components @tanstack/react-table @reduxjs/toolkit react-redux
npm install -D tailwindcss @tailwindcss/vite
npm install @<design-system-scope>/<package>      # needs .npmrc + GITLAB_NPM_TOKEN
```

Tailwind v4: add `tailwindcss()` from `@tailwindcss/vite` to `vite.config.ts` plugins and
`@import "tailwindcss";` to the root CSS; then follow the design system's README for its own CSS
or theme import. RTK Query: one `createApi` with
`fetchBaseQuery({ baseUrl: import.meta.env.VITE_API_BASE_URL })`, registered in the store.

## Solution and test projects

Run from the repo root after `src/Api` exists. `dotnet new sln` writes `.slnx` on the .NET 10 SDK.

```bash
dotnet new sln -n App
dotnet new xunit -o tests/Api.UnitTests -n Api.UnitTests
dotnet new xunit -o tests/Api.IntegrationTests -n Api.IntegrationTests
for p in tests/Api.UnitTests tests/Api.IntegrationTests; do
  dotnet add "$p" reference src/Api/Api.csproj
  dotnet add "$p" package Shouldly
  dotnet add "$p" package Moq                       # never 4.20.0 (shipped SponsorLink)
done
dotnet add tests/Api.IntegrationTests package Microsoft.AspNetCore.Mvc.Testing
dotnet sln App.slnx add src/Api/Api.csproj tests/Api.UnitTests/Api.UnitTests.csproj tests/Api.IntegrationTests/Api.IntegrationTests.csproj
dotnet restore && dotnet build -c Release   # must exit 0 before moving on
```

Each test project gets at least one passing test so `dotnet test` proves the wiring (Shouldly +
Moq; conventions in `tdd-loop/references/green-dotnet-idioms.md`). Tests run against SQL Server,
the production database — never the EF Core InMemory provider. `TEST_SQL_CONNECTION` names the
server (no database); without it the factory uses LocalDB, which exists only on Windows. Each
factory gets its own database, migrated on creation and deleted on dispose. Adding a second
`AddDbContext` does not remove the first, so the factory removes every registration that is
generic over the context first:

```csharp
public sealed class ApiFactory : WebApplicationFactory<Program>
{
    // LocalDB by default (integrated security, no secret in code); CI sets TEST_SQL_CONNECTION.
    private static readonly string Server =
        Environment.GetEnvironmentVariable("TEST_SQL_CONNECTION")
        ?? @"Server=(localdb)\MSSQLLocalDB;Integrated Security=True;TrustServerCertificate=True";

    private readonly string _connectionString = new SqlConnectionStringBuilder(Server)
    {
        InitialCatalog = $"AppTests_{Guid.NewGuid():N}",
    }.ConnectionString;

    public ApiFactory()
    {
        using var db = CreateContext();
        db.Database.Migrate();   // the real migrations
    }

    private AppDbContext CreateContext() =>
        new(new DbContextOptionsBuilder<AppDbContext>().UseSqlServer(_connectionString).Options);

    protected override void ConfigureWebHost(IWebHostBuilder builder) =>
        builder.ConfigureTestServices(services =>
        {
            var existing = services
                .Where(d => d.ServiceType == typeof(AppDbContext)
                    || d.ServiceType.GenericTypeArguments.Contains(typeof(AppDbContext)))
                .ToList();
            foreach (var descriptor in existing)
            {
                services.Remove(descriptor);
            }

            services.AddDbContext<AppDbContext>(o => o.UseSqlServer(_connectionString));
        });

    protected override void Dispose(bool disposing)
    {
        if (disposing)
        {
            using var db = CreateContext();
            db.Database.EnsureDeleted();   // idempotent
        }
        base.Dispose(disposing);
    }
}

public sealed class HealthTests(ApiFactory factory) : IClassFixture<ApiFactory>
{
    [Fact]
    public async Task HealthReturnsOk()
    {
        using var client = factory.CreateClient();

        var response = await client.GetAsync(new Uri("/health", UriKind.Relative));

        response.IsSuccessStatusCode.ShouldBeTrue();
    }
}
```

`WebApplicationFactory<Program>` needs a public `Program`: add `public partial class Program;` to
`Program.cs` if the compiler reports it inaccessible. Unit tests that touch `AppDbContext` use the
same server: one shared migrated database, each test class in a never-committed transaction
(`feature-slice/references/dotnet-testing.md` → Test Database).

## E2E suite (`tests/e2e-python/`)

`requirements.txt` — exact pins; `playwright` must equal the Playwright image tag in the CI
template. pytest must stay ≥ 9.0.3 (CVE-2025-71176), which needs pytest-playwright ≥ 0.10.0;
its `base-url` extra provides the `base_url` fixture `conftest.py` overrides. Python ≥ 3.10.

```text
pytest==9.2.0
pytest-playwright[base-url]==0.10.0
playwright==1.65.3
```

```bash
cd tests/e2e-python
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
playwright install chromium            # local only; the CI image ships its browsers
```

`pytest.ini`:

```ini
[pytest]
testpaths = tests
addopts = --browser chromium --tracing retain-on-failure --output test-results
```

`conftest.py` — starts the API and serves the built web app unless `E2E_BASE_URL` points at a
running environment. Overriding pytest-base-url's `base_url` fixture makes `page.goto("/")`
resolve against the started app.

```python
import os
import shlex
import shutil
import signal
import subprocess
import sys
import time
import urllib.request
from collections.abc import Iterator
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
API_URL = os.environ.get("E2E_API_URL", "http://127.0.0.1:5000")
WEB_URL = "http://127.0.0.1:4173"


def _wait(url: str, timeout: float = 120) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2):
                return
        except OSError:
            time.sleep(1)
    raise RuntimeError(f"{url} not reachable after {timeout:.0f}s")


def _start(cmd: list[str], env: dict[str, str] | None = None) -> subprocess.Popen[bytes]:
    # New process group so `dotnet run` and its child API process stop together.
    return subprocess.Popen(cmd, env=env, start_new_session=os.name == "posix")


def _stop(proc: subprocess.Popen[bytes]) -> None:
    if os.name == "posix":
        os.killpg(proc.pid, signal.SIGTERM)
    else:
        proc.terminate()
    proc.wait(timeout=30)


@pytest.fixture(scope="session")
def api_url() -> str:
    return API_URL


@pytest.fixture(scope="session")
def base_url() -> Iterator[str]:
    external = os.environ.get("E2E_BASE_URL")
    if external:
        yield external
        return

    api_cmd = os.environ.get("API_CMD")
    api = shlex.split(api_cmd) if api_cmd else [
        shutil.which("dotnet") or "dotnet", "run", "--no-launch-profile",
        "--project", str(ROOT / "src/Api/Api.csproj"),
    ]
    api_env = {**os.environ, "ASPNETCORE_URLS": API_URL}
    api_env.setdefault("ASPNETCORE_ENVIRONMENT", "Development")  # loads User Secrets locally
    # shortcut: static server has no SPA fallback, so deep links 404; use `vite preview` when tests need them.
    web = [sys.executable, "-m", "http.server", "4173", "--bind", "127.0.0.1",
           "--directory", str(ROOT / "src/web/dist")]

    procs = [_start(api, api_env), _start(web)]
    try:
        _wait(f"{API_URL}/health")
        _wait(WEB_URL)
        yield WEB_URL
    finally:
        for proc in procs:
            _stop(proc)
```

`tests/test_smoke.py` — the walking-skeleton check that both tiers are up:

```python
from playwright.sync_api import Page, Playwright, expect


def test_web_app_renders(page: Page) -> None:
    page.goto("/")
    expect(page.locator("#root")).not_to_be_empty()


def test_api_is_healthy(playwright: Playwright, api_url: str) -> None:
    request = playwright.request.new_context()
    try:
        assert request.get(f"{api_url}/health").ok
    finally:
        request.dispose()
```

Local run: build the web app (`npm run build` in `src/web` with `VITE_API_BASE_URL` set to
`http://127.0.0.1:5000`), apply migrations to a local SQL Server (`dotnet ef database update
--project src/Api`), then `pytest` in `tests/e2e-python`. The API must map `/health`
(`app.MapHealthChecks("/health")`) and allow `http://127.0.0.1:4173` through
`Cors:AllowedOrigins`.
