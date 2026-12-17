> **EXAMPLE — not an approval.** A dated dry run of the `oss-vetting` skill against a public package,
> run on 2026-12-01. Results drift: advisories, Scorecard scores and registry data change. Do not
> reuse this report as a dependency decision. The lockfile input below is **illustrative** (an entry
> constructed to match the registry value to show the check passing); no real project lockfile was used.
> Note: the older `sigstore@2.3.1` was rejected as the example subject because it is in range of a
> high-severity advisory (fixed in 4.1.1); this run vets the patched `5.0.1`.

# OSS Vetting Report: `sigstore@5.0.1`

## Contents

- Verdict
- Evidence
- Sources

| Field | Value |
|---|---|
| **Package** | `sigstore` `5.0.1` |
| **Registry** | npm |
| **Source repository** | https://github.com/sigstore/sigstore-js (from the registry `repository` field) |
| **Date** | 2026-12-01 |
| **Vetted by** | Claude Code (AI-generated example; not reviewed by a human) |
| **Environment** | example dry run, public registries |
| **Criteria** | NIST SP 800-218 v1.1 · NIST SP 800-161 Rev. 1 Update 1 · CISA *OSS Security Principles and Practices* (2026-07, C4) · CISA 2026 SBOM Minimum Elements (v2.1) · context: EO 14028 / 14144 / 14306, OMB M-26-05 · watch: SP 800-218r1 (SSDF v1.2 draft) |

## Verdict

**APPROVE**

No disqualifying finding. The artifact has registry signatures and npm provenance tied to the source
repository's GitHub publisher, the repository Scorecard is 8.2, and there are no advisories for
this exact version. Two Concerns remain for the reviewer: a single listed maintainer and no
published SBOM.

### Disqualifying findings checked

| ID | Finding | Result |
|---|---|---|
| D1 | Known-exploited vulnerability, no fixed version | clear (no advisories for 5.0.1) |
| D2 | Artifact hash mismatch | clear (illustrative lockfile integrity equals the registry value) |
| D3 | Malicious-package advisory | clear |
| D4 | Archived/abandoned with unfixed critical or high advisories | clear (repo not archived; last push 2026-12-01) |
| D5 | License incompatible with the project, or none stated | clear (Apache-2.0; project license not supplied) |
| D6 | Binding prohibition (FASCSA order, FAR/DFARS prohibited source, restricted list) | clear (nothing found in the fetched sources; no list was checked beyond these) |
| D7 | Version yanked, withdrawn, or deprecated for security | clear (`deprecated` absent) |

### Escalations
None. No documented ownership or control by a foreign-adversary entity appeared in the fetched sources.

### Conditions
None.

This report does not assess suitability for processing CUI.

## Evidence

### 1. Identity and integrity: OK — registry-reported hash, registry signatures and SLSA provenance present
- Registry-reported artifact hash: `sha512-LNdyRQ9ex5Nola93z1Xfm9WewHiy1v3XDH8SVizrWzPcGTuHpi3C5U6EQuCNH7Oo7G3j+16cnNf9Vd3VZxpafA==` (read through the fetch tool). Lockfile check: illustrative entry equals this value.
- Registry signatures: present (2 entries). Provenance: `dist.attestations` present; the attestations endpoint returned a publish attestation and a `https://slsa.dev/provenance/v1` attestation (bundle media types sigstore v0.2 / v0.3). The registry also records a GitHub trusted publisher. No SLSA level stated.
- Mapping: SSDF PS.2.1, PW.4.4 · SP 800-161r1 SR-4, SR-11.

### 2. OpenSSF Scorecard: OK — 8.2, no failing check that bears on the artifact
*Supporting evidence about the source repository, not a verdict on the published artifact.*
Overall **8.2** (Scorecard v5.7.0, 2026-12-01T22:42:55Z).

| Check | Score | Reason |
|---|---|---|
| Dependency-Update-Tool | 10 | update tool detected |
| Code-Review | 10 | all changesets reviewed |
| Maintained | 10 | 30 commit(s) and 2 issue activity in the last 90 days |
| Dangerous-Workflow | 10 | no dangerous workflow patterns detected |
| Token-Permissions | 10 | tokens follow least privilege |
| Binary-Artifacts | 10 | no binaries found in the repo |
| Security-Policy | 10 | security policy file detected |
| License | 10 | license file detected |
| Pinned-Dependencies | 9 | dependency not pinned by hash detected |
| Branch-Protection | 8 | not maximal on development and release branches |
| Contributors | 6 | 2 contributing organizations |
| Vulnerabilities | 4 | 6 existing vulnerabilities in the repository (see section 4) |
| CII-Best-Practices | 0 | no best-practices badge effort detected |
| Fuzzing | 0 | project is not fuzzed |
| Packaging | N/A | packaging workflow not detected |
| Signed-Releases | N/A | no releases found (GitHub releases) |
| SAST | N/A | internal error: organization SAML enforcement |
| CI-Tests | N/A | internal error: organization SAML enforcement |

### 3. SBOM: Concern — no SBOM found in the fetched sources
No SBOM is mentioned in any fetched response and Scorecard has no SBOM check. Minimum-elements check not performed ("no SBOM"). No local SBOM tool was used.

### 4. Vulnerabilities: OK — no advisories for 5.0.1
GitHub advisories query for `sigstore@5.0.1` returned an empty list. Scorecard's Vulnerabilities check lists 6 OSV IDs against the repository (GHSA-73rr-hh4g-fpgx, GHSA-848j-6mx2-7j84, GHSA-3g3m-2fjr-6pw4, GHSA-qxr8-q827-836c, GHSA-c859-jr93-m5j4, GHSA-g3hv-75wg-m249); this run did not reconcile them with the empty result. Earlier versions are affected by GHSA-52v5-jr5w-gjxr (fixed in 4.1.1), which is why 5.0.1 was chosen.
Mapping: SSDF PW.4.4, RV.1.1.

### 5. Maintenance and license: Concern — one maintainer listed; otherwise healthy
License `Apache-2.0` (Tier 1; npm and the GitHub API agree). Repository not archived, last push 2026-12-01. The 5.0.1 manifest lists 1 maintainer. No `preinstall`/`install`/`postinstall` scripts. Mapping: SSDF PW.4.4 · SP 800-161r1 SR-6.

### 6. Transitive dependencies: N/A — not counted
6 direct dependencies: `@sigstore/tuf`, `@sigstore/core`, `@sigstore/sign`, `@sigstore/bundle`, `@sigstore/verify`, `@sigstore/protobuf-specs`. A transitive count needs the lockfile.

## Sources

| Source | URL | Retrieved |
|---|---|---|
| npm version document | `https://registry.npmjs.org/sigstore/5.0.1` | 2026-12-01 |
| npm attestations | `https://registry.npmjs.org/-/npm/v1/attestations/sigstore@5.0.1` | 2026-12-01 |
| Scorecard API | `https://api.securityscorecards.dev/projects/github.com/sigstore/sigstore-js` | 2026-12-01 |
| GitHub advisories | `https://api.github.com/advisories?affects=sigstore@5.0.1&ecosystem=npm&per_page=30` | 2026-12-01 |
| GitHub repository | `https://api.github.com/repos/sigstore/sigstore-js` | 2026-12-01 |

Fetches used: 5/8.
