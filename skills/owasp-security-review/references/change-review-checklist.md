# Secure by Design — Change Review Checklist

## Contents

- A. Root cause and class elimination
- B. Code-level controls
- C. Secure-by-default behavior
- D. Logging and alerting
- E. Dependencies and supply chain
- F. Pipeline
- G. OWASP 2025 areas the CISA source doesn't cover (addition)
- H. Stack notes (addition — not from the CISA source)

> A companion to `secure-by-design.md`. Run it against every change that touches input handling, data access, auth, configuration, error handling, logging, dependencies or deployment.
> The OWASP mapping uses the **OWASP Top 10:2025** categories (listed below). Sections A–F come from the CISA guidance. **Sections G and H are additions**, not from the CISA source.

### OWASP Top 10:2025 reference
| ID | Category | 2021 equivalent |
|---|---|---|
| A01 | Broken Access Control | A01; now also covers SSRF (was A10:2021) |
| A02 | Security Misconfiguration | A05 |
| A03 | Software Supply Chain Failures | Broader version of A06 Vulnerable & Outdated Components |
| A04 | Cryptographic Failures | A02 |
| A05 | Injection (includes XSS, SQLi) | A03 |
| A06 | Insecure Design | A04 |
| A07 | Authentication Failures | A07 (renamed) |
| A08 | Software or Data Integrity Failures | A08 |
| A09 | Security Logging & Alerting Failures | A09 (renamed: monitoring → alerting) |
| A10 | Mishandling of Exceptional Conditions | **New** |

---

## A. Root cause and class elimination
- [ ] If this is a security fix: is the **CWE/root cause** identified?
- [ ] Were **all sibling code paths** with the same weakness found and fixed?
- [ ] Does the fix use the **shared mechanism**, with no new parallel mitigation?
- [ ] Is there a regression test that covers the **class**, not just the reported input?

## B. Code-level controls
| Check | OWASP 2025 | SSDF |
|---|---|---|
| [ ] All queries parameterized; no string-built SQL or commands | A05 Injection | PW.5.1 |
| [ ] External input validated and sanitized at the trust boundary | A05 Injection | PW.5.1 |
| [ ] Output rendered through auto-escaping templates; any raw-HTML bypass justified | A05 Injection (XSS) | PW.5.1 |
| [ ] No new memory-unsafe code (or it is wrapped, fuzzed and justified) | A06 Insecure Design | PW.6.1 |
| [ ] Least privilege for the code's own identities, service accounts and DB users | A01 Broken Access Control | — |
| [ ] Failure of this control does not compromise the whole system (defense in depth) | A06 Insecure Design | — |
| [ ] TLS on every network hop; no weak protocols or ciphers enabled | A04 Cryptographic Failures | — |
| [ ] Keys and secrets in managed or hardware-backed storage, never in source | A04 Cryptographic Failures | — |

## C. Secure-by-default behavior
| Check | OWASP 2025 |
|---|---|
| [ ] No universal default credentials in installers, seeds or images | A07 Authentication Failures |
| [ ] Password policy: minimum length plus breached-password rejection | A07 Authentication Failures |
| [ ] MFA opt-out for privileged accounts; admins nagged until enrolled | A07 Authentication Failures |
| [ ] SSO (OIDC/SAML) available without a paid tier | A07 Authentication Failures |
| [ ] New authorization paths enforce RBAC/ABAC; default role is least-privileged | A01 Broken Access Control |
| [ ] New settings default to secure; a setting was added only if it was truly needed | A02 Security Misconfiguration |
| [ ] Unsafe states raise repeated, actionable admin alerts | A02 Security Misconfiguration |
| [ ] Legacy or insecure options are deprecated, not added; an upgrade path exists | A02 / A04 |
| [ ] Any loosening of a default is documented in a **loosening guide**, with its risk in plain language | A02 Security Misconfiguration |

## D. Logging and alerting
| Check | OWASP 2025 |
|---|---|
| [ ] Security events logged **by default** (auth, authz decisions, admin and config changes, data export) | A09 Logging & Alerting Failures |
| [ ] Entries carry a UTC timestamp, actor, action, target, outcome and correlation ID | A09 |
| [ ] Logs reachable through an API or export suitable for SIEM ingestion | A09 |
| [ ] High-signal events (repeated auth failures, privilege changes, MFA disabled) can **raise an alert**, not just a log line | A09 |
| [ ] No secrets or sensitive payloads in logs; log integrity and retention defined | A09 / A04 |

## E. Dependencies and supply chain
| Check | OWASP 2025 | SSDF |
|---|---|---|
| [ ] New dependency vetted (maintenance, provenance, known vulnerabilities) | A03 Supply Chain Failures | PW.4.1 |
| [ ] Versions pinned and lockfile committed; build is reproducible | A03 / A08 Integrity Failures | PS.3.2 |
| [ ] SBOM updated | A03 | PS.3.2 |
| [ ] Build and CI changes don't weaken pipeline integrity (runners, secrets, artifact signing) | A03 / A08 | — |

## F. Pipeline
- [ ] SAST passes; findings fixed at root cause, not suppressed (PW.7.2)
- [ ] DAST covers new endpoints (PW.8.2)
- [ ] Peer review done (PW.7.1)
- [ ] Threat model updated if trust boundaries, data flows or default-on features changed (A06)

---

## G. OWASP 2025 areas the CISA source doesn't cover (addition)

The CISA guidance predates the 2025 list and does not deal with these directly. They're included so that coverage across all ten categories is complete.

| Check | OWASP 2025 |
|---|---|
| [ ] Errors in authn, authz, validation or crypto paths **fail closed** (deny), never fail open | A10 Exceptional Conditions |
| [ ] Exceptions are caught at a defined boundary; no swallowed exceptions that leave state half-applied (use transactions or compensation) | A10 |
| [ ] Error responses leak no stack traces, SQL, file paths or internal IDs | A10 / A02 |
| [ ] Resource exhaustion handled: timeouts, size limits, rate limits, bounded retries | A10 |
| [ ] Outbound requests to user-influenced URLs or hosts are allowlisted (SSRF) | A01 Broken Access Control |

---

## H. Stack notes (addition — not from the CISA source)

### .NET / EF Core
- Safe: LINQ, `FromSql` / `FromSqlInterpolated` and `ExecuteSql` / `ExecuteSqlInterpolated`, which parameterize interpolated values.
- Flag: `FromSqlRaw` / `ExecuteSqlRaw` given **concatenated or pre-formatted** strings. They are safe only with explicit `DbParameter`s or placeholders.
- Dapper: always pass a parameter object. Never interpolate.
- Flag `unsafe` blocks, P/Invoke and `Marshal.*` as memory-safety review points.
- Error responses (RFC 9457 problem details): no stack traces, SQL or internal identifiers in production `detail` fields. Use a global exception handler that maps to problem details and logs the full exception server-side (A10).
- Authorization handlers and policies: an exception inside a handler must lead to a deny, never a pass-through (A10).
- Lock dependencies: `packages.lock.json` with `RestoreLockedMode=true` in CI.
- Timestamps: `DateTimeOffset.UtcNow` in log and audit records.
- `HttpClient` calls built from user input: validate against a host allowlist (A01/SSRF).

### Blazor / Razor
- Razor encodes output by default. **`MarkupString`** and `@((MarkupString)...)` bypass encoding, so flag them.

### React
- JSX escapes text by default. Flag **`dangerouslySetInnerHTML`** and user-controlled `href` / `src` (`javascript:` URLs).
- Error boundaries: show a generic message; never render raw error objects or server `detail` strings to users (A10).
- pnpm: `--frozen-lockfile` in CI. Commit `pnpm-lock.yaml`.

### Air-gapped / offline environments
Several practices in the source **assume internet or SaaS access**. Adapt them as follows:
- *Field tests via telemetry* and *SIEM/SOAR vendor co-testing* $\rightarrow$ replace with in-enclave log review against the local SIEM, if one exists.
- *Publishing CVEs, SBOMs and transparency reports* $\rightarrow$ produce the artifacts locally. Publication is an org decision.
- *Breached-password lists* $\rightarrow$ need an offline corpus loaded into the enclave, or the check gets dropped and documented as such.
- *SBOM and SAST tooling* $\rightarrow$ choose tools that run fully offline against the lockfile. Confirm that inside the target environment before committing to them.
