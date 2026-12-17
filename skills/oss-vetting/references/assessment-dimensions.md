# Evidence, Statuses, Disqualifiers and Mappings

## Contents

- Status values
- Evidence sections
- Disqualifying findings (any one forces Reject)
- Escalate (never auto-Reject)
- Open-weight AI models
- Conditions
- Mappings (only where clean; practice/control level)
- C4 framing

Operational depth for the `oss-vetting` skill. Loaded during COLLECT and ASSESS. Fetch URLs and JSON
paths are in `registry-endpoints.md`.

---

## Status values

Each evidence section gets one word and a one-line reason:

| Status | Meaning |
|---|---|
| OK | Evidence found, no concern |
| Concern | Evidence found, a reviewer should weigh it; may become a condition |
| Disqualifying | Matches a disqualifier below; forces Reject |
| N/A | Not applicable or not retrievable; say why ("no Scorecard result", "fetch budget used") |

No numeric scores. A missing source is N/A, not a failure.

---

## Evidence sections

### 1. Identity and integrity
- Package, exact version, registry, source repository URL.
- Registry-reported artifact hash (npm `dist.integrity`; PyPI `urls[].digests.sha256` per file; NuGet
  `packageHash` + `packageHashAlgorithm`). Always label it **registry-reported**.
- Tie to source: npm attestations (SLSA provenance, publish attestation), PyPI provenance if present,
  NuGet repository signature if present; SLSA level only if the publisher states one.
- Lockfile check: lockfile hash equals registry hash. No lockfile available → condition
  "verify lockfile hash equals the registry hash before merge".

### 2. OpenSSF Scorecard
Overall score plus each check. Label it *supporting evidence about the source repository, not a
verdict on the published artifact*. A check score of `-1` is N/A with its stated reason. No Scorecard
result is N/A, not a Reject. Scorecard confirms SBOM presence, not SBOM content.

### 3. SBOM
Does the package ship or publish one (SPDX or CycloneDX)? If yes, check it against the CISA 2026
Minimum Elements (v2.1).

Data fields: SBOM Author · SBOM Author Signature · SBOM Data Format Name · SBOM Data Format Version ·
SBOM Generation Context · SBOM Timestamp · SBOM Tool Name · SBOM Tool Version · SBOM Version ·
Component Name · Component Version · Component Producer · Component Identifiers · Component Hash
Algorithm · Component Hash Value · Component License · Component Dependency Relationship.

Practices: Coverage (including transitive dependencies) · Frequency · Distribution and Delivery ·
Explicitly Identifying Unknown Information · Machine-Processable Data · Accommodation of Updates.

No SBOM → "no SBOM". Generate one only if a local tool is already installed; never install tools.

### 4. Vulnerabilities
Known advisories for the exact version with fixed-in versions. Note any advisory that marks
exploitation in the wild.

### 5. Maintenance and license
Release cadence, maintainer count, last release, archived / deprecated / yanked status, license as
an SPDX ID and its tier (`license-matrix.md`).

### 6. Transitive dependencies
Direct dependencies from the registry. A full transitive count only from a lockfile; otherwise N/A.

---

## Disqualifying findings (any one forces Reject)

| ID | Finding |
|---|---|
| D1 | Known-exploited vulnerability in the exact version with no fixed version |
| D2 | Artifact hash mismatch (registry vs lockfile, or vs signed provenance) |
| D3 | Malicious-package advisory against the package or version |
| D4 | Archived or abandoned, with unfixed critical or high advisories |
| D5 | License incompatible with the project (needs the project license), or no license stated |
| D6 | Package, publisher or distributor covered by a binding prohibition: a FASCSA exclusion or removal order, a FAR/DFARS prohibited source (FAR 52.204-23, 52.204-25), or an entity on a U.S. government restricted list. Cite the specific order or list |
| D7 | The exact version is yanked, withdrawn, or deprecated for a security reason |

Print the D1–D7 checklist in every report, each marked hit or clear.

GPL / AGPL / SSPL are a Concern, not D5, unless the project license was supplied and is incompatible.

## Escalate (never auto-Reject)

Documented ownership or control of the package or publisher by an entity in a foreign-adversary
country. Record the source of the evidence and route it to the reviewers your organization's policy
names. Never infer nationality or affiliation from names, emails, time zones or commit patterns.

## Open-weight AI models

If the package is an open-weight/open-source AI model or a runtime that ships weights, issue no
verdict. Mark it "Requires policy-owner approval (separate risk category per CISA 2026 guide)" and
stop after the evidence. CISA's *Evaluating Open Source Artificial Intelligence Models* section says
training-data opacity prevents the transparency OSS risk assessment relies on.

---

## Conditions

Named and checkable, each citing the finding it addresses:
`C1 (addresses F-INT-2): pin to 3.4.2 and verify lockfile hash equals registry hash`.
Typical conditions: pin the version; verify the lockfile hash; re-vet on upgrade; use a patched
version; review a license obligation.

---

## Mappings (only where clean; practice/control level)

| Finding area | SSDF v1.1 | SP 800-161r1 |
|---|---|---|
| Integrity, provenance | PS.2.1, PS.3.2, PW.4.1, PW.4.4 | SR-4 Provenance, SR-11 Component Authenticity |
| SBOM | PS.3.2 | SR-4 |
| Vulnerabilities | PW.4.4, RV.1.1, RV.2.2 | — |
| Maintenance, end of life | PW.4.4 | SR-6 Supplier Assessments and Reviews |
| License, Scorecard, transitives | no forced mapping | no forced mapping |

Scorecard results are C4 evidence (Codebase, Community, Conduct, Configuration), not a control.

## C4 framing

CISA's C4 groups criteria as Codebase (commits, CVEs, dependencies), Community (maintainers,
foundation), Conduct (disclosure policy, review practice, license) and Configuration (secure
defaults). The disqualifier list is the C4 "red flag" set; the reviewer's verdict is C4 step 5,
comparing observed risk to the risk tolerance for the intended use.
