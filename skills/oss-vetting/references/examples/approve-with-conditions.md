> **EXAMPLE — not an approval.** A dated dry run of the `oss-vetting` skill against a public package,
> run on 2026-12-01. Results drift: advisories, Scorecard scores and registry data change. Do not
> reuse this report as a dependency decision. No project lockfile was supplied, so the lockfile
> check is a condition.

# OSS Vetting Report: `left-pad@1.3.0`

## Contents

- Verdict
- Evidence
- Sources

| Field | Value |
|---|---|
| **Package** | `left-pad` `1.3.0` |
| **Registry** | npm |
| **Source repository** | `git+ssh://git@github.com/stevemao/left-pad.git` (registry `repository` field; the GitHub API resolves it to `left-pad/left-pad`) |
| **Date** | 2026-12-01 |
| **Vetted by** | Claude Code (AI-generated example; not reviewed by a human) |
| **Environment** | example dry run, public registries |
| **Criteria** | NIST SP 800-218 v1.1 · NIST SP 800-161 Rev. 1 Update 1 · CISA *OSS Security Principles and Practices* (2026-07, C4) · CISA 2026 SBOM Minimum Elements (v2.1) · context: EO 14028 / 14144 / 14306, OMB M-26-05 · watch: SP 800-218r1 (SSDF v1.2 draft) |

## Verdict

**APPROVE WITH CONDITIONS**

No disqualifying finding: no advisories, and no dependencies. But the package is deprecated and its
repository is archived, there is no provenance, no SBOM, and two sources disagree on the license.
Conditions C1–C4 make the adoption checkable.

### Disqualifying findings checked

| ID | Finding | Result |
|---|---|---|
| D1 | Known-exploited vulnerability, no fixed version | clear (no advisories) |
| D2 | Artifact hash mismatch | clear (no lockfile to compare; see C2) |
| D3 | Malicious-package advisory | clear |
| D4 | Archived/abandoned with unfixed critical or high advisories | clear (archived, but no advisories) |
| D5 | License incompatible with the project, or none stated | clear (license stated; project license not supplied; see C3) |
| D6 | Binding prohibition | clear (nothing found in the fetched sources) |
| D7 | Version yanked, withdrawn, or deprecated for security | clear (deprecated for a non-security reason: "use String.prototype.padStart()") |

### Escalations
None.

### Conditions
1. `C1 (addresses F-MAINT-1, deprecated and archived): record a replacement ticket to move to String.prototype.padStart() and a re-vet date.`
2. `C2 (addresses F-INT-1, no lockfile or provenance): before merge, verify the lockfile integrity equals the registry-reported sha512-XI5MPzVNApjAyhQzphX8BkmKsKUxD4LdyK24iZeQGinBN9yTQT3bFlCBy/aVx2HrNcqQGsdot8ghrjyrvMCoEA==.`
3. `C3 (addresses F-LIC-1, license sources disagree): confirm the license (npm says WTFPL; the GitHub API and Scorecard say MIT) and record the SPDX ID used.`
4. `C4 (addresses F-MAINT-1): pin exactly 1.3.0 (no version range).`

This report does not assess suitability for processing CUI.

## Evidence

### 1. Identity and integrity: Concern — registry signature only, no provenance
- Registry-reported artifact hash: `sha512-XI5MPzVNApjAyhQzphX8BkmKsKUxD4LdyK24iZeQGinBN9yTQT3bFlCBy/aVx2HrNcqQGsdot8ghrjyrvMCoEA==` (read through the fetch tool). Lockfile: not available (C2).
- `dist.signatures`: present (registry signature). `dist.attestations`: absent; the attestations endpoint returned 404 (the release is from 2018, before npm provenance). No SLSA level.
- Mapping: SSDF PS.2.1, PW.4.4 · SP 800-161r1 SR-4, SR-11.

### 2. OpenSSF Scorecard: Concern — 3.9, repository archived
*Supporting evidence about the source repository, not a verdict on the published artifact.*
Overall **3.9** (Scorecard v5.7.0, 2026-11-30).

| Check | Score | Reason |
|---|---|---|
| Binary-Artifacts | 10 | no binaries found in the repo |
| Fuzzing | 10 | project is fuzzed |
| License | 10 | license file detected (MIT License) |
| Code-Review | 6 | 12/19 approved changesets |
| Maintained | 0 | project is archived |
| CII-Best-Practices | 0 | no best-practices badge effort detected |
| Security-Policy | 0 | security policy file not detected |
| Branch-Protection | 0 | not enabled on development/release branches |
| SAST | 0 | not run on all commits (0 of 23) |
| Packaging | N/A | packaging workflow not detected |
| Pinned-Dependencies | N/A | no dependencies found |
| Token-Permissions | N/A | no tokens found |
| Dangerous-Workflow | N/A | no workflows found |
| Signed-Releases | N/A | no releases found (GitHub releases) |

### 3. SBOM: Concern — no SBOM found in the fetched sources
No SBOM is mentioned in any fetched response and Scorecard v5.7.0 returned no SBOM check. "No SBOM"; none generated.

### 4. Vulnerabilities: OK — no advisories for 1.3.0
GitHub advisories query for `left-pad@1.3.0` returned an empty list. Mapping: SSDF PW.4.4, RV.1.1.

### 5. Maintenance and license: Concern — deprecated, archived, license sources disagree
- Registry `deprecated`: "use String.prototype.padStart()" (same text on every version). Last release 2018-04-09; the GitHub repository is archived (last push 2019-04-19); packument last-modified 2026-11-18.
- Maintainers: 3 in the version manifest, 2 at the package level (reported as returned).
- License: npm `WTFPL` (Tier 1) versus GitHub API / Scorecard `MIT` (Tier 1). Both Tier 1; the mismatch is the Concern (C3).
- No `install`, `postinstall` or `preinstall` scripts. Mapping: SSDF PW.4.4 · SP 800-161r1 SR-6.

### 6. Transitive dependencies: OK — none
No runtime dependencies (only `devDependencies`: tape, benchmark, fast-check). Transitive count 0.

## Sources

| Source | URL | Retrieved |
|---|---|---|
| npm version document | `https://registry.npmjs.org/left-pad/1.3.0` | 2026-12-01 |
| npm package document | `https://registry.npmjs.org/left-pad` | 2026-12-01 |
| npm attestations (404) | `https://registry.npmjs.org/-/npm/v1/attestations/left-pad@1.3.0` | 2026-12-01 |
| Scorecard API | `https://api.securityscorecards.dev/projects/github.com/stevemao/left-pad` | 2026-12-01 |
| GitHub advisories | `https://api.github.com/advisories?affects=left-pad@1.3.0&ecosystem=npm&per_page=30` | 2026-12-01 |
| GitHub repository | `https://api.github.com/repos/stevemao/left-pad` | 2026-12-01 |

Fetches used: 6/8.
