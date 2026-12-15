# Rust Migration Path (C/C++ → Rust, Rust modernization)

Entry file for the Rust stack of `modernization-analyzer`. Load it at the end of DETECT, before SCAN.

**Deeper files (load on demand):** `rust-assessment-principles.md` (10 domain principles, KB lookup map,
anti-pattern catalog) · `rust-discipline-and-recovery.md` (AI discipline rules + error recovery) ·
`rust-migration-risk-matrix.md` (scoring dimensions + per-scenario detail) · `rust-ffi-patterns.md`
(FFI mechanics for C/C++ rewrites) · `rust-output-templates.md` (REPORT templates).

> "Rust's FFI is the seam. Rewrite module by module, behind a C ABI, with tests on both sides."
> -- C/C++ to Rust Migration Principle

## Context

Rust migration analysis covers two distinct contexts:

**Context A: C/C++ → Rust Rewrite**
The FFI boundary is the migration seam. The strangler fig pattern applies: rewrite one module at a time, expose it through a C ABI, and let the C/C++ codebase call the Rust implementation. The C/C++ side does not know it is calling Rust. Tests run against the C/C++ behavior before rewriting; the same tests run against the Rust implementation after. When all modules are rewritten, the C/C++ wrapper is removed.

**Context B: Rust Modernization**
Edition upgrades (2015→2018→2021→2024) are largely mechanical — `cargo fix --edition` handles most of the work. Crate replacements require API compatibility analysis. Sync-to-async migration requires introducing a Tokio runtime and converting function signatures throughout the call chain.

Do not use this path when the codebase is already current stable Rust with no legacy.

**Rust-specific constraints:**
- **Characterization tests before rewriting** — for C/C++ rewrites, characterization tests against the existing behavior must exist before any Rust code is written.
- **Incremental migration only** — no big-bang rewrites. Every migration step must be independently deployable and reversible.
- **FFI safety is explicit** — every `extern "C"` boundary must be documented with the invariants that make it safe.
- **Edition upgrades are mechanical** — `cargo fix --edition` handles most of the work. Manual intervention is required only for the cases it cannot handle.

## Workflow

```
SCAN (understand the current state)
    [ ] Identify migration context: C/C++ rewrite OR Rust modernization
    [ ] Count lines of code by category (pure Rust, unsafe, FFI, tests)
    [ ] Run: cargo outdated (for Rust modernization)
    [ ] Run: cargo audit (for Rust modernization)
    [ ] Run: grep -rn "unsafe\|extern" src/ (for FFI analysis)
    [ ] Measure test coverage: cargo tarpaulin or cargo llvm-cov
    [ ] Identify Rust edition (for modernization)
    [ ] Identify async runtime (for async migration)

ASSESS (risk scoring)
    [ ] Score each migration scenario by: Effort, Risk, Blocker potential
        (scoring dimensions + per-scenario detail: rust-migration-risk-matrix.md)
    [ ] Identify dependencies between migration steps
    [ ] Identify the critical path
    [ ] Identify quick wins (low effort, high value)

PLAN (phased migration)
    [ ] Define migration phases in dependency order
    [ ] For each phase: scope, effort estimate, risk, success criteria
    [ ] Define rollback plan for each phase
    [ ] Identify test requirements for each phase
    [ ] For C/C++ rewrites, ground FFI mechanics in rust-ffi-patterns.md

REPORT  (templates: rust-output-templates.md)
    [ ] Risk matrix (scenarios × dimensions)
    [ ] Migration phase plan
    [ ] FFI boundary inventory (for C/C++ rewrites)
    [ ] Dependency update plan (for Rust modernization)
    [ ] Recommended tooling
```

**Exit criteria:** Risk matrix produced; phased migration plan delivered; FFI inventory complete (if applicable).

## REPORT artifacts

The REPORT phase delivers up to four artifacts, with fill-in Markdown templates in
`rust-output-templates.md`:

- **Risk Matrix** — every migration scenario scored by Effort, Risk, Blocker Potential, and Recommended Order.
- **Migration Phase Plan** — phases in dependency order, each with scope, effort, risk, prerequisites, success criteria, rollback, and tools.
- **FFI Boundary Inventory** (C/C++ rewrites) — every `extern "C"` function with direction, invariants, risk, and migration priority.
- **Dependency Update Plan** (Rust modernization) — `cargo outdated` / `cargo audit` findings with a per-crate replacement order.

## State fields (`details:` in `<modernization-state>`)

```
migration_context: c_cpp_rewrite | rust_modernization | both | unknown
rust_edition: 2015 | 2018 | 2021 | 2024 | unknown
async_runtime: tokio | async-std | none | unknown
loc_total: [N]
loc_unsafe: [N]
loc_ffi: [N]
test_coverage: [percentage | unknown]
cargo_audit_status: clean | N CVEs | not-run
cargo_outdated_count: [N | not-run]
ffi_boundary_count: [N]
migration_phases_planned: [N]
```

## Related skills

| Skill | Relationship |
|-------|-------------|
| `architecture-checklist` | After migration, run it to verify the migrated code follows Rust idioms. |
| `owasp-security-review` | After migration, run it to verify the migrated code is secure. |
| `sqlx-migration-manager` | If the migration includes database schema changes, use `sqlx-migration-manager` for the database migration lifecycle. |
| `supply-chain-audit` | When `cargo audit` finds CVEs during the assessment, `supply-chain-audit` provides deeper analysis. |
