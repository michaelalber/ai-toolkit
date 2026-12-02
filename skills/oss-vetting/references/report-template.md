# OSS Vetting Report Template

Written to `docs/oss-vetting/<package>@<version>.md`. Confluence-pasteable markdown. Replace every
`[bracketed]` field. If the `marking` input is set, render it as the very first line; if not, omit
the line entirely (no default marking).

---

[marking, only if provided]

# OSS Vetting Report: `[package]@[version]`

| Field | Value |
|---|---|
| **Package** | `[name]` `[exact version]` |
| **Registry** | [NuGet / npm / PyPI / other] |
| **Source repository** | [URL] |
| **Date** | [YYYY-MM-DD] |
| **Vetted by** | [name] |
| **Environment** | [where the package will run] |
| **Criteria** | NIST SP 800-218 v1.1 · NIST SP 800-161 Rev. 1 Update 1 · CISA *OSS Security Principles and Practices* (2026-07, C4) · CISA 2026 SBOM Minimum Elements (v2.1) · context: EO 14028 / 14144 / 14306, OMB M-26-05 · watch: SP 800-218r1 (SSDF v1.2 draft) |

## Verdict

**[APPROVE / APPROVE WITH CONDITIONS / REJECT / REQUIRES POLICY-OWNER APPROVAL (open-weight AI model; separate risk category per CISA 2026 guide)]**

[Two or three sentences: the verdict and the finding that drove it.]

### Disqualifying findings checked

| ID | Finding | Result |
|---|---|---|
| D1 | Known-exploited vulnerability, no fixed version | [clear / HIT: evidence] |
| D2 | Artifact hash mismatch | [clear / HIT] |
| D3 | Malicious-package advisory | [clear / HIT] |
| D4 | Archived/abandoned with unfixed critical or high advisories | [clear / HIT] |
| D5 | License incompatible with the project, or none stated | [clear / HIT] |
| D6 | Binding prohibition (FASCSA order, FAR/DFARS prohibited source, restricted list; cite) | [clear / HIT: order or list] |
| D7 | Version yanked, withdrawn, or deprecated for security | [clear / HIT] |

### Escalations
[None. / Documented ownership or control by an entity in a foreign-adversary country: [evidence and source]. Route to the reviewers named in your organization's policy.]

### Conditions (Approve with conditions only)
1. `C1 (addresses [finding id]): [named, checkable condition]`

This report does not assess suitability for processing CUI.

## Evidence

Status: OK / Concern / Disqualifying / N/A, one-line reason. Mappings only where clean.

### 1. Identity and integrity: [status] — [reason]
- Registry-reported artifact hash: `[algorithm:value]` (read via the fetch tool; lockfile check: [matches / not available, see condition])
- Provenance / attestations: [npm provenance, PyPI provenance, NuGet signature, SLSA level, or none]
- Mapping: [SSDF PS.2.1 / PW.4.4 · SP 800-161r1 SR-4 / SR-11, if applicable]

### 2. OpenSSF Scorecard: [status] — [reason]
*Supporting evidence about the source repository, not a verdict on the published artifact.*
Overall [score] (Scorecard [version], [date]).

| Check | Score | Reason |
|---|---|---|
| [name] | [0–10 / N/A] | [reason] |

### 3. SBOM: [status] — [reason]
[Ships/publishes SBOM: format and version, or "no SBOM".] Minimum-elements check (2026 v2.1):

| Element | Present |
|---|---|
| [element] | [yes / no / unknown (stated)] |

### 4. Vulnerabilities: [status] — [reason]
| Advisory | Severity | Affects this version | Fixed in |
|---|---|---|---|
| [GHSA / CVE] | [sev] | [yes/no] | [version or none] |

Mapping: [SSDF PW.4.4 / RV.1.1 / RV.2.2, if applicable]

### 5. Maintenance and license: [status] — [reason]
Last release [date]; cadence [..]; maintainers [n]; archived/deprecated/yanked: [..].
License `[SPDX]`, tier [Tier 1/2/3], notes: [..]. Mapping: [SSDF PW.4.4 · SR-6, if applicable]

### 6. Transitive dependencies: [status] — [reason]
Direct: [n]. Transitive: [n from lockfile / N/A]. Flagged: [..].

## Sources

| Source | URL | Retrieved |
|---|---|---|
| [what] | `[URL]` | [YYYY-MM-DD] |

Fetches used: [n]/8.
