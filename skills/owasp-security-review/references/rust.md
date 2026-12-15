# Rust — owasp-security-review language file

Load this after DETECT finds `Cargo.toml`. Deeper files (load on demand):
[rust-owasp-checklist.md](rust-owasp-checklist.md) (full per-category checklist + grounding query map) ·
[rust-unsafe-audit-guide.md](rust-unsafe-audit-guide.md) (`unsafe` audit method).

## Language constraints

1. **Run cargo-audit/cargo-deny** — cite `file:line` and the OWASP category
2. **`unsafe` is the security surface** — Memory safety holds only outside `unsafe`; audit every block for a correct `// SAFETY:` invariant — a missing or wrong one is Critical
3. **`panic` on input is a DoS finding**, not just a robustness nit, in a service that must stay up

## DETECT / SCAN

```
DETECT     Crates (web framework, DB driver, crypto), async runtime, and entry points (handlers, FFI,
           CLI). Enumerate every `unsafe` block — it is the memory-safety attack surface.

SCAN       Walk the Rust Threat Checklist below, one OWASP category at a time. Gather evidence:
             cargo audit                 # RustSec CVEs
             cargo deny check            # licenses, bans, advisories
             grep -rn "unsafe \|\.unwrap()\|\.expect(\|format!(.*SELECT\|transmute" src/
```

State `detected:` fields: `[crates | runtime | entry points | unsafe_blocks:N]`

## Report header and extra section

```markdown
## Security Review: [crate] (Rust)
**Runtime**: [Tokio/async-std] | **unsafe blocks**: [N] | **Risk grade**: [A–F]

### `unsafe` Audit
| Location | SAFETY comment | Quality | Risk |
|----------|----------------|---------|------|
```

The `unsafe` Audit section goes after Technical Findings, before Top 3 priorities.

Grade **F**: systemic (unjustified `unsafe` + injection + secrets in code).

Companions: `architecture-checklist` (Rust) for structure/maintainability (also audits `unsafe` for correctness) — run first for context; `supply-chain-audit` for deeper dependency/CVE and license analysis beyond `cargo audit`.

## Core Values

| # | Value | What it means |
|---|-------|---------------|
| 1 | **Validate at boundaries** | Every external input validated and typed at the edge (serde + validation); never trust client data. |
| 2 | **Parameterized queries only** | No `format!`-built SQL; `sqlx`/`diesel` bound parameters everywhere. |
| 3 | **Secrets out of code** | No hardcoded secrets; env / secret-manager; never logged (beware `Debug` on secret structs). |
| 4 | **Authn/authz at every boundary** | Auth middleware / extractors server-side at each trust boundary; deny by default. |
| 5 | **Least privilege & safe defaults** | Minimal permissions; secure defaults; fail closed. |
| 6 | **Protect data in transit & at rest** | No sensitive data (passwords, tokens, PII) in logs; TLS (`rustls`); encryption at rest. |
| 7 | **Dependencies pinned & audited** | `cargo audit` + `cargo deny` in CI; supply chain reviewed. |
| 8 | **Evidence-based, graded findings** | Every finding cites `file:line` + OWASP category + severity; report is graded and manager-readable. |

## Rust Threat Checklist (language-specific)

| OWASP (2025) | Rust check | Severity signal |
|---|---|---|
| A01 Broken Access Control | Auth extractor/middleware on every protected route; object-level checks (no IDOR); deny by default | Critical |
| A02 Cryptographic Failures | `ring`/`rustls`/RustCrypto — no hand-rolled crypto; `getrandom` for tokens; Argon2/bcrypt for passwords; no MD5/SHA1 for security | High |
| A03 Injection | `sqlx`/`diesel` bound params (no `format!` into SQL); `std::process::Command` with explicit args, never a shell string from input | Critical |
| **A04 Memory Safety (`unsafe` audit)** | Every `unsafe` block has a correct `// SAFETY:` comment; no `transmute` of untrusted data; raw-pointer and FFI buffer bounds checked; no out-of-bounds / use-after-free | Critical |
| A04 Denial of Service | No `.unwrap()`/`.expect()`/`panic!` on user input (thread crash/DoS); bounded allocations; `checked_`/`saturating_` math on security-sensitive arithmetic | High |
| A06 Vulnerable Components | `cargo audit` clean (RustSec); `cargo deny` advisories/bans enforced | High |
| A08 Integrity / Deserialization | serde on untrusted input bounded and validated; untagged/`deny_unknown_fields` considered; no unbounded recursion | High |
| A09 Logging Failures | Secrets not exposed via `Debug`/`Display`; no tokens/PII in logs | Medium |
| A10 SSRF | Outbound URLs from user input validated/allow-listed | High |

Full per-category checklist + grounding query map: [owasp rust checklist](rust-owasp-checklist.md) · `unsafe` audit method: [unsafe audit guide](rust-unsafe-audit-guide.md).

## AI Discipline Rules

- **Evidence or it is not a finding.** Run cargo-audit/cargo-deny; cite `file:line` and the OWASP category. No speculative findings.
- **`unsafe` is the security surface.** Memory safety holds only outside `unsafe`; audit every block for a correct `// SAFETY:` invariant — a missing or wrong one is Critical.
- **`panic` on input is a DoS finding**, not just a robustness nit, in a service that must stay up.
- **Architecture, not here.** Ownership/trait/structure issues belong to `architecture-checklist` — note and route.
- **Federal/gov context → escalate.** If NIST/FIPS/CUI/DOE applies, run `security-review-federal` after this base review.
