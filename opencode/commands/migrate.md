---
description: Database migration with safety checks in the project's stack (EF Core, Alembic, Laravel or SQLx). Usage: /migrate <MigrationName>
agent: build
subtask: false
---

<migration_state>
!`find . -maxdepth 3 \( -name "*.csproj" -o -name alembic.ini -o -name composer.json -o -name Cargo.toml \) -not -path "*/node_modules/*" -not -path "*/vendor/*" | head -10`
!`(dotnet ef migrations list 2>/dev/null || alembic history 2>/dev/null || php artisan migrate:status 2>/dev/null || sqlx migrate info 2>/dev/null) | tail -20`
</migration_state>

Use the migration-manager skill.
Migration name: $ARGUMENTS
Detect the stack from the files above; the current migration state is shown when its tool is available.
Review the SQL and test the rollback before applying.
Flag any data-loss risk and require explicit confirmation before proceeding.
