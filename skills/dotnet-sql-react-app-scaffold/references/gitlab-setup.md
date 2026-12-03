# GitLab Project Setup Checklist

Configure on the project or group: **Settings → Repository → Protected branches** and
**Settings → CI/CD**. Quality gates that are not configured cannot block anything.

## Protected branches

For `main` (and `develop` if used):

- [ ] **Allowed to push and merge:** No one may push; Maintainers (or Developers) may merge — changes land only through merge requests
- [ ] **Allowed to force push:** off

## Merge request settings (Settings → Merge requests)

- [ ] **Pipelines must succeed:** ON. The pipeline's `workflow:rules` run merge-request pipelines for MRs (`gitlab-ci.md`); with this ON, a red or missing pipeline blocks the merge
- [ ] **All threads must be resolved:** ON
- [ ] **Squash commits when merging:** Require (or Encourage) for a linear history on `main`
- [ ] **Approvals:** set the team minimum (e.g. 1–2). Required approval rules are a Premium feature; on Free, approvals are optional and the minimum is a team convention to record in the setup report
- [ ] Delete source branch after merge: ON (optional but recommended)

## CI/CD settings

- [ ] Runners: confirm at least one runner is online for the project and has **network access to
      the images** in `gitlab-ci.md` (or the internal mirror is configured at runner level)
- [ ] Variables: create the variables listed in `gitlab-ci.md` — all masked; protected only where
      that table says so (`SA_PASSWORD` must stay unprotected or MR pipelines lose it)
- [ ] Job token scope: restrict if the instance policy requires it

## Runner considerations (self-hosted / air-gap)

- [ ] The runner can pull `mcr.microsoft.com` / Docker Hub / Playwright / SQL Server images, or
      they are mirrored in the internal registry and `image:` names rewritten
- [ ] Integration-test Docker policy chosen and documented (dind vs dedicated daemon vs SQL
      service) — see `gitlab-ci.md`
- [ ] Runner tags set so jobs land on runners with the right network/executor

## Security baseline to verify in code (not GitLab settings)

- [ ] All SQL via EF Core LINQ/parameters — no string-concatenated SQL
- [ ] Separate privileges for schema migration vs runtime app DB user
- [ ] HTTPS/HSTS on, strict CORS origins, `ProblemDetails` error responses (no stack traces or
      SQL errors in responses), authorization + resource-ownership checks on endpoints
- [ ] Local hooks: `tsc --noEmit`, ESLint (react + jsx-a11y), `dotnet format --verify-no-changes`
      run via pre-push/pre-commit
