---
description: Scaffolds a new feature as a vertical slice in the project's stack (.NET CQRS + FreeMediator, FastAPI, Laravel, Axum, React or Vue), with its tests, then registers and verifies it. Use when adding a new feature to an existing project. Usage: /new-feature <FeatureName>
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(dotnet build:*), Bash(dotnet test:*), Bash(pytest:*), Bash(php artisan route:list:*), Bash(vendor/bin/pest:*), Bash(cargo build:*), Bash(cargo test:*), Bash(cargo clippy:*), Bash(npx tsc:*), Bash(npx vue-tsc:*), Bash(npx eslint:*), Bash(npx vitest:*)
---

<project_structure>
!`find . -maxdepth 3 \( -name "*.csproj" -o -name pyproject.toml -o -name composer.json -o -name Cargo.toml -o -name package.json \) -not -path "*/node_modules/*" | head -10`
!`ls -la src/ 2>/dev/null || ls -la`
</project_structure>

Use the feature-slice skill to scaffold: $ARGUMENTS

Detect the stack from the manifest files above and follow the existing project structure.
Run the stack's verify checks from the skill (build or type check, lint, the slice's tests) and show their output.
