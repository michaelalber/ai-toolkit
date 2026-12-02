# oss-vetting

Vets one open-source or third-party package (NuGet, npm, PyPI, other) and writes an
evidence-based **Approve / Approve with conditions / Reject** report. Use it before adding a
dependency; commit the report in the same PR as the dependency.

## Invoke

- Claude Code: `/oss-vetting <package@version>` (or the `oss-vetting-agent`).
- OpenCode: `/oss-vetting <package@version>` (routes to `oss-vetting-agent`).
- Pi: `/skill:oss-vetting` (skill only; needs a web-fetch tool in your Pi setup).

## Inputs

| Input | Required | Notes |
|---|---|---|
| package, exact version, ecosystem | yes | Nothing else is sent to any fetch |
| environment | yes | Free text: where the package will run |
| vetted by | yes | Goes in the report header |
| `marking` | no | If set, the first line of the report. No default |
| lockfile path | no | Read with the file-read tool; enables the hash check |
| project license | no | Needed to decide "license incompatible with the project" |

## Output

`docs/oss-vetting/<package>@<version>.md`: verdict and conditions first, then one evidence section
per criterion (identity and integrity, OpenSSF Scorecard, SBOM, vulnerabilities, maintenance and
license, transitive dependencies), then sources with retrieval dates. Each evidence section has one
status: OK, Concern, Disqualifying, or N/A.

## Verdicts

- **Approve**: no disqualifier; any Concerns are acceptable to the reviewer.
- **Approve with conditions**: each condition is named, checkable, and cites the finding it addresses.
- **Reject**: at least one disqualifier D1–D7 (known-exploited vulnerability with no fix, hash
  mismatch, malicious-package advisory, archived with open criticals, incompatible or missing
  license, binding prohibition, security-deprecated version). The report prints the full list.
- **Requires policy-owner approval**: open-weight AI models or runtimes that ship weights get no
  verdict; they are a separate risk category.

Documented foreign-adversary ownership or control is escalated to the reviewers your organization's
policy names; it is never an automatic Reject, and nationality is never inferred.

## Criteria (versions are stated in every report)

NIST SP 800-218 v1.1 (SSDF; v1.2 draft is watch-only) · NIST SP 800-161 Rev. 1 Update 1 · CISA
*Open Source Software: Security Principles and Practices* (2026, C4 framework) · CISA 2026 SBOM
Minimum Elements · EO 14028 / 14144 / 14306 and OMB M-26-05 as context. The report does not assess
suitability for processing CUI.

## Harness notes

- Evidence is collected only through the harness web-fetch tool (`WebFetch` in Claude Code,
  `webfetch` in OpenCode): at most 8 fetches, no shell downloads, no package installs, no web
  search, no MCP. Fetch URLs and JSON paths: `references/registry-endpoints.md`.
- Claude Code's `WebFetch` may return a model-summarised page, so hashes are labelled
  registry-reported; the real integrity check is lockfile hash equals registry hash.
- The agent may write only under `docs/oss-vetting/`. In OpenCode the edit is set to `ask`.
- Only the package name and version leave the machine. No secrets, CUI or project source.

## Policy

Link this skill from your organization's AI or dependency policy so the report requirement and the
verdict meanings stay in sync.

## Examples

`references/examples/` holds three dated dry runs (Approve, Approve with conditions, Reject), each
labelled "EXAMPLE — not an approval". Results drift; rerun the skill instead of reusing them.
