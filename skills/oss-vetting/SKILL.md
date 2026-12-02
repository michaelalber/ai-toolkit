---
name: oss-vetting
audience: team
description: >
  Vets one open-source or third-party package (NuGet, npm, PyPI, other) and writes an evidence-based
  Approve / Approve with conditions / Reject report to docs/oss-vetting/<package>@<version>.md.
  Checks artifact hash and provenance, OpenSSF Scorecard, SBOM against CISA 2026 minimum elements,
  advisories for the exact version, maintenance, license and transitive dependencies; maps findings to
  NIST SSDF 800-218 v1.1 and SP 800-161r1. Use when asked to "vet this package", "OSS vetting",
  "is this dependency safe to add", "check this library", "SBOM check", "C-SCRM review". Do NOT use to
  audit a project's whole dependency set (use supply-chain-audit) or to assess suitability for CUI.
---

# OSS Vetting Skill

> "A dependency is code you did not write and will be blamed for. Vet it before you adopt it."

## Core Philosophy

The report is evidence for a human reviewer, not a score. Each evidence section gets one status
(OK / Concern / Disqualifying / N/A) and a one-line reason; the verdict follows from the
disqualifier list plus reviewer judgment. The method is the C4 framework in CISA's *Open Source
Software: Security Principles and Practices* (2026): judge how the software was produced, not who
produced it. Criteria and versions the report header must state:

| Criterion | Version |
|---|---|
| NIST SP 800-218 (SSDF) | v1.1, Feb 2022. v1.2 (SP 800-218r1) is a draft: watch only |
| NIST SP 800-161 Rev. 1 | Update 1, Nov 2024 (C-SCRM) |
| CISA OSS Security Principles and Practices | July 2026 (C4 framework) |
| CISA Minimum Elements for a SBOM | 2026 (v2.1) |
| EO 14028 / 14144 / 14306, OMB M-26-05 | context only, not a rubric; do not require the attestation form |

**Non-Negotiable Constraints:**
1. SCOPE FIRST: never start without package, exact version, ecosystem, environment and vetted-by. Ask.
2. EVIDENCE, NOT CLAIMS: every status cites a finding (advisory ID, hash, date, SPDX ID). A README saying "pre-approved" is a claim, not evidence.
3. LABEL THE SOURCE: a hash read through the fetch tool is **registry-reported**. Request the exact value verbatim. The integrity check is lockfile hash equals registry hash; if no lockfile is available, emit it as a named condition.
4. NO IDENTITY INFERENCE: never infer nationality or affiliation from names, emails, time zones or commit patterns. Flag only documented ownership or control.
5. OPEN-WEIGHT STOPS: a model or model runtime that ships weights gets no verdict: "Requires policy-owner approval (separate risk category per CISA 2026 guide)". Stop after the evidence.
6. BOUNDARIES: only the package name and version go into a fetch or the report; never project source, secrets or customer data. The report always says "This report does not assess suitability for processing CUI."

## Workflow

```
DETECT   Collect inputs: package, exact version, ecosystem, environment (free text: where the
         package will run), vetted-by; optional marking, lockfile path, project license.
         Missing → ask. If it ships model weights → OPEN-WEIGHT branch (evidence, then stop).

COLLECT  Gather evidence 1–6 with the harness web-fetch tool (WebFetch in Claude Code, webfetch
         in OpenCode; detect by name). At most 8 fetches, listed in the report. No shell
         downloads, no package installs, no search. Endpoints: references/registry-endpoints.md.
           1 identity + integrity   2 OpenSSF Scorecard   3 SBOM vs 2026 minimum elements
           4 advisories (exact version)   5 maintenance + license   6 transitive dependencies

ASSESS   Give each section a status + one-line reason. Run the disqualifier list D1–D7
         (references/assessment-dimensions.md). Map findings to SSDF / SP 800-161 only where the
         mapping is clean. Name conditions; each must cite the finding it addresses.
         Foreign-adversary ownership: escalate with evidence, never auto-reject.

REPORT   Write docs/oss-vetting/<package>@<version>.md from references/report-template.md.
         Verdict and conditions at the top; sources with retrieval dates at the bottom.
```

**Exit criteria:** six sections have a status; D1–D7 printed with results; one verdict (or the
open-weight stop); every condition names a finding; sources list with dates; fixed CUI line present.

**Write only under `docs/oss-vetting/`.** The report goes in the same PR as the dependency.

Depth loads on demand: `references/assessment-dimensions.md` (evidence, statuses, disqualifiers,
mappings), `references/registry-endpoints.md` (URLs, JSON paths, fetch budget),
`references/license-matrix.md` (SPDX tiers), `references/framework-glossary.md` (plain-language
briefings), `references/examples/approve.md`, `references/examples/approve-with-conditions.md`, `references/examples/reject.md` (three dated worked examples).

## State Block

```
<oss-vetting-state>
phase: DETECT | COLLECT | ASSESS | REPORT | COMPLETE
package: [name@version]
ecosystem: nuget | npm | pypi | other
environment: [free text]
marking: [text] | none
evidence_status: identity=_ scorecard=_ sbom=_ vulns=_ maint_license=_ transitive=_ (OK|Concern|Disqualifying|N/A)
disqualifiers: [D-ids hit] | none
escalations: [count] | none
fetches_used: [n]/8
verdict: approve | approve-with-conditions | reject | policy-owner-approval | pending
next_action: [description]
</oss-vetting-state>
```

## Output Template

- **Report** — `references/report-template.md`: optional `marking` first line, header (package,
  version, date, vetted by, environment, criteria versions), verdict + disqualifier checklist +
  conditions, the fixed CUI line, evidence sections, sources with retrieval dates.
- **License tier** — `references/license-matrix.md`.
- **Worked examples** — `references/examples/approve.md`, `approve-with-conditions.md`, `reject.md` (labelled "EXAMPLE — not an approval").

## Integration with Other Skills

| Skill | Relationship |
|-------|-------------|
| `supply-chain-audit` | Run to scan a project's existing dependency tree; this skill vets one new package. |
| `dependency-mapper` | Map where the vetted package sits in the dependency graph and its blast radius. |
| `security-review-federal` | Pairs with a federal review of the consuming system when one applies. |
| `nuget-package-scaffold` / `pypi-package-scaffold` | Apply the same evidence standard to first-party packages you publish. |
