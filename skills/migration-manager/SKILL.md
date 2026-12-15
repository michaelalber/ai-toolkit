---
name: migration-manager
audience: team
description: >
  Runs the database migration lifecycle with safety gates for .NET (EF Core), Python
  (SQLAlchemy + Alembic), PHP (Laravel) and Rust (SQLx). Detects the stack, then plans,
  creates, reviews the SQL, tests the rollback and applies: dotnet ef migrations
  add/script --idempotent and Down(); alembic revision --autogenerate, upgrade --sql and
  downgrade; artisan make:migration, a tested down(), expand-contract and batched backfills;
  sqlx migrate add/run/revert and sqlx prepare for the offline query cache. Use when
  creating, reviewing, applying or rolling back a migration, planning a schema change, or
  designing a zero-downtime migration. Do NOT use for initial schema design, ad-hoc SQL, a
  project with no migration tool (Dapper or raw SQL), or a .NET Framework upgrade
  (modernization-analyzer).
---

# Migration Manager

> "Data is a precious thing and will last longer than the systems themselves."
> -- Tim Berners-Lee

## Core Philosophy

One lifecycle and one set of safety gates for every stack; the commands, the rollback mechanism
and the stack's own risks are in `references/<lang>.md`. A bad deploy can be rolled back; a
migration that drops or corrupts data cannot be undone without a restore. Every migration is
treated as potentially destructive until its SQL has been read and its rollback has run.

**Non-Negotiable Constraints:**
1. **Detect before acting** — load `references/<lang>.md` and record the tool, database and current migration state (all applied, history linear) before creating anything
2. **Review the SQL before apply** — read the generated or hand-written DDL; never apply SQL nobody has read
3. **Prove the rollback** — on a dev or scratch database: apply → roll back → confirm the prior state → apply again
4. **Data loss stops the run** — DROP, TRUNCATE, narrowing type changes and NOT NULL on existing rows need explicit confirmation, a backup and a data-preservation plan (expand-contract on live tables)
5. **One concern per migration; never rewrite history** — never edit an applied migration (write a new one), and never wipe a shared database (`migrate:fresh`/`refresh`/`wipe`, `database drop` or equivalent against shared, staging or production)
6. **Report command output, never claims** — applied state and build/test results are shown, not asserted

## Workflow

Shared skeleton: `DETECT → PLAN → CREATE → REVIEW → TEST ROLLBACK → APPLY → VERIFY`.

```
DETECT         Identify the stack from the table below, then LOAD references/<lang>.md. Record
               tool version, database engine and current state (EF: migrations list; Alembic:
               current/history/check; Laravel: migrate:status; SQLx: migrate info). Mixed repo:
               use the stack the user named, or ask. Run the language file's KB lookups.

PLAN           Classify data-loss and locking risk with the language's dangerous-operations or
               data-loss file. Decide single migration vs expand-contract sequence; plan the
               rollback and any batched backfill.

CREATE         Generate or write the migration with the stack's command; write the rollback
               (Down(), downgrade(), down(), revert SQL) at the same time.

REVIEW (gate)  Read the migration and its SQL (EF: script --idempotent; Alembic: upgrade --sql
               and downgrade --sql). Risk-rate each operation. High/critical → STOP for
               confirmation (constraint 4).

TEST ROLLBACK  Dev/scratch database only: apply → roll back → verify → apply again.

APPLY          Dev: the stack's apply command. Staging/production: an idempotent script, bundle
               or reviewed `--step` run, never ad hoc.

VERIFY         Confirm applied state, run the build and tests. SQLx: sqlx prepare and
               SQLX_OFFLINE=true cargo build, commit .sqlx/. Laravel: reconcile batched backfills.
```

| Stack | Detection signal | Entry file | Deeper files |
|---|---|---|---|
| .NET / EF Core | `*.csproj` with `Microsoft.EntityFrameworkCore`, a `DbContext`, `Migrations/` | `references/dotnet.md` | `references/dotnet-data-loss-matrix.md`, `references/dotnet-migration-commands.md`, `references/dotnet-operating-guide.md` |
| Python / Alembic | `alembic.ini`, `alembic/versions/` | `references/python.md` | `references/python-conventions.md`, `references/python-dangerous-operations.md`, `references/python-migration-safety-checklist.md`, `references/python-output-templates.md` |
| PHP / Laravel | `composer.json` with `laravel/framework`, `database/migrations/` | `references/php.md` | `references/php-dangerous-operations.md`, `references/php-discipline-and-recovery.md`, `references/php-domain-principles-and-anti-patterns.md`, `references/php-migration-safety-checklist.md`, `references/php-output-templates.md` |
| Rust / SQLx | `Cargo.toml` with `sqlx`, `migrations/*.sql` | `references/rust.md` | `references/rust-conventions.md`, `references/rust-dangerous-operations.md`, `references/rust-migration-safety-checklist.md`, `references/rust-output-templates.md` |

Each entry file also carries that stack's knowledge-base lookups, AI discipline rules and error
recovery (directly or via its deeper files).

## State Block

```
<migration-manager-state>
language: dotnet | python | php | rust
phase: DETECT | PLAN | CREATE | REVIEW | TEST_ROLLBACK | APPLY | VERIFY | COMPLETE
migration_name: [descriptive name]
database: postgresql | sqlserver | mysql | sqlite | unknown
data_loss_risk: none | low | medium | high | critical
expand_contract_required: true | false
sql_reviewed: true | false
rollback_tested: true | false
applied: true | false
verify: [check:pass|fail|not-run, ...]
last_action: [what was just done]
next_action: [what should happen next]
</migration-manager-state>
```

Stack-specific fields (e.g. Alembic `current_revision`, Laravel `operation_class`, SQLx
`cache_regenerated`) are listed in the State Block of `references/<lang>.md`.

## Output Template

```markdown
## Migration Review: [MigrationName] ([Stack])
**Risk**: [none|low|medium|high|critical] | **SQL Reviewed**: [yes|no] | **Rollback Tested**: [yes|no]

| Operation | Table/Column | Risk | Notes |
|-----------|-------------|------|-------|
| [ADD/ALTER/DROP] | [target] | [level] | [details] |

**Findings**: [issues from the SQL review]
**Rollback**: [the stack's rollback command]
**Verify**: [applied-state command output · build/tests]
```

Full per-stack report templates are in `references/dotnet-migration-commands.md` and
`references/<lang>-output-templates.md` (Python, PHP, Rust).

## Integration with Other Skills

- **`feature-slice`** — A new slice that needs schema changes uses this skill for the migration; the migration runs before the code that depends on it.
- **`modernization-analyzer`** — Plans the schema for a legacy replacement; this skill then runs each migration.
- **`architecture-checklist`** — Flags missing rollbacks, raw-SQL risks and an uncommitted SQLx offline cache.
- **`owasp-security-review`** — Reviews migrations for unsafe raw SQL, over-broad grants, and credentials or CUI in seed data.
- **`tdd-loop`** — Drive backfill logic and data transformations test-first against a scratch database.
- **API scaffolders** — `minimal-api-scaffolder`, `dotnet-controller-api-scaffolder`, `fastapi-scaffolder`, `php-api-scaffolder`, `axum-scaffolder`: sequence the migration before shipping an endpoint that needs it.
