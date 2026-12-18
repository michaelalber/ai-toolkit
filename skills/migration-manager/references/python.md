# Python / Alembic — migration manager

Load this after DETECT finds `alembic.ini` or an `alembic/` directory with SQLAlchemy. It holds this stack's constraints, phases, state fields and templates; the shared workflow is in `SKILL.md`. Deeper files, on demand: [conventions](python-conventions.md) · [dangerous operations](python-dangerous-operations.md) · [safety checklist](python-migration-safety-checklist.md) · [output templates](python-output-templates.md).

> "Every migration is a one-way door. Make sure you know what's on the other side. The database is
> the last line of defense — treat every schema change as if it cannot be undone."

## Core Philosophy

Database migrations are the most dangerous routine operation in software development. A bad
deployment can be rolled back; a bad migration that drops a column or corrupts data cannot be undone
without a backup restore — and restores take time production systems do not have. This skill manages
the Alembic lifecycle with the same safety philosophy as the other stacks in this skill:
review the generated SQL before applying, verify the rollback first, and
keep each migration to one concern.

**Non-Negotiable Constraints:**
1. NEVER APPLY WITHOUT SQL REVIEW — `alembic upgrade head --sql` before `alembic upgrade head`.
2. VERIFIED DOWNGRADE — every `upgrade()` has a `downgrade()` tested on a dev database before applying upstream.
3. DATA PRESERVATION — any migration that could lose data requires explicit confirmation and a backup.
4. ONE CONCERN PER MIGRATION — add-column + create-index + backfill is three migrations, not one.
5. IDEMPOTENT-SAFE — migrations are safe to run on a database already at the target state.

Full principle table, KB lookups, command sequences, anti-patterns, discipline rules, and error
recovery live in `references/python-conventions.md`.

## Workflow

```
PLAN          Identify the model change; assess data-loss risk; identify zero-downtime needs; plan
              the downgrade; decide one migration or several (schema vs. data backfill).
              Run: alembic current · alembic history · alembic check. Clean before the model edit;
              after it, check must list only the intended operations (it exits non-zero by design).

GENERATE      alembic revision --autogenerate -m "descriptive_name"  (or empty for manual/data).
              STOP and review the generated file — autogenerate misses views/triggers, equivalent
              type changes, custom-named indexes, sequences (see python-conventions.md).

REVIEW SQL    alembic upgrade head --sql  AND  alembic downgrade -1 --sql. Verify: matches intent,
              no unexpected DROP/data loss, acceptable locks. (Lock detail: python-dangerous-operations.md.)

TEST ROLLBACK On dev only: upgrade head → verify → downgrade -1 → verify returns to prior state →
              upgrade head again. (Checklists: python-migration-safety-checklist.md.)

APPLY         alembic upgrade head → alembic current to confirm → alembic check clean. Roll back with
              downgrade -1 if needed.
```

**Exit criteria:** `alembic check` reports no unexplained drift before generate and is clean after
apply; generated file and upgrade/downgrade SQL
reviewed; rollback tested on dev; applied and confirmed via `alembic current`; the revision chain
remains linear.

## State Block

```
<migration-manager-state>
phase: PLAN | GENERATE | REVIEW_SQL | TEST_ROLLBACK | APPLY | COMPLETE
migration_name: [descriptive name]
data_loss_risk: none | low | medium | high
zero_downtime_required: true | false
sql_reviewed: true | false
rollback_tested: true | false
current_revision: [revision ID or "head"]
target_revision: [revision ID or "head"]
last_action: [description]
next_action: [description]
</migration-manager-state>
```

## Output Template

- **Migration review checklist, rollback verification** — `references/python-output-templates.md`.
- **Per-operation locking/data-loss detail by database** — `references/python-dangerous-operations.md`.
- **Pre/post-apply checklists, rollback sequence** — `references/python-migration-safety-checklist.md`.
- **Principle table, KB lookups, command sequences, anti-patterns, discipline rules, error recovery** — `references/python-conventions.md`.

## Integration with Other Skills

| Skill | Relationship |
|-------|-------------|
| `feature-slice` | When a feature needs schema changes, use this skill for the migration lifecycle. |
| `design` (grade mode) | May identify schema design issues before migrations are generated. |
| `owasp-security-review` | Migration files may carry sensitive defaults/seed data — review for CUI and credentials. |
