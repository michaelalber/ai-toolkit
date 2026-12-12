# Secure by Design — Change Review Checklist

> A companion to `secure-by-design.md`. Run it against every change that touches input handling, data access, auth, configuration, logging, dependencies or deployment.
> The OWASP mapping uses the **OWASP Top 10:2021** categories. Sections A–F come from the CISA guidance. **Section G (stack notes) is an addition**, not from the source.

---

## A. Root cause and class elimination
- [ ] If this is a security fix: is the **CWE/root cause** identified?
- [ ] Were **all sibling code paths** with the same weakness found and fixed?
- [ ] Does the fix use the **shared mechanism**, with no new parallel mitigation?
- [ ] Is there a regression test that covers the **class**, not only the reported input?

## B. Code-level controls
| Check | OWASP 2021 | SSDF |
|---|---|---|
| [ ] All queries parameterized; no string-built SQL or commands | A03 Injection | PW.5.1 |
| [ ] External input validated and sanitized at the trust boundary | A03 Injection | PW.5.1 |
| [ ] Output rendered through auto-escaping templates; any raw-HTML bypass justified | A03 Injection (XSS) | PW.5.1 |
| [ ] No new memory-unsafe code (or it is wrapped, fuzzed and justified) | A04 Insecure Design | PW.6.1 |
| [ ] Least privilege for the code's own identities, service accounts and DB users | A01 Broken Access Control | — |
| [ ] Failure of this control does not compromise the whole system (defense in depth) | A04 Insecure Design | — |
| [ ] TLS on every network hop; no weak protocols or ciphers enabled | A02 Cryptographic Failures | — |
| [ ] Keys and secrets in managed or hardware-backed storage, never in source | A02 Cryptographic Failures | — |

## C. Secure-by-default behavior
| Check | OWASP 2021 |
|---|---|
| [ ] No universal default credentials in installers, seeds or images | A07 Auth Failures |
| [ ] Password policy: minimum length plus breached-password rejection | A07 Auth Failures |
| [ ] MFA opt-out for privileged accounts; admins nagged until enrolled | A07 Auth Failures |
| [ ] SSO (OIDC/SAML) available without a paid tier | A07 Auth Failures |
| [ ] New authorization paths enforce RBAC/ABAC; default role is least-privileged | A01 Broken Access Control |
| [ ] New settings default to secure; a setting was added only if it was truly needed | A05 Security Misconfiguration |
| [ ] Unsafe states raise repeated, actionable admin alerts | A05 Security Misconfiguration |
| [ ] Legacy or insecure options are deprecated, not added; an upgrade path exists | A05 / A02 |
| [ ] Any loosening of a default is documented in a **loosening guide**, with its risk in plain language | A05 Security Misconfiguration |

## D. Logging
| Check | OWASP 2021 |
|---|---|
| [ ] Security events logged **by default** (auth, authz decisions, admin and config changes, data export) | A09 Logging & Monitoring Failures |
| [ ] Entries carry a UTC timestamp, actor, action, target, outcome and correlation ID | A09 |
| [ ] Logs reachable through an API or export suitable for SIEM ingestion | A09 |
| [ ] No secrets or sensitive payloads in logs; log integrity and retention defined | A09 / A02 |

## E. Dependencies and supply chain
| Check | OWASP 2021 |
|---|---|
| [ ] New dependency vetted (maintenance, provenance, known vulnerabilities) | A03 / A06 | PW.4.1 |
| [ ] Versions pinned and lockfile committed; build is reproducible | A08 Software & Data Integrity Failures | PS.3.2 |
| [ ] SBOM updated | A06 / A08 | PS.3.2 |
| [ ] Build and CI changes don't weaken pipeline integrity | A08 | — |

## F. Pipeline
- [ ] If this is a security fix: is the **CWE/root cause** identified?
- [ ] SAST passes; findings fixed at root cause, not suppressed (PW.7.2)
- [ ] DAST covers new endpoints (PW.8.2)
- [ ] Peer review done (PW.7.1)
- [ ] Threat model updated if trust boundaries, data flows or default-on features changed (A04)

---

## G. Stack notes (addition — not from the CISA source)

### .NET / EF Core
- Safe: LINQ, `FromSql` / `FromSqlInterpolated` and `ExecuteSql` / `ExecuteSqlInterpolated`, which parameterize interpolated values.
- Flag: `FromSqlRaw` / `ExecuteSqlRaw` given **concatenated or pre-formatted** strings. They are safe only with explicit `DbParameter`s or placeholders.
- Dapper: always pass a parameter object. Never interpolate.
- Flag `unsafe` blocks, P/Invoke and `Marshal.*` as memory-safety review points.
- Error responses (RFC 9457 problem details): no stack traces, SQL or internal identifiers in production `detail` fields.
- Lock dependencies: `packages.lock.json` with `RestoreLockedMode=true` in CI.
- Timestamps: `DateTimeOffset.UtcNow` in log and audit records.

### Blazor / Razor
- Razor encodes output by default. **`MarkupString`** and `@((MarkupString)...)` bypass encoding, flag them.

### React
- JSX escapes text by default. Flag **`dangerouslySetInnerHTML`** and user-controlled `href` / `src` (`javascript:` URLs).
- pnpm: `--frozen-lockfile` in CI. Commit `pnpm-lock.yaml`.

### Air-gapped / offline environments
Several practices in the source **assume internet or SaaS access**. Adapt them as follows:
- *Field tests via telemetry* and *SIEM/SOAR vendor co-testing* $\to$ replace with in-enclave log review against the local SIEM, if one exists.
- *Publish laised CVEs, SBOMs and transparency reports* $\to$ produce the artifacts locally. Publication is an org decision.
- *Breached-password lists* $\to$ need an offline corpus loaded into the enclave, the check gets dropped and documented as so.
- *SBOM and SAST tooling* $\to$ choose tools that run fully offline against the lockfile. Confirm that inside the target environment before committing to them.
