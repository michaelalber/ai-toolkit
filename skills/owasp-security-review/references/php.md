# PHP — owasp-security-review language file

Load this after DETECT finds `composer.json`. Deeper files (load on demand):
[php-owasp-checklist.md](php-owasp-checklist.md) (full per-category checklist + grounding query map) ·
[php-executive-summary.md](php-executive-summary.md) (executive summary template).

## Language constraints

1. **Run the tools** — cite `file:line` and the OWASP category
2. **Detect the framework first** — Laravel ships CSRF, hashing, and Blade escaping — confirm they are used, not bypassed, before flagging

## DETECT / SCAN

```
DETECT     Framework (Laravel/Symfony/plain + version), entry points (routes, controllers, jobs,
           console commands), and the data stores / external calls in scope.

SCAN       Walk the PHP Threat Checklist below, one OWASP category at a time. Gather evidence:
             composer audit                       # known CVEs in dependencies
             phpstan analyse / psalm --taint-analysis   # taint + static analysis
             grep -rn "DB::raw\|{!! \|unserialize\|env(" app/   # high-signal patterns
```

State `detected:` fields: `[framework+version | entry points | data stores]`

## Report header

```markdown
## Security Review: [project] (PHP)
**Framework**: [Laravel x/Symfony/plain] | **Scope**: [paths] | **Risk grade**: [A–F]
```

Grade **F**: systemic (injection + secrets in code + broken access control).

Companions: `architecture-checklist` (PHP) for structure/maintainability — run first for context; `supply-chain-audit` for deeper dependency/CVE and license analysis beyond `composer audit`.

## Core Values

| # | Value | What it means |
|---|-------|---------------|
| 1 | **Validate at boundaries** | Every external input validated and typed at the edge; never trust client data. |
| 2 | **Parameterized queries only** | No string-concatenated SQL; bound parameters everywhere. |
| 3 | **Secrets out of code** | No hardcoded secrets; env / secret-manager; never logged. |
| 4 | **Authn/authz at every boundary** | Authentication and authorization enforced server-side at each trust boundary; deny by default. |
| 5 | **Least privilege & safe defaults** | Minimal permissions; secure defaults; fail closed. |
| 6 | **Protect data in transit & at rest** | No sensitive data (passwords, tokens, PII) in logs; TLS; encryption at rest. |
| 7 | **Dependencies pinned & audited** | Versions pinned; CVE scan in CI; supply chain reviewed. |
| 8 | **Evidence-based, graded findings** | Every finding cites `file:line` + OWASP category + severity; report is graded and manager-readable. |

## PHP Threat Checklist (language-specific)

| OWASP (2025) | PHP / Laravel check | Severity signal |
|---|---|---|
| A01 Broken Access Control | Gates/Policies enforced; no IDOR (object ownership checked); **mass-assignment** guarded (`$fillable`/`$guarded`, never `Model::unguard()`) | Critical |
| A02 Cryptographic Failures | `password_hash`/Bcrypt/Argon2 (never MD5/SHA1 for passwords); `openssl`/`sodium` for encryption; no `mt_rand` for tokens (`random_bytes`) | High |
| A03 Injection | Eloquent / bound params; no `DB::raw`/`whereRaw` on input; no `eval`/`shell_exec` on input (`escapeshellarg`); Blade auto-escapes — `{!! !!}` only on sanitized HTML | Critical |
| A05 Misconfiguration | `APP_DEBUG=false` in prod; `.env` not web-served; no directory listing; security headers set | High |
| A06 Vulnerable Components | `composer audit` clean; no abandoned packages; `composer.lock` committed | High |
| A07 Auth/Session Failures | Login rate-limited/throttled; session regenerated on login (fixation); secure+httpOnly cookies; CSRF tokens on state-changing routes | High |
| A08 Integrity Failures | No `unserialize()` on user input (object injection); signed/verified package sources | Critical |
| A09 Logging Failures | No passwords/tokens/PII in logs; auth and access failures logged | Medium |
| A10 SSRF | Outbound URLs from user input validated/allow-listed; no raw `file_get_contents($userUrl)` | High |

Full per-category checklist + grounding query map: [owasp php checklist](php-owasp-checklist.md).

## AI Discipline Rules

- **Evidence or it is not a finding.** Run the tools; cite `file:line` and the OWASP category. No speculative findings.
- **Detect the framework first.** Laravel ships CSRF, hashing, and Blade escaping — confirm they are used, not bypassed, before flagging.
- **Severity reflects exploitability + impact**, not how unusual the pattern looks.
- **Architecture, not here.** Structural/maintainability issues belong to `architecture-checklist` — note and route.
- **Federal/gov context → escalate.** If NIST/FIPS/CUI/DOE applies, run `security-review-federal` after this base review.
