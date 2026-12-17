---
name: migration-manager
audience: team
description: >
  Runs the database migration lifecycle with safety gates for .NET (EF Core), Python (Alembic)
  and PHP (Laravel): plan, create, review the SQL, test the rollback, apply and verify; stops on
  data-loss risk and plans expand-contract for zero-downtime changes. Use when creating,
  reviewing, applying or rolling back a migration, or planning a schema change.
---

# Migration Manager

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
               current/history/check; Laravel: migrate:status). Mixed repo:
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

VERIFY         Confirm applied state, run the build and tests. Laravel: reconcile batched
               backfills.
```

| Stack | Detection signal | Entry file | Deeper files |
|---|---|---|---|
| .NET / EF Core | `*.csproj` with `Microsoft.EntityFrameworkCore`, a `DbContext`, `Migrations/` | `references/dotnet.md` | `references/dotnet-data-loss-matrix.md`, `references/dotnet-migration-commands.md`, `references/dotnet-operating-guide.md` |
| Python / Alembic | `alembic.ini`, `alembic/versions/` | `references/python.md` | `references/python-conventions.md`, `references/python-dangerous-operations.md`, `references/python-migration-safety-checklist.md`, `references/python-output-templates.md` |
| PHP / Laravel | `composer.json` with `laravel/framework`, `database/migrations/` | `references/php.md` | `references/php-dangerous-operations.md`, `references/php-discipline-and-recovery.md`, `references/php-domain-principles-and-anti-patterns.md`, `references/php-migration-safety-checklist.md`, `references/php-output-templates.md` |

Each entry file also carries that stack's knowledge-base lookups, AI discipline rules and error
recovery (directly or via its deeper files). If grounded-code-mcp is unavailable, continue and say so.

## State Block

```
<migration-manager-state>
language: dotnet | python | php
phase: DETECT | PLAN | CREATE | REVIEW | TEST_ROLLBACK | APPLY | VERIFY | COMPLETE
migration_name: [descriptive name]
data_loss_risk: none | low | medium | high | critical
gates: sql_reviewed=yes|no rollback_tested=yes|no applied=yes|no
</migration-manager-state>
```

Stack-specific fields (e.g. Alembic `current_revision`, Laravel `operation_class`) are listed
in the State Block of `references/<lang>.md`.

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
`references/<lang>-output-templates.md` (Python, PHP).
