---
description: Scaffold a new feature as a vertical slice in the project's stack (.NET, FastAPI, Laravel, Axum, React or Vue). Usage: /new-feature <FeatureName>
agent: build
subtask: false
---

<project_structure>
!`find . -maxdepth 3 \( -name "*.csproj" -o -name pyproject.toml -o -name composer.json -o -name Cargo.toml -o -name package.json \) -not -path "*/node_modules/*" | head -10`
!`ls -la src/ 2>/dev/null || ls -la`
</project_structure>

Use the feature-slice skill to scaffold: $ARGUMENTS

Detect the stack from the manifest files above and follow the existing project structure.
Run the stack's verify checks from the skill (build or type check, lint, the slice's tests) and show their output.
