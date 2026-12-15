---
name: feature-slice
audience: team
description: >
  Scaffolds a feature as a self-contained vertical slice (organized by feature, not by layer)
  for .NET, Python, PHP, Rust, React or Vue. Detects the stack, then follows its conventions:
  .NET CQRS handlers with FreeMediator pipeline behaviors and optional Telerik Blazor UI;
  FastAPI routers with Pydantic v2 models and read/write services via Depends(); Laravel
  thin controllers, Form Requests, services and API Resources; Axum routers with service
  traits as Arc<dyn Trait> in AppState; React or Vue feature folders with query/mutation
  hooks or composables and a typed data layer. Use when adding a feature, creating a slice or
  feature folder, scaffolding a service layer, or organizing code by feature. Do NOT use for
  a single endpoint (fastapi-scaffolder, php-api-scaffolder, axum-scaffolder,
  minimal-api-scaffolder), a single component (react-/vue-component-scaffolder), or a
  layered (N-tier) .NET controller API (dotnet-controller-api-scaffolder).
---

# Feature Slice

> "Organize around business capabilities, not technical layers."
> -- Sam Newman, *Building Microservices*

## Core Philosophy

One workflow and one report shape for every stack; the folder layout, wiring and verify
commands are stack-specific and live in `references/<lang>.md`. A slice owns everything one
feature needs — entry point, input validation, logic, data access, output shape and tests — so
a change to the feature touches one folder.

**Non-Negotiable Constraints:**
1. **Detect before scaffolding** — load `references/<lang>.md` and record version, layout and wiring pattern before creating a file
2. **Respect the existing style** — a layered (N-tier) .NET controller API is not converted; route it to `dotnet-controller-api-scaffolder`. Never restructure existing features unasked
3. **Feature isolation** — no imports from another feature's internals; share only through a shared/domain module or a feature's public surface
4. **Thin entry points** — controllers, routers, handlers and components extract input, call the logic, and shape the output; logic lives in the handler/service/hook layer the language file names
5. **Reads and writes are separate** — command vs query handlers, read vs write services or traits, query vs mutation hooks
6. **Validate at the boundary, test with the slice** — inputs are validated where they enter; the slice's tests are written with it and pass in VERIFY

## Workflow

Shared skeleton: `DETECT → SCAFFOLD → REGISTER → VERIFY`.

```
DETECT     Identify the stack from the table below, then LOAD references/<lang>.md. Record
           version, current layout (layered / feature-based / mixed), entry point and wiring
           pattern. .NET layered controllers → stop and route (constraint 2). Mixed repo:
           scaffold in the stack the user named, or ask.

SCAFFOLD   Create the feature folder and files exactly as the language file lists them,
           including tests. File-by-file content is in the language's deeper files.

REGISTER   Wire the slice in: route/router registration, DI or AppState entry, pipeline
           behaviors (.NET), route + provider (React/Vue). Add an interface or binding only
           where the language file calls for one.

VERIFY     Run the language file's checks (build/type check, lint, the slice's tests) and its
           cross-feature import check. Report output, not claims.
```

| Stack | Detection signal | Entry file | Deeper files |
|---|---|---|---|
| .NET | `*.csproj`, `*.sln` | `references/dotnet.md` | `references/dotnet-feature-folder-patterns.md`, `references/dotnet-pipeline-behaviors.md`, `references/dotnet-testing.md`, `references/dotnet-operating-guide.md` |
| Python / FastAPI | `pyproject.toml`, `requirements*.txt` | `references/python.md` | `references/python-feature-folder-template.md`, `references/python-cqrs-conventions.md`, `references/python-conventions.md`, `references/python-output-templates.md` |
| PHP / Laravel | `composer.json` | `references/php.md` | `references/php-feature-folder-template.md`, `references/php-cqrs-conventions.md`, `references/php-domain-principles.md`, `references/php-discipline-and-recovery.md` |
| Rust / Axum | `Cargo.toml` | `references/rust.md` | `references/rust-feature-module-template.md`, `references/rust-state-injection-patterns.md`, `references/rust-principles-and-anti-patterns.md`, `references/rust-discipline-and-recovery.md` |
| React | `react` in `package.json` | `references/react.md` | `references/react-feature-folder-template.md`, `references/react-cqrs-conventions.md`, `references/react-domain-principles.md`, `references/react-discipline-and-recovery.md`, `references/react-output-templates.md` |
| Vue | `vue` in `package.json` | `references/vue.md` | `references/vue-feature-folder-template.md`, `references/vue-cqrs-conventions.md`, `references/vue-domain-principles.md`, `references/vue-discipline-and-recovery.md`, `references/vue-output-templates.md` |

Each entry file also carries that stack's grounding notes, AI discipline rules and error
recovery (directly or via its deeper files).

## State Block

```
<feature-slice-state>
language: dotnet | python | php | rust | react | vue
phase: DETECT | SCAFFOLD | REGISTER | VERIFY | COMPLETE
feature_name: [name]
existing_structure: layered | feature-based | mixed | unknown
files_created: [list]
verify: [check:pass|fail|not-run, ...]
last_action: [what was just done]
next_action: [what should happen next]
</feature-slice-state>
```

Stack-specific fields (e.g. .NET `pattern: command | query | notification`, React `query_lib`,
Rust `app_state_exists`) are listed in the State Block of `references/<lang>.md`.

## Output Template

```markdown
## Feature Slice Scaffold: [Feature Name] ([Stack])

### Files Created
- [ ] [paths from references/<lang>.md]

### Registration
- [ ] [route / DI / AppState / pipeline wiring done]

### Verification
- [ ] [build or type check] · [lint] · [slice tests] — with output
- [ ] No cross-feature imports
```

Full per-stack checklists and folder diagrams are in each `references/<lang>.md` (and
`references/<lang>-output-templates.md` where present).

## Integration with Other Skills

- **`tdd-loop`** — Drive each handler, service, hook or composable test-first instead of scaffolding ahead of tests.
- **`architecture-checklist`** — Quality gate after several slices: isolation, coupling and the stack's own discipline.
- **`owasp-security-review`** — Audit a new slice's validation, authorization and data access.
- **Endpoint and component scaffolders** — `minimal-api-scaffolder`, `dotnet-controller-api-scaffolder`, `fastapi-scaffolder`, `php-api-scaffolder`, `axum-scaffolder`, `react-component-scaffolder`, `vue-component-scaffolder`: production-grade endpoints or components inside a slice.
- **App scaffolders** — `react-app-scaffolder`, `vue-app-scaffolder`: when there is no app yet, scaffold it first, then add slices.
- **Migration managers** — `ef-migration-manager`, `alembic-migration-manager`, `php-migration-manager`, `sqlx-migration-manager`: when a slice needs a schema change.
