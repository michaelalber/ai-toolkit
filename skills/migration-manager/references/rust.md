# Rust / SQLx — migration manager

Load this after DETECT finds `Cargo.toml` with `sqlx` and a `migrations/` directory. It holds this stack's constraints, phases, state fields and templates; the shared workflow is in `SKILL.md`. Deeper files, on demand: [conventions](rust-conventions.md) · [dangerous operations](rust-dangerous-operations.md) · [safety checklist](rust-migration-safety-checklist.md) · [output templates](rust-output-templates.md).

> "A migration that cannot be rolled back is a migration that has not been tested. SQLx's
> compile-time query verification is a gift — but only if you regenerate the cache after every migration."

## Core Philosophy

SQLx migrations are plain SQL files — no ORM-generated DDL, no code-first schema. That is a
strength: the SQL is explicit, reviewable, and portable. But SQLx's compile-time query verification
(`sqlx::query!` macros) means schema changes can break compilation, so the offline query cache
(`sqlx prepare`) must be regenerated after every migration. This skill manages the full lifecycle
with the same safety philosophy as the other stacks in this skill: never
apply a migration you have not reviewed, never apply without testing the rollback, and always
regenerate the offline cache after applying.

**Non-Negotiable Constraints:**
1. REVIEW BEFORE APPLY — review the SQL before `sqlx migrate run`; never apply unreviewed SQL.
2. TEST THE ROLLBACK — `sqlx migrate revert` must work on a dev database before the migration is considered safe.
3. REGENERATE THE CACHE — run `sqlx prepare` after every `sqlx migrate run`; commit `.sqlx/`. Skipping it breaks compilation for everyone.
4. SEPARATE SCHEMA FROM CODE — schema changes and the code depending on them are separate commits; the migration runs first.
5. IDEMPOTENT WHERE POSSIBLE — `CREATE TABLE/INDEX IF NOT EXISTS`, `ADD COLUMN IF NOT EXISTS` (PostgreSQL 9.6+).

Full principle table, KB lookups, discipline rules, anti-patterns, and error recovery live in
`references/rust-conventions.md`.

## Workflow

```
PLAN            Identify the schema change; assess data-loss risk (DROP/TRUNCATE/type change) and
                locking risk (table rewrites, index creation); plan the rollback SQL; decide whether
                zero-downtime is required. (Per-operation detail: rust-dangerous-operations.md.)

CREATE          sqlx migrate add <descriptive-name>; write the forward SQL and the rollback SQL.

REVIEW (gate)   Read the file completely: no unintended data loss, acceptable locking, correct
                rollback SQL, idempotency where applicable. Do not proceed until reviewed.

TEST ROLLBACK   On a dev database: sqlx migrate run → verify schema → sqlx migrate revert → verify
                it returned to the previous state → sqlx migrate run again.

APPLY           sqlx migrate run → sqlx migrate info (shows applied) → cargo build (no errors).
                (Apply/rollback sequence + commands: rust-migration-safety-checklist.md.)

REGENERATE      sqlx prepare → verify SQLX_OFFLINE=true cargo build → commit .sqlx/ with the migration.
```

**Exit criteria:** migration reviewed, rollback tested, applied and verified (`sqlx migrate info`),
offline cache regenerated and committed, `SQLX_OFFLINE=true cargo build` passes.

## State Block

```
<migration-manager-state>
phase: PLAN | CREATE | REVIEW | TEST_ROLLBACK | APPLY | REGENERATE_CACHE | COMPLETE
migration_name: [name]
database: postgresql | mysql | sqlite | unknown
migration_file: [path to .sql file]
sql_reviewed: true | false
rollback_tested: true | false
migration_applied: true | false
cache_regenerated: true | false
build_status: pass | fail | not-run
data_loss_risk: none | low | medium | high
locking_risk: none | low | medium | high
last_action: [description]
next_action: [description]
</migration-manager-state>
```

## Output Template

- **Migration review report, post-apply verification** — `references/rust-output-templates.md`.
- **Per-operation locking/data-loss detail (DROP, ALTER TYPE, ADD COLUMN NOT NULL, CREATE INDEX, …)** — `references/rust-dangerous-operations.md`.
- **Pre/post-apply checklists, rollback sequence, sqlx command reference, `.sqlx/` management** — `references/rust-migration-safety-checklist.md`.
- **Principle table, KB lookups, discipline rules, anti-patterns, error recovery** — `references/rust-conventions.md`.

## Integration with Other Skills

| Skill | Relationship |
|-------|-------------|
| `feature-slice` | When a feature needs database tables, this skill provides the migration lifecycle; the feature's service uses `sqlx::query!` against the migrated schema. |
| `architecture-checklist` | Verifies `sqlx::query!` macros are used (not raw SQL strings) and the offline cache is committed. |
| `owasp-security-review` | Checks for SQL injection via `format!()` in SQL contexts; this skill enforces parameterized queries. |
