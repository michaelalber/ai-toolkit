# react-security-review — operating guide

Depth relocated from SKILL.md; load it when the Workflow points here.

## Core Values

| # | Value | What it means |
|---|-------|---------------|
| 1 | **Validate at boundaries** | Every external input (URL params, `postMessage`, API responses) validated/typed before use; never trust client-controlled data — even your own API's response shapes. |
| 2 | **No raw HTML from untrusted data** | Output is escaped by default (JSX does this); the raw-HTML escape hatch is sanitized or never fed user data. |
| 3 | **Secrets out of the bundle** | No API keys/tokens in client code; only intentionally-public `VITE_`/`NEXT_PUBLIC_` values shipped; everything else stays server-side. |
| 4 | **Authn/authz is server-enforced** | The client never *decides* authorization — it only reflects it. Route guards are UX, not security; the API enforces. |
| 5 | **Least privilege & safe defaults** | Minimal scopes; safe link/target defaults; fail closed on missing data. |
| 6 | **Protect data in transit & at rest** | TLS only; tokens in memory or httpOnly cookies, not `localStorage`; no PII/tokens in logs or analytics. |
| 7 | **Dependencies pinned & audited** | Lockfile committed; `npm audit` / Snyk in CI; transitive CVEs reviewed (the npm tree is deep). |
| 8 | **Evidence-based, graded findings** | Every finding cites `file:line` + OWASP category + severity; report is graded and manager-readable. |

## React Threat Checklist (language-specific)

| OWASP (2025) | React / front-end check | Severity signal |
|---|---|---|
| A01 Broken Access Control | Authorization enforced by the API, not just hidden routes/buttons; no sensitive data fetched then client-side filtered; no IDOR via predictable IDs in client calls | Critical |
| A02 Cryptographic Failures | Tokens not in `localStorage` (XSS-readable) — prefer httpOnly cookies or memory; no home-rolled crypto in the client; HTTPS-only links | High |
| A03 Injection (XSS) | JSX auto-escaping intact; the raw-HTML escape hatch (`dangerously…InnerHTML`) only on sanitized HTML (DOMPurify); no `href={userUrl}`/`src=` allowing `javascript:`; no dynamic code evaluation (`eval`, the `Function` constructor, injected `<script>`) on input | Critical |
| A04 Insecure Design | `target="_blank"` paired with `rel="noopener noreferrer"`; `postMessage` handlers check `event.origin`; no trust of `window.name`/referrer | High |
| A05 Misconfiguration | Content-Security-Policy present; source maps not shipped to prod (or access-controlled); no `*` CORS reliance; React dev build not served in prod | High |
| A06 Vulnerable Components | `npm audit` clean; lockfile committed; no abandoned/unmaintained UI deps; no `latest` ranges | High |
| A07 Auth/Session Failures | Login flows rate-limited server-side; tokens cleared on logout; no long-lived tokens in storage; refresh handled securely | High |
| A08 Integrity Failures | Third-party `<script>`/CDN tags use SRI (`integrity`); no untrusted dynamic import of attacker-controlled URLs | High |
| A09 Logging Failures | No tokens/PII sent to client analytics/error trackers (scrub before Sentry/GA); no secrets in `console.log` | Medium |
| A10 SSRF / Open Redirect | Redirect targets from query params allow-listed (no `location.href = params.get('next')`); image/iframe `src` from user input validated | High |

Full per-category checklist + grounding query map: [owasp react checklist](references/owasp-react-checklist.md).

## AI Discipline Rules

- **Evidence or it is not a finding.** Run the tools; cite `file:line` and the OWASP category. No speculative findings.
- **Detect the framework first.** React escapes JSX by default and Next.js adds headers/CSP options — confirm the safe defaults are used, not bypassed, before flagging.
- **Client guards are UX, not security.** A hidden admin route is never a control; the finding is the *missing server-side check*, not the visible button.
- **Severity reflects exploitability + impact**, not how unusual the pattern looks. XSS that reads a `localStorage` token is Critical; a missing `rel="noopener"` is Low/Medium.
- **Architecture, not here.** Structural/maintainability issues belong to `react-architecture-checklist` — note and route.
- **Federal/gov context → escalate.** If NIST/FIPS/CUI/DOE applies, run `security-review-federal` after this base review.
