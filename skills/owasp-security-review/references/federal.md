# Federal mode — owasp-security-review

Load this when the system is federal (DOE, DOD, national lab, FISMA/ATO, CUI). Moved from the
former `security-review-federal` skill; the FIPS table was corrected in the move.

## Core Philosophy

This is a **language-agnostic federal overlay**, not a standalone review. It assumes the OWASP Top 10
baseline has already been covered by this skill's base review (`references/<lang>.md` for .NET, Python,
PHP or React) and adds the regulatory, cryptographic, and procedural requirements of U.S. federal systems —
particularly DOE and national-laboratory environments.

**Non-negotiables:**
1. **Base review first, always.** Run the base OWASP review for the stack; OWASP coverage is a prerequisite. A federal review that skips the baseline is incomplete.
2. **NIST SP 800-53 Rev 5 is the framework.** Every finding maps to a control family (AC, IA, SC, AU, SI, …).
3. **Compliance is legally binding.** FISMA, FIPS, EO 14028 — gaps can revoke an ATO. Findings are POA&M entries, not suggestions.

## Workflow

Shared skeleton: `CONFIRM BASE → MAP → ASSESS → REPORT`.

```
CONFIRM BASE   Verify the base OWASP review ran and its findings are available. If not, run it first.

MAP            Map every base finding to its NIST SP 800-53 control family (references/federal-nist-800-53-mapping.md).
               Assign a FIPS 199 impact level (Low/Moderate/High) by data sensitivity.

ASSESS         Apply the four federal dimensions below; each gap is a new finding with a control ID.

REPORT         Emit the POA&M (references/federal-poam-template.md) + federal executive summary with impact levels.
```

## Federal Dimensions

| Dimension | What to verify | Control family |
|---|---|---|
| **NIST 800-53 mapping** | Every finding cites the control it violates; missing controls flagged | AC · IA · SC · AU · SI · CM |
| **FIPS 140-3 crypto** | Only modules with an active CMVP validation (140-3; 140-2 certificates are historical) and approved algorithms for security functions (per-language table below); no MD5/SHA1/DES; approved RNG | SC-13 |
| **CUI handling** | CUI not in logs, dev/test data, or error output; encrypted in transit (TLS 1.2+) and at rest; access-controlled (references/federal-cui-handling.md) | MP · SC · AC |
| **EO 14028 supply chain** | SBOM produced; dependencies provenance-checked; signed artifacts | SR · SA |
| **DOE Order 205.1D** | DOE cybersecurity program requirements where applicable (205.1D, approved 2024-04-30, cancels 205.1C Chg 1, which replaced 205.1B; confirm the current revision with the site's cyber office) (references/federal-doe-cybersecurity.md) | PM |

### FIPS 140-3 crypto — per-language approved usage

FIPS is about the **validated module**, not the library name: the calls below are compliant only when
they run on a FIPS-validated module (OS/OpenSSL provider in FIPS mode). Check the CMVP certificate.

| Language | Use (with a validated module underneath) | Not FIPS-approved — avoid for security functions |
|----------|----------------------|------------------------------|
| **.NET** | `System.Security.Cryptography` over CNG (Windows) or OpenSSL (Linux) in FIPS mode; `Aes`, `SHA256+`, `Rfc2898DeriveBytes.Pbkdf2` (SHA-256) for passwords, `RandomNumberGenerator` | `MD5`, `SHA1`, `DES`, `TripleDES` (encryption), `DSA` (signing), third-party Argon2/bcrypt |
| **Python** | `cryptography` on a FIPS-mode OpenSSL; `hashlib` SHA-256+; `hashlib.pbkdf2_hmac` (SHA-256) for passwords; `secrets`/`os.urandom` | `hashlib.md5/sha1` for security, `random` for tokens, bcrypt/Argon2 (not FIPS-approved) |
| **PHP** | `openssl_*` with AES-GCM on a FIPS-mode OpenSSL; `hash_pbkdf2('sha256', …)` for passwords; `random_bytes` | `sodium_*` (libsodium is not FIPS-validated), `password_hash` with Argon2id or bcrypt (not FIPS-approved), `md5`, `sha1`, `mcrypt`, `mt_rand`/`uniqid` |
| **React (TS)** | Do crypto **server-side** behind FIPS-validated TLS; `crypto.getRandomValues` / Web Crypto only for non-secret nonces; tokens in httpOnly cookies | any client-side encryption/hashing as a security control, `Math.random` for tokens, secrets shipped in the bundle (`VITE_`/`NEXT_PUBLIC_`) |

Deeper FIPS module/algorithm detail: [FIPS crypto requirements](references/federal-fips-crypto.md).

## Output Template

Federal executive templates: [federal executive templates](references/federal-executive-templates.md).

```markdown
## Federal Security Review — [System]
**Base review**: [owasp-security-review, stack, date] · **Categorization (FIPS 199)**: [Low/Moderate/High]
**Frameworks**: NIST SP 800-53 Rev 5 · FIPS 140-3 · EO 14028 · DOE 205.1D

### Executive Summary
[Posture vs ATO. The most serious compliance gap in plain language. Recommendation.]

### POA&M (Plan of Action & Milestones)
| ID | Weakness | NIST Control | Severity | Impact | Remediation | Milestone |
|----|----------|--------------|----------|--------|-------------|-----------|
| P-01 | [finding] | SC-13 | High | Moderate | [fix] | [date] |
```

Full POA&M format: [POA&M template](references/federal-poam-template.md).

## AI Discipline Rules

- **Never run alone.** If the base OWASP review has not been performed, run it first — this overlay maps and extends it; it does not replace OWASP coverage.
- **Every finding gets a control ID.** "Weak crypto" is not a federal finding; "SC-13 violation: SHA1 used for token signing at `auth.py:88`" is.
- **FIPS is about validated modules, not just strong algorithms.** AES in a non-validated library is still a FIPS gap in a federal context.
- **CUI is the high-stakes data class.** Treat any CUI in logs, test fixtures, or error output as a Critical finding.
