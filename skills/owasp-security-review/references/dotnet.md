# .NET — owasp-security-review language file

Load this after DETECT finds a `.csproj` / `.sln` / `packages.config`. Deeper files (load on demand):
[dotnet-security-checklist.md](dotnet-security-checklist.md) (full per-category checklist) ·
[dotnet-owasp-top-10.md](dotnet-owasp-top-10.md) (OWASP detail + grounding query map) ·
[dotnet-telerik-security.md](dotnet-telerik-security.md) (Telerik specifics) ·
[dotnet-executive-summary.md](dotnet-executive-summary.md) (executive summary templates).

## Language constraints

1. **Run the vulnerable-package scan** — cite `file:line` and the OWASP category
2. **Detect the framework first** — WebForms (ViewState, `LosFormatter`) and modern ASP.NET Core have different threat surfaces; .NET Framework 4.x is also an EOL-risk finding
3. **Always run the Telerik section when Telerik is detected** — Unpatched RadAsyncUpload is a remote code execution risk

## DETECT / SCAN

```
DETECT     Framework (.NET version / .NET Framework 4.x), app model (MVC/Razor/Blazor/API/WebForms),
           Telerik usage, and the data stores / external calls in scope.

SCAN       Walk the .NET Threat Checklist below, one OWASP category at a time. Gather evidence:
             dotnet list package --vulnerable --include-transitive   # known CVEs
             grep -rn "BinaryFormatter\|new SqlCommand(\"\|FromSqlRaw\|Html.Raw\|ValidateAntiForgeryToken"
```

State `detected:` fields: `[framework | app model | telerik:y/n | data stores]`

## Report header

```markdown
## Security Review: [project] (.NET)
**Framework**: [version] | **App model**: [MVC/Blazor/API/WebForms] | **Risk grade**: [A–F]
```

Grade **F**: systemic (injection + secrets in code + broken access control).

Companions: `architecture-checklist` (.NET) for structure/maintainability — run first for context; `supply-chain-audit` for deeper dependency/CVE and license analysis.

## Core Values

| # | Value | What it means |
|---|-------|---------------|
| 1 | **Validate at boundaries** | Every external input validated and typed at the edge (model validation/FluentValidation); never trust client data. |
| 2 | **Parameterized queries only** | No string-concatenated SQL; EF Core / parameterized ADO.NET everywhere. |
| 3 | **Secrets out of code** | No hardcoded secrets; user-secrets / Key Vault / env; never logged. |
| 4 | **Authn/authz at every boundary** | `[Authorize]` / policy checks server-side at each trust boundary; deny by default. |
| 5 | **Least privilege & safe defaults** | Minimal permissions; secure defaults; fail closed. |
| 6 | **Protect data in transit & at rest** | No sensitive data (passwords, tokens, PII) in logs; HTTPS/HSTS; encryption at rest. |
| 7 | **Dependencies pinned & audited** | Versions pinned; `dotnet list package --vulnerable` in CI; supply chain reviewed. |
| 8 | **Evidence-based, graded findings** | Every finding cites `file:line` + OWASP category + severity; report is graded and manager-readable. |

## .NET Threat Checklist (language-specific)

| OWASP (2025) | .NET check | Severity signal |
|---|---|---|
| A01 Broken Access Control | `[Authorize]`/policies on every protected endpoint; object-level checks (no IDOR); anti-forgery on state changes | Critical |
| A02 Cryptographic Failures | `Aes`/`SHA256+` via `System.Security.Cryptography`; `RandomNumberGenerator` for tokens; no MD5/SHA1/DES for security; ASP.NET Identity for passwords | High |
| A03 Injection | EF Core / parameterized queries; no string-concatenated SQL, no `FromSqlRaw` on input; encoded Razor output, no untrusted `Html.Raw` | Critical |
| A04 Insecure Design / Deserialization | No `BinaryFormatter`/`LosFormatter`/insecure `JSON.NET TypeNameHandling`; ViewState MAC enabled (WebForms) | Critical |
| A05 Misconfiguration | Custom errors on; debug off in prod; HSTS; secure cookie flags; CORS locked down | High |
| A06 Vulnerable Components | `dotnet list package --vulnerable` clean; EOL framework flagged; no abandoned packages | High |
| A07 Auth Failures | Anti-forgery tokens; lockout/throttling on login; secure session/JWT handling | High |
| A09 Logging Failures | No passwords/tokens/PII in logs; auth and access failures logged | Medium |
| **Telerik (when detected)** | Patched Telerik version (CVE-2019-18935 RadAsyncUpload etc.); upload handlers locked down; encryption keys rotated | Critical |

Full per-category checklist: [dotnet security checklist](dotnet-security-checklist.md) · OWASP detail + grounding query map: [owasp top 10](dotnet-owasp-top-10.md) · Telerik specifics: [telerik security](dotnet-telerik-security.md).

## AI Discipline Rules

- **Evidence or it is not a finding.** Run the vulnerable-package scan; cite `file:line` and the OWASP category. No speculative findings.
- **Detect the framework first.** WebForms (ViewState, `LosFormatter`) and modern ASP.NET Core have different threat surfaces; .NET Framework 4.x is also an EOL-risk finding.
- **Always run the Telerik section when Telerik is detected.** Unpatched RadAsyncUpload is a remote code execution risk.
- **Architecture, not here.** Structural/maintainability issues belong to `architecture-checklist` — note and route.
- **Federal/gov context → escalate.** If NIST/FIPS/CUI/DOE applies, run `security-review-federal` after this base review.
