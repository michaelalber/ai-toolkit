---
name: owasp-security-review
audience: team
description: >
  OWASP Top 10 (2025) security review for .NET, Python, PHP and React code. Detects the stack,
  loads its threat checklist, gathers evidence with the stack's tools (dotnet list package
  --vulnerable and Telerik checks; bandit and pip-audit; composer audit and Psalm taint; npm
  audit plus raw-HTML XSS, bundled-secret and token-storage checks), and emits a
  manager-friendly executive summary plus graded findings. Use when asked for a security
  review, vulnerability audit, OWASP check or bandit/npm audit review. Also gates a single PR or
  new design with a per-change Secure-by-Design checklist, and adds a federal mode for
  DOE/DOD/national-lab systems: NIST SP 800-53 control mapping, FIPS 140-3 crypto, CUI handling,
  EO 14028 supply chain, DOE O 205.1B, and POA&M-ready findings with FIPS 199 impact levels.
  Not for architecture grading (design).
---

# OWASP Security Review

> "Security is not a product, but a process."
> — Bruce Schneier

## Core Philosophy

One workflow, one report format and one grade rubric for every stack. What differs per language
is the threat surface, the evidence tools and the false-positive traps, and those live in
`references/<lang>.md`.

**Non-Negotiable Constraints:**
1. **Evidence or it is not a finding** — Run the stack's tools; cite `file:line` and the OWASP category
2. **Detect the stack first** — Frameworks ship safe defaults (template escaping, CSRF, ORM binding); confirm they are used, not bypassed, before flagging
3. **Severity reflects exploitability + impact**, not how unusual the pattern looks
4. **Architecture, not here** — Structural/maintainability issues belong to `design` (grade mode) — note and route
5. **Federal/gov context → federal mode** — If NIST/FIPS/CUI/DOE applies, run federal mode after the base review; it never replaces it

**Eight core values:** validate at boundaries · parameterized queries only · secrets out of code ·
authn/authz at every boundary · least privilege & safe defaults · protect data in transit & at
rest · dependencies pinned & audited · evidence-based, graded findings. Each language file has
the "what it means" table; React swaps three values for front-end ones (no raw HTML from
untrusted data · secrets out of the bundle · authz is server-enforced).

## Workflow

Skeleton: `DETECT → SCAN → EXECUTIVE SUMMARY → GRADED FINDINGS`.

```
DETECT     Identify the language(s) from manifest files (table below), then READ that
           references/<lang>.md before scanning. Record framework + version, entry points,
           and the data stores / external calls in scope. A repo with several stacks gets
           one DETECT+SCAN pass per language.

SCAN       Walk the language's Threat Checklist one OWASP category at a time. Run the
           evidence commands the language file lists. Every issue becomes a finding with
           file:line, OWASP category, and severity.

EXEC SUMMARY  Manager-friendly: risk grade, count by severity, top 3 risks in plain language.

FINDINGS      Technical table: severity · location · OWASP · finding · remediation.
              One findings section per language in a mixed repo.
```

| Language | Detection signal | Entry file | Deeper files (load on demand) |
|---|---|---|---|
| .NET | `*.csproj`, `*.sln`, `packages.config` | `references/dotnet.md` | `references/dotnet-security-checklist.md`, `references/dotnet-owasp-top-10.md`, `references/dotnet-telerik-security.md`, `references/dotnet-executive-summary.md` |
| Python | `pyproject.toml`, `requirements*.txt`, `setup.py` | `references/python.md` | `references/python-owasp-checklist.md`, `references/python-executive-summary.md` |
| PHP | `composer.json` | `references/php.md` | `references/php-owasp-checklist.md`, `references/php-executive-summary.md` |
| React | `package.json` with `react` | `references/react.md` | `references/react-owasp-checklist.md`, `references/react-executive-summary.md` |

Each entry file holds the language's constraints, DETECT/SCAN commands, `detected:` fields,
report header, grade-F definition, Core Values table, Threat Checklist and AI Discipline Rules.
A stack outside the table: say so, apply the shared workflow with the OWASP categories directly,
and mark the review as lower confidence.

### Per-change mode (Secure by Design)

When the request is ONE change or design (a PR, a new endpoint, a new trust boundary), not a whole
codebase, run `DETECT → ANALYZE → VERIFY → GATE` instead: find what the change touches (input, auth,
data, config, deps, deploy), apply the Change Review Checklist, check class elimination (a fix
patches every sibling path and adds a regression test for the class), and sign off only when every
"Must" item holds and no danger pattern (`dangerouslySetInnerHTML`, `FromSqlRaw`, ...) is unjustified.
Load [references/secure-by-design-mode.md](references/secure-by-design-mode.md) for its constraints
and its own state block; the checklist is
[references/change-review-checklist.md](references/change-review-checklist.md) and the principles
[references/secure-by-design.md](references/secure-by-design.md).

### Federal mode

For federal systems (DOE, DOD, national lab, FISMA/ATO, CUI), run the base review first, then
`CONFIRM BASE → MAP → ASSESS → REPORT`: map every finding to a NIST SP 800-53 control, assign a
FIPS 199 impact level, assess FIPS 140-3 crypto (a validated module, not just a strong algorithm),
CUI handling, EO 14028 supply chain and DOE O 205.1B, and emit every finding as a POA&M entry.
Load [references/federal.md](references/federal.md) for the dimensions and the per-language FIPS
table; depth is in [references/federal-nist-800-53-mapping.md](references/federal-nist-800-53-mapping.md),
[references/federal-fips-crypto.md](references/federal-fips-crypto.md),
[references/federal-cui-handling.md](references/federal-cui-handling.md),
[references/federal-doe-cybersecurity.md](references/federal-doe-cybersecurity.md),
[references/federal-poam-template.md](references/federal-poam-template.md) and
[references/federal-executive-templates.md](references/federal-executive-templates.md).

## State Block

```
<security-review-state>
language: dotnet | python | php | react
mode: DETECT | SCAN | EXEC-SUMMARY | FINDINGS | FEDERAL | COMPLETE
federal: true | false
detected: [fields listed in the language file]
owasp_covered: [A01..A10 progress]
findings: [critical:N high:N medium:N low:N]
last_action: [what was just done]
next_action: [what should happen next]
</security-review-state>
```

## Output Template

The language file gives the report header line (framework / app model / runtime fields) and any
extra section. The executive summary template is the
language's `*-executive-summary.md` where one exists.

```markdown
## Security Review: [project] ([Language])
[Language-specific header line] | **Risk grade**: [A–F]

### Executive Summary (manager-friendly)
[2–3 sentences: overall posture, the most serious risk in plain language, recommended next step.]
Findings: Critical [N] · High [N] · Medium [N] · Low [N]

### Technical Findings
| Severity | Location | OWASP | Finding | Remediation |
|----------|----------|-------|---------|-------------|
| CRITICAL | file:line | A03 | [pattern] | [fix] |

**Top 3 priorities**: 1. … 2. … 3. …
```

Risk grade: **A** no critical/high · **B** no critical, ≤2 high · **C** no critical, multiple high ·
**D** 1+ critical · **F** systemic — the combination is defined per language (e.g. injection +
secrets in code + broken access control).

## Integration with Other Skills

- **`design` (grade mode)** — Companion for structure/maintainability; run first for context.
