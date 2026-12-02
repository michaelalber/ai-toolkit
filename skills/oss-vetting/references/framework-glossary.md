# Criteria Glossary

Plain-language explanations for stakeholder briefings. Verified 2026-12-01 against the primary
documents (versions in each heading).

---

## NIST SP 800-218 v1.1: Secure Software Development Framework (SSDF)

**Final, February 2022.** Defines how development teams build and release software securely. The
practices this skill maps to when a mapping is clean:

- `PS.2.1`: make integrity verification information available to acquirers
- `PS.3.2`: collect, safeguard, maintain and share provenance data for components (e.g. an SBOM)
- `PW.4.1`: acquire and maintain well-secured third-party components
- `PW.4.4`: verify third-party components comply with requirements throughout their life cycle
- `RV.1.1`: gather information on potential vulnerabilities in components
- `RV.2.2`: plan and implement risk responses for vulnerabilities

**Watch:** SP 800-218 Rev. 1 (SSDF v1.2) is an Initial Public Draft released 2025-12-17; its comment
period closed 2026-01-30. Not used for scoring until it is final.

## NIST SP 800-161 Rev. 1 Update 1: Cybersecurity Supply Chain Risk Management (C-SCRM)

**Final, 2024-11-01.** Asks where software came from, who supplies it, and whether the supply chain
is auditable. Controls this skill maps to: `SR-4` Provenance, `SR-6` Supplier Assessments and
Reviews, `SR-11` Component Authenticity.

## CISA: Open Source Software: Security Principles and Practices (July 2026)

Guidance for federal agencies on assessing and patching OSS. Its **C4 framework** groups criteria
into Codebase, Community, Conduct and Configuration, then applies five steps: identify measurable
criteria, set a risk tolerance (with red-flag criteria that fail a component on their own), collect
observations, evaluate, and compare observed risk to the tolerance. The guide says to assess *how
software was produced rather than who produced it*, and treats "open source" AI models separately
because their licenses do not require the transparency OSS risk assessment depends on.

## CISA: 2026 Minimum Elements for a SBOM (v2.1, 2026-07-29)

Replaces the NTIA 2021 minimum elements. Data fields and practices are listed in
`assessment-dimensions.md` §3. New in 2026: SBOM Author Signature, Data Format Name and Version,
Generation Context, Tool Name and Version, SBOM Version, Component Hash Value and Algorithm,
Component License. Coverage replaces Depth and includes transitive dependencies.

## Context only

- **EO 14028** (2021) created the federal software-supply-chain push. **EO 14144** (2025) and
  **EO 14306** (2025-06-06) followed; EO 14306 amends EO 14144 and EO 13694.
- **OMB M-26-05** (2026-01-23) rescinds M-22-18 and M-23-16. Agencies are no longer required to
  collect the CISA secure software attestation form, so this skill does not require it.

## What is an SBOM?

A machine-readable inventory of the components inside software and how they depend on each other.
Formats: SPDX (ISO/IEC 5962:2021) and CycloneDX. With an SBOM, a new advisory against a transitive
dependency can be answered quickly ("are we affected?") instead of rediscovered by hand.

## What is OpenSSF Scorecard?

Automated checks of a source repository's practices (code review, pinned dependencies, signed
releases, security policy and so on). It describes the repository, not the published package, so
this skill treats it as supporting evidence and separately verifies the artifact hash.
