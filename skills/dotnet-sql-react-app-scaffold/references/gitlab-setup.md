# GitLab Project Setup Checklist

Configure on the project or group: **Settings → Repository → Protected branches** and
**Settings → Merge requests**. CI is not enabled by the scaffold — runner, job-token and CI
variable setup is the "Enabling CI" checklist in `gitlab-ci.md`.

## Protected branches

For `main` (and `develop` if used):

- [ ] **Allowed to push and merge:** No one may push; Maintainers (or Developers) may merge — changes land only through merge requests
- [ ] **Allowed to force push:** off

## Merge request settings (Settings → Merge requests)

- [ ] **Pipelines must succeed:** leave OFF while CI is a template. Turn it ON as the last step of "Enabling CI" (`gitlab-ci.md`), once an MR pipeline has passed — from then on a red or missing pipeline blocks the merge
- [ ] **All threads must be resolved:** ON
- [ ] **Squash commits when merging:** Require (or Encourage) for a linear history on `main`
- [ ] **Approvals:** set the team minimum (e.g. 1–2). Required approval rules are a Premium feature; on Free, approvals are optional and the minimum is a team convention to record in the setup report
- [ ] Delete source branch after merge: ON (optional but recommended)

## Security baseline to verify in code (not GitLab settings)

- [ ] All SQL via EF Core LINQ/parameters — no string-concatenated SQL
- [ ] Separate privileges for schema migration vs runtime app DB user
- [ ] HTTPS/HSTS on, strict CORS origins, `ProblemDetails` error responses (no stack traces or
      SQL errors in responses), authorization + resource-ownership checks on endpoints
- [ ] Private feeds scoped: `nuget.config` package source mapping and the `.npmrc` scope line, with
      tokens only as `%VAR%` / `${VAR}` references
- [ ] Local hooks: `tsc --noEmit`, ESLint (react + jsx-a11y), `dotnet format --verify-no-changes`
      run via pre-push/pre-commit — the only automated gate until CI is enabled
