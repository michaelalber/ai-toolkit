# Secure by Design — Principles

This document defines the high-level architectural principles that underpin the `secure-by-design` skill. It synthesizes the **CISA "Secure by Design"** guidance (government/industry standard) with **Domain-Driven Security** (the philosophy that good design eliminates vulnerabilities).

## 1. The CISA Pillars (Industry Standard)

Following the CISA "Secure by Design" guidance, security is not a layer added at the end, but a fundamental property of the system.

### I. Secure Defaults
The system must be secure "out of the box." 
- **No "Opt-in" Security:** Security controls (MFA, encryption, strict validation) must be the default.
- **The Loosening Guide:** Any decision to degrade a secure default for compatibility or usability must be documented in a "Loosening Guide" that explicitly states the risk in plain language.

### II. Class Elimination (Memory & Logic Safety)
Instead of patching individual bugs, we eliminate the *class* of vulnerability.
- **Memory Safety:** Use memory-safe languages (Rust, .NET, Java, Python) by default. If `unsafe` or P/Invoke is required, it must be wrapped in a safety-boundary and fuzzed.
- **Injection Elimination:** Use parameterized queries and auto-escaping templates. String-concatenation for SQL/Commands is a disqualifying design flaw.

### III. Least Privilege & Defense in Depth
Assume a breach will happen.
- **Blast Radius Reduction:** The failure of a single control (e.g., a WAF or a single compromised service account) must not grant full system access.
- **Explicit Trust Boundaries:** Every transition from an external or lower-trust zone to a higher-trust zone must involve explicit validation.

---

## 2. Domain-Driven Security (The Design Approach)

Vulnerabilities are often "shallow design" problems—using primitives where domain types are needed.

### I. Make Illegal States Unrepresentable
Stop using "Primitive Obsession." Use **Domain Primitives** to enforce security invariants at the type level.
- **Wrong:** `string password` (Can be empty, too short, or contain invalid characters).
- **Right:** `Password` type (The constructor validates length and complexity; the type itself guarantees a valid password).
- **Wrong:** `int userAge` (Can be -500).
- **Right:** `Age` type (Ensures the value is within a valid range).

### II. Security as a Concern, Not a Feature
- **Features** address attack vectors (e.g., "Add a Login Page").
- **Concerns** define system-wide invariants (e.g., "Only the resource owner can access their data").
- **Principle:** Satisfy the concern first; the feature is simply the mechanism to implement it.

### III. Reducing Cognitive Distance
The closer the code is to the business domain, the easier it is to spot security gaps. When security logic is hidden in generic "utility" classes or complex middleware, it becomes "invisible" to the developer and prone to omission.

---

## 3. Summary Matrix: From Patching to Design

| Traditional Approach (Reactive) | Secure by Design (Proactive) | Design Mechanism |
|---|---|---|
| Patching an XSS bug | Eliminating XSS as a class | Auto-escaping templates |
| Adding a validation check in the Controller | Making illegal states unrepresentable | Domain Primitives / Value Objects |
| Checking permissions in every method | Enforcing Least Privilege by default | Scope-based Identities / RBAC |
| "I hope the admin doesn't turn this off" | Secure Defaults + Loosening Guide | Hard-coded secure defaults |
| "We'll fix the SQL injection later" | Parameterized queries only | LINQ / Parameterized API |
