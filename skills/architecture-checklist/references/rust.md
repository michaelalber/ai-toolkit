# Rust — architecture checklist

Load this after DETECT finds `Cargo.toml`. Deeper files, on demand:
[clippy configuration](rust-clippy-configuration.md) · [review checklist](rust-review-checklist.md).

## Core Values (Rust)

| # | Value | What it means |
|---|-------|---------------|
| 1 | **Evidence over opinion** | Every finding cites `file:line` and the offending pattern. "Overuses clone" is not a finding; "`handlers/order.rs:47` clones a `Vec<OrderItem>` that could be borrowed" is. |
| 2 | **Feature cohesion** | Organized by business capability, not technical layer. Cross-feature coupling is a violation. |
| 3 | **Dependencies point inward** | Domain logic does not depend on I/O or framework crates. Boundaries are explicit (`pub(crate)` by default). |
| 4 | **Explicit error handling** | Failures handled at the right layer; no silent swallowing; errors carry diagnostic context. |
| 5 | **Config & secrets hygiene** | No hardcoded secrets; configuration injected, not reached for globally; secrets from env / secret-manager. |
| 6 | **Tests gate change** | Untested code is a finding; high-risk modules without tests are prioritized. |

## DETECT / SCAN (Rust)

```
DETECT     Rust edition (Cargo.toml `edition`), async runtime (Tokio/async-std/none), and structure
           (workspace vs single crate). Record findings; edition changes what is idiomatic.

SCAN       Run the Rust Checklist below section by section. Gather evidence with tooling:
             cargo clippy -- -D warnings   # baseline — must pass before the checklist
             cargo audit                   # CVEs in the dependency tree
             grep -rn "unsafe" src/        # enumerate unsafe blocks for the audit
           Every violation becomes a finding with file:line and a severity (critical/high/medium/low).

RECOMMEND  Edition-gate every recommendation.
```

State block `detected:` field: `[edition | runtime | workspace/single | tests:yes/no]`

## Report specifics (Rust)

```markdown
## Architecture Checklist: [crate] (Rust)
**Edition**: [2015/2018/2021/2024] | **Runtime**: [Tokio/async-std/none] | **Tests**: [yes/no]

Sections: Ownership / Traits / Errors / unsafe / Boundaries / Async / Tests

**`unsafe` audit**: | location | SAFETY comment | quality | risk |
```

Recommendation column is an **edition-gated** fix. **F** examples: unjustified `unsafe`, runtime
conflict, library `.unwrap()` everywhere.

Language companions: `rust-feature-slice` (correct pattern when the checklist flags structural violations).

## Rust Checklist (language-specific)

| # | Check | Severity |
|---|-------|----------|
| 1 | **Ownership discipline** — no `.clone()`/`.to_owned()` where a borrow suffices; `Rc`/`Arc` only for genuine shared ownership | High |
| 2 | **Trait coherence** — trait impls have clear semantic purpose; no "marker-trait soup" to satisfy generic bounds | Medium |
| 3 | **Error handling** — `thiserror` for library errors, `anyhow` for application; no `.unwrap()`/`.expect()` outside `#[cfg(test)]`; consistent `?` | High |
| 4 | **`unsafe` justification** — every `unsafe` block carries a correct `// SAFETY:` comment; blocks without one are automatic High findings | Critical |
| 5 | **Crate boundary hygiene** — `pub(crate)` is the default; `pub` is a deliberate API decision; internal types do not leak | High |
| 6 | **Async runtime consistency** — exactly one runtime per binary; no blocking calls (`std::thread::sleep`, sync I/O) inside `async fn` | High |
| 7 | **Dependency discipline** — `cargo audit` clean; `cargo deny` for licenses/duplicates; minimal version constraints | Medium |
| 8 | **Test organization** — unit tests in `#[cfg(test)]`, integration tests in `tests/`; behavioral, not structure-coupled | High |

Clippy config: [clippy configuration](rust-clippy-configuration.md). Full section-by-section list (with the `unsafe` audit table) + grounding query map: [review checklist](rust-review-checklist.md).

## AI Discipline Rules

- **Clippy must pass first.** `cargo clippy -- -D warnings` is the baseline; report failures before the architectural checklist.
- **Evidence or it is not a finding.** Cite `file:line`; show the grep/clippy output. Never grade on vibes.
- **Edition-gate recommendations.** Do not flag 2015-era patterns in a 2015 crate, or suggest 2024-edition idioms (e.g. RPIT lifetime capture, unsafe-attribute syntax) for an older edition.
- **Architecture, not security.** Memory-safety-as-vulnerability and crypto findings belong to `owasp-security-review` — note them and route there.
