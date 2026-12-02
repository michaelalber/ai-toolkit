> **EXAMPLE — not an approval.** A dated dry run of the `oss-vetting` skill against a public package,
> run on 2026-12-01. Results drift: advisories, Scorecard scores and registry data change. Do not
> reuse this report as a dependency decision. This example also shows the skill's N/A handling:
> the registry no longer serves this version, so the artifact hash cannot be collected.

# OSS Vetting Report: `node-ipc@10.1.1`

| Field | Value |
|---|---|
| **Package** | `node-ipc` `10.1.1` |
| **Registry** | npm |
| **Source repository** | https://github.com/RIAEvangelist/node-ipc (from the GitHub advisory and Scorecard lookup; the registry version document was unavailable) |
| **Date** | 2026-12-01 |
| **Vetted by** | Claude Code (AI-generated example; not reviewed by a human) |
| **Environment** | example dry run, public registries |
| **Criteria** | NIST SP 800-218 v1.1 · NIST SP 800-161 Rev. 1 Update 1 · CISA *OSS Security Principles and Practices* (2026-07, C4) · CISA 2026 SBOM Minimum Elements (v2.1) · context: EO 14028 / 14144 / 14306, OMB M-26-05 · watch: SP 800-218r1 (SSDF v1.2 draft) |

## Verdict

**REJECT**

Disqualifier **D3**: GitHub advisory GHSA-97m3-w2cp-4xx6 (CVE-2022-23812), "Embedded Malicious Code in
node-ipc", affects `>= 10.1.1, < 10.1.3`, so 10.1.1 is in range. A fixed version exists (10.1.3), but
the malicious-package finding disqualifies the exact version regardless.

### Disqualifying findings checked

| ID | Finding | Result |
|---|---|---|
| D1 | Known-exploited vulnerability, no fixed version | clear (a fixed version, 10.1.3, exists; no exploitation note in the advisory) |
| D2 | Artifact hash mismatch | N/A (no artifact hash available; the version document returned 404) |
| D3 | Malicious-package advisory | **HIT**: GHSA-97m3-w2cp-4xx6, critical (CVSS 9.8), "embedded malicious code ... intended to overwrite arbitrary files dependent upon the geo-location of the user IP address"; patched in 10.1.3; published 2022-03-16 |
| D4 | Archived/abandoned with unfixed critical or high advisories | clear (repo not archived; last push 2026-09-07) |
| D5 | License incompatible with the project, or none stated | clear (GitHub API reports MIT; project license not supplied) |
| D6 | Binding prohibition | clear (nothing found in the fetched sources) |
| D7 | Version yanked, withdrawn, or deprecated for security | not established: the registry returns 404 for this version and states no reason |

### Escalations
None. The advisory describes geo-targeted behavior in the code; it does not document ownership or
control by a foreign-adversary entity, so nothing is inferred about the maintainer.

### Conditions
Not applicable (Reject). If a replacement is wanted, vet a patched version (10.1.3 or later) as a new report.

This report does not assess suitability for processing CUI.

## Evidence

### 1. Identity and integrity: N/A — registry returns 404 for this version
The version document `registry.npmjs.org/node-ipc/10.1.1` and its attestations endpoint both returned
404, so no `dist.integrity` or provenance could be read. The package document records
`time["10.1.1"] = 2022-03-07T11:03:59.179Z`; the latest dist-tag is 14.0.0. Mapping: SSDF PW.4.4.

### 2. OpenSSF Scorecard: Concern — 5.3
*Supporting evidence about the source repository, not a verdict on the published artifact.*
Overall **5.3** (Scorecard v5.7.0, 2026-11-30). Checks: Code-Review 0, Branch-Protection 0, SAST 0,
Fuzzing 0, CII-Best-Practices 0, Maintained 2, Pinned-Dependencies 9, Binary-Artifacts 10,
Dangerous-Workflow 10, License 10, Security-Policy 10, Token-Permissions 10, Packaging N/A,
Signed-Releases N/A (no releases found).

### 3. SBOM: N/A — not collected
Registry version document unavailable; no SBOM found in the other fetched sources.

### 4. Vulnerabilities: Disqualifying — malicious-package advisory against this version
GHSA-97m3-w2cp-4xx6 (CVE-2022-23812), type reviewed, severity critical, range `>= 10.1.1, < 10.1.3`,
first patched `10.1.3`, not withdrawn. Mapping: SSDF PW.4.4, RV.1.1, RV.2.2.

### 5. Maintenance and license: Concern — current activity, version no longer served
Repository not archived; last push 2026-09-07. License `MIT` per the GitHub API (the registry
document for this version was unavailable, so the registry license is N/A).

### 6. Transitive dependencies: N/A — version document unavailable

## Sources

| Source | URL | Retrieved |
|---|---|---|
| npm version document (404) | `https://registry.npmjs.org/node-ipc/10.1.1` | 2026-12-01 |
| npm package document (2 fetches) | `https://registry.npmjs.org/node-ipc` | 2026-12-01 |
| GitHub advisories | `https://api.github.com/advisories?affects=node-ipc@10.1.1&ecosystem=npm&per_page=30` | 2026-12-01 |
| Scorecard API | `https://api.securityscorecards.dev/projects/github.com/RIAEvangelist/node-ipc` | 2026-12-01 |
| GitHub repository | `https://api.github.com/repos/RIAEvangelist/node-ipc` | 2026-12-01 |
| npm attestations (404) | `https://registry.npmjs.org/-/npm/v1/attestations/node-ipc@10.1.1` | 2026-12-01 |

Fetches used: 7/8.
