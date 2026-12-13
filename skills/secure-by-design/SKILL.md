---
name: secure-by-design
audience: team
description: >
  Enforces "Secure by Design" principles during feature development and change review. 
  Use when reviewing changes that touch input handling, auth, data access, or deployment, 
  or when designing new system boundaries. It provides the authoritative Change Review 
  Checklist for every PR.
  Do NOT use for a full audit of a codebase — use the matching security-review skill for the language.
---

# Secure by Design

> "Security is not a feature; it is a property of the system."

## Core Philosophy

Security is an architectural constraint, not a checklist at the end of the cycle. We eliminate entire classes of vulnerabilities by choosing shared mechanisms over parallel mitigations.

**Non-Negotiable Constraints:**
1. **Class Elimination > Patching.** Every security fix must identify the root cause and eliminate the vulnerability class across all sibling paths.
2. **Zero-Trust at Boundaries.** All external input is untrusted. Validation and sanitization happen at the trust boundary, not just at the use point.
3. **Secure by Default.** Systems must be secure without configuration. Loosening a default requires a documented "Loosening Guide" explaining the risk.
4. **Defense in Depth.** The failure of a single control (e.g., WAF) must not compromise the entire system.

## Workflow

`DETECT → ANALYZE → VERIFY → GATE`.

```
DETECT      Identify changes touching trust boundaries, auth, data access, config, or dependencies.

ANALYZE     Apply the Change Review Checklist (references/change-review-checklist.md) to the 
            proposed implementation.

VERIFY      Check for class elimination: if this is a fix, ensure sibling paths are also patched 
            and a regression test for the CLASS exists.

GATE        Final sign-off: all "Must" items in the checklist are checked. No "Danger" patterns 
            (e.g., dangerouslySetInnerHTML, FromSqlRaw) exist without explicit justification.
```

## State Block

<secure-by-design-state>
- Change Scope: [Input/Auth/Data/Config/Deps/Deploy]
- Checklist Status: [Pending/Reviewing/Complete]
- Class Elimination Verified: [Yes/No/NA]
- Loosening Guide Needed: [Yes/No]
</secure-by-design-state>

## Output Template

Pointers to authoritative guides:
- **Change Review Checklist**: [change-review-checklist.md](references/change-review-checklist.md)
- **Secure-by-Design Principles**: [secure-by-design.md](references/secure-by-design.md) (placeholder)

## Integration with Other Skills

| Skill | Relationship |
|---|---|
| `dotnet-security-review` / `python-security-review` / `php-security-review` / `rust-security-review` / `react-security-review` / `vue-security-review` | The deep-dive audit. `secure-by-design` is the per-change gate. |
| `security-review-federal` | Adds regulatory overlays (NIST/FIPS) to the design gate. |
| `oss-vetting` | The authoritative process for the "Dependencies" section of the checklist. |
| `supply-chain-audit` | Provides the evidence for SBOM and provenance checks. |
