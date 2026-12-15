---
name: owasp-security-review
audience: team
description: >
  OWASP Top 10 (2025) security review for .NET, Python, PHP, Rust, React and Vue code. Detects
  the stack and entry points, loads that language's threat checklist, gathers evidence with the
  stack's tools (dotnet list package --vulnerable and the Telerik section for .NET; bandit and
  pip-audit for FastAPI/Django/Flask; composer audit and Psalm taint for Laravel; cargo-audit,
  cargo-deny and an unsafe-block audit for Rust; npm audit plus raw-HTML/v-html XSS, bundled
  secrets and token-storage checks for React and Vue), and emits a manager-friendly executive
  summary plus graded findings. Use when asked for a security review, a vulnerability audit,
  an OWASP check, "check this for vulnerabilities", or a bandit/cargo audit/npm audit review.
  Also gates a single PR or new design with the per-change Secure-by-Design checklist (input,
  auth, data access, config, deps, deploy). Not for architecture grading (architecture-checklist)
  or federal controls on their own (security-review-federal runs after this).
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
4. **Architecture, not here** — Structural/maintainability issues belong to `architecture-checklist` — note and route
5. **Federal/gov context → escalate** — If NIST/FIPS/CUI/DOE applies, run `security-review-federal` after this base review

**Eight core values:** validate at boundaries · parameterized queries only · secrets out of code ·
authn/authz at every boundary · least privilege & safe defaults · protect data in transit & at
rest · dependencies pinned & audited · evidence-based, graded findings. Each language file has
the "what it means" table; React and Vue swap three values for front-end ones (no raw HTML from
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
| Rust | `Cargo.toml` | `references/rust.md` | `references/rust-owasp-checklist.md`, `references/rust-unsafe-audit-guide.md` |
| React | `package.json` with `react` | `references/react.md` | `references/react-owasp-checklist.md`, `references/react-executive-summary.md` |
| Vue | `package.json` with `vue` | `references/vue.md` | `references/vue-owasp-checklist.md`, `references/vue-executive-summary.md` |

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

## State Block

```
<security-review-state>
language: dotnet | python | php | rust | react | vue
mode: DETECT | SCAN | EXEC-SUMMARY | FINDINGS | COMPLETE
detected: [fields listed in the language file]
owasp_covered: [A01..A10 progress]
findings: [critical:N high:N medium:N low:N]
last_action: [what was just done]
next_action: [what should happen next]
</security-review-state>
```

## Output Template

The language file gives the report header line (framework / app model / runtime fields) and any
extra section, such as Rust's `unsafe` Audit table. The executive summary template is the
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

- **`security-review-federal`** — Federal/gov overlay (NIST 800-53, FIPS, CUI, POA&M) applied on top of this base review.
- **`architecture-checklist`** — Companion for structure/maintainability; run first for context.
- **`supply-chain-audit`** — Deeper dependency/CVE and license analysis beyond the stack's audit command.
