---
description: Vets one open-source / third-party package (NuGet, npm, PyPI, other) and writes an Approve / Approve-with-conditions / Reject report to docs/oss-vetting/<package>@<version>.md. Use to vet a library or check a dependency before adding it. Usage: /oss-vetting <package@version>
allowed-tools: Read, Write(docs/oss-vetting/*), WebFetch
---

Use the oss-vetting skill to vet: $ARGUMENTS

If $ARGUMENTS does not give the package name, exact version and ecosystem, ask for them, plus the
environment where the package will run (free text) and who is vetting. Optional inputs: a `marking`
line for the report, a lockfile path (read it with the file-read tool, never a shell), and the
project license.

Collect evidence with the web-fetch tool only: at most 8 fetches, no shell downloads, no installs,
no search. Send only the package name and version in any fetch. Follow the skill: status per
evidence section, the D1–D7 disqualifier checklist, conditions that name the finding they address,
and the fixed line "This report does not assess suitability for processing CUI." If the package
ships model weights, stop after the evidence with "Requires policy-owner approval".

Write the report to `docs/oss-vetting/<package>@<version>.md` (the only place you may write) from
`references/report-template.md`.
