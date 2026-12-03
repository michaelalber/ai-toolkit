# Root Files — .NET + SQL + React Repo Layout

Full contents for the repo-root files the scaffold creates. Adjust versions to the current
stable; never leave a placeholder version in a committed file.

## Repo layout

```text
repo-root/
├── Directory.Build.props
├── .editorconfig
├── global.json
├── .nvmrc
├── .gitignore
├── .gitlab-ci.yml
├── App.slnx                     # solution — root `dotnet restore/build/format` target it
├── src/
│   ├── Api/                     # ASP.NET Core project (Api.csproj)
│   └── web/                     # React + TypeScript app (Vite); .env.example here
└── tests/
    ├── Api.UnitTests/
    ├── Api.IntegrationTests/
    └── e2e/                     # Playwright suite: package.json, playwright.config.ts, tests/
```

## Solution and test projects

Run from the repo root after `src/Api` exists. `dotnet new sln` writes `.slnx` on the .NET 10 SDK.

```bash
dotnet new sln -n App
dotnet new xunit -o tests/Api.UnitTests -n Api.UnitTests
dotnet new xunit -o tests/Api.IntegrationTests -n Api.IntegrationTests
dotnet add tests/Api.UnitTests reference src/Api/Api.csproj
dotnet add tests/Api.IntegrationTests reference src/Api/Api.csproj
dotnet add tests/Api.IntegrationTests package Microsoft.AspNetCore.Mvc.Testing
dotnet sln App.slnx add src/Api/Api.csproj tests/Api.UnitTests/Api.UnitTests.csproj tests/Api.IntegrationTests/Api.IntegrationTests.csproj
dotnet restore && dotnet build -c Release   # must exit 0 before moving on
```

Each test project gets at least one passing test so `dotnet test` proves the wiring (test
conventions: `test-scaffold`). Integration tests read `ConnectionStrings:DefaultConnection` from
configuration — CI exports it (see `gitlab-ci.md`).

## E2E suite (`tests/e2e/`)

```bash
cd tests/e2e
npm init -y
npm install -D --save-exact @playwright/test@1.50.0   # = Playwright image tag in .gitlab-ci.yml
npx playwright install chromium                         # local only; CI uses the image's browsers
```

`tests/e2e/playwright.config.ts` — starts both tiers, unless `E2E_BASE_URL` targets a deployed
environment:

```ts
import { defineConfig, devices } from '@playwright/test';

const API_URL = 'http://127.0.0.1:5000';
const WEB_URL = 'http://127.0.0.1:4173';
const external = process.env.E2E_BASE_URL;

export default defineConfig({
  testDir: './tests',
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: [['html', { open: 'never' }], ['list']],
  use: { baseURL: external ?? WEB_URL, trace: 'retain-on-failure' },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: external ? undefined : [
    {
      // CI sets API_CMD to the self-contained publish output
      command: process.env.API_CMD ?? 'dotnet run --project ../../src/Api/Api.csproj',
      url: `${API_URL}/health`,
      env: { ASPNETCORE_URLS: API_URL },
      reuseExistingServer: !process.env.CI,
      timeout: 120_000,
    },
    {
      // Serves the built app: run `npm run build` in src/web first (CI does)
      command: 'npm --prefix ../../src/web run preview -- --host 127.0.0.1 --port 4173 --strictPort',
      url: WEB_URL,
      reuseExistingServer: !process.env.CI,
    },
  ],
});
```

`tests/e2e/tests/smoke.spec.ts` — the walking-skeleton check that both tiers are up:

```ts
import { test, expect } from '@playwright/test';

test('web app renders', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('#root')).not.toBeEmpty();
});

test('API is healthy', async ({ request }) => {
  const response = await request.get('http://127.0.0.1:5000/health');
  expect(response.ok()).toBe(true);
});
```

The API must map `/health` (`app.MapHealthChecks("/health")`) and read its CORS origins from
`Cors:AllowedOrigins` so CI can allow the preview origin.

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
fails. CI pins its image tag to this exact version (`DOTNET_SDK_IMAGE` in `gitlab-ci.md`) — bump
both in the same commit.

## `.nvmrc` + package manager pin

- `.nvmrc` at repo root: the Node LTS major used in CI (e.g. `22`).
- `src/web/package.json` and `tests/e2e/package.json` get an explicit `"packageManager"`
  field with an exact version — the output of `npm -v` (e.g. `"npm@10.9.2"`); ranges like
  `npm@10.x` are invalid there. The pipeline uses `npm ci`, so commit `package-lock.json` and do
  not switch package managers without changing every CI job.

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
test-results/
playwright-report/
```

## `.env.example` (repo root / web)

Templates only — no real values:

```text
# src/web/.env.example
VITE_API_BASE_URL=https://localhost:5001
```

Connection strings live in **User Secrets** locally (`dotnet user-secrets`) and in **GitLab
CI/CD variables** (masked + protected) — never in `appsettings.json` or any committed file.
