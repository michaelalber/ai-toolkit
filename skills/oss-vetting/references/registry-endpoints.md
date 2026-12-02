# Registry Endpoints and Fetch Budget

Verified 2026-12-01 by fetching real responses. Registries change; if a path is missing, report
the section N/A with the reason instead of guessing. Use the harness web-fetch tool (`WebFetch`
in Claude Code, `webfetch` in OpenCode). Never shell downloads. Only the package name and version
appear in any URL.

**Hash prompt.** Fetch tools may return a model-summarised page. Ask for the exact value
verbatim ("return the exact `dist.integrity` string, character for character") and label it
**registry-reported**.

## Budget: at most 8 fetches per package

| # | Fetch | Used for |
|---|---|---|
| 1 | Registry version document | identity, hash, license, deprecation, dependencies |
| 2 | Registry package document (npm packument / NuGet registration index) | release cadence, maintainers, last release |
| 3 | Attestations / provenance (npm only; PyPI if the JSON shows it) | tie artifact to source |
| 4 | Scorecard API | repository evidence |
| 5 | GitHub advisories | vulnerabilities |
| 6 | Package SBOM, if the registry or repo links one | SBOM check |
| 7–8 | Spare (e.g. NuGet catalog entry, a second PyPI file) | — |

List every fetched URL in the report's sources section with the retrieval date.

## npm
- Version: `https://registry.npmjs.org/<pkg>/<version>` → `dist.integrity` (sha512), `dist.shasum`,
  `dist.signatures[]`, `dist.attestations` (only on newer releases), `repository`, `license`,
  `deprecated`, `maintainers[]`, `dependencies`.
- Package (cadence): `https://registry.npmjs.org/<pkg>` → `time`, `maintainers`.
- Attestations: `https://registry.npmjs.org/-/npm/v1/attestations/<pkg>@<version>` → `attestations[]`
  with `predicateType` (`https://slsa.dev/provenance/v1`, `https://github.com/npm/attestation/tree/main/specs/publish/v0.1`).
- Lockfile: `package-lock.json` `integrity` must equal `dist.integrity`.

## PyPI
- Version: `https://pypi.org/pypi/<pkg>/<version>/json` → `urls[].digests.sha256`, `urls[].yanked`,
  `info.license` / `info.license_expression`, `info.project_urls`, `vulnerabilities[]` (sourced from
  OSV; `id`, `aliases`, `fixed_in`, `withdrawn`).
- Provenance: use `urls[].provenance` if present. `VERIFY`: the `pypi.org/integrity/.../provenance`
  URL returned 404 for the one package tried; if no provenance is found say "not found via JSON API".
- Lockfile: `pip --require-hashes` entries must equal `urls[].digests.sha256` for the file used.

## NuGet
- Versions: `https://api.nuget.org/v3-flatcontainer/<id-lowercase>/index.json`.
- Leaf: `https://api.nuget.org/v3/registration5-gz-semver2/<id-lowercase>/<version>.json` → its
  `catalogEntry` URL (a second fetch) → `packageHash` + `packageHashAlgorithm` (SHA512, base64),
  `licenseExpression`, `vulnerabilities[]` (`advisoryUrl`, `severity` 0 Low … 3 Critical),
  `deprecation`, `repository`.
- `VERIFY`: `packageHash` is observed but not in the NuGet API docs; the flat-container
  `.nupkg.sha512` URL returns 404.
- Lockfile: `packages.lock.json` `contentHash` must equal the registry hash.

## Vulnerabilities (all ecosystems)
- `https://api.github.com/advisories?affects=<pkg>@<version>&ecosystem=<npm|pip|nuget>&per_page=30`
  (anonymous GET works; PyPI is `pip`). Fields: `ghsa_id`, `cve_id`, `severity`, `summary`,
  `vulnerabilities[].first_patched_version`, `withdrawn_at`, `type` (check for malware).
  `VERIFY`: whether `affects` matches by range or exact version on edge cases; read
  `vulnerable_version_range`.
- OSV's package query is POST-only and is not used.

## Scorecard
- `https://api.securityscorecards.dev/projects/github.com/<owner>/<repo>` → `score`, `date`,
  `scorecard.version`, `checks[]` (`name`, `score`, `reason`). `-1` = not applicable or error.
  Several checks are GitHub-only; non-GitHub hosts are untested (report N/A).
