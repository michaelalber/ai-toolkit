---
name: feature-slice
audience: team
description: >
  Scaffolds a feature as a self-contained vertical slice, or a single production-grade API
  endpoint (a slice of one), for .NET, Python (FastAPI), PHP (Laravel) or React. Detects the
  stack and scope, then follows its conventions: .NET CQRS handlers with FreeMediator pipeline
  behaviors, Minimal API endpoint groups with TypedResults, or controllers
  ([ApiController]/ControllerBase) that conform to the existing codebase; FastAPI routers with
  Pydantic v2 and read/write services; Laravel thin controllers, Form Requests, services, API
  Resources and Sanctum; React feature folders with query/mutation hooks. Endpoints get OpenAPI
  metadata, versioned routes, auth on by default and consistent errors. Use when adding a
  feature, slice, feature folder, service layer, REST endpoint or controller, or configuring API
  auth, versioning, rate limiting or OpenAPI. Not for a new full-stack repo
  (dotnet-sql-react-app-scaffold).
---

# Feature Slice

## Core Philosophy

One workflow and one report shape for every stack; the folder layout, wiring and verify
commands are stack-specific and live in `references/<lang>.md` (feature scope) or
`references/<lang>-endpoint*.md` (endpoint scope). A slice owns everything one feature needs —
entry point, input validation, logic, data access, output shape and tests — so a change to the
feature touches one folder. A single endpoint is a slice of one: a trust boundary and a
contract, validated, typed, documented and versioned from the first commit.

**Non-Negotiable Constraints:**
1. **Detect before scaffolding, conform don't convert** — load the entry file and record version, layout and conventions (versioning, auth, validation, response shape, base classes) before creating a file. A layered (N-tier) .NET controller API stays controllers; never convert controllers ↔ Minimal APIs or restructure existing features unasked
2. **Feature isolation** — no imports from another feature's internals; share only through a shared/domain module or a feature's public surface
3. **Thin entry points, separate reads and writes** — controllers, routers, handlers and components bind input, delegate, and shape output; command vs query handlers, read vs write services, query vs mutation hooks
4. **Validated, typed contracts** — input validated at the boundary; responses are DTOs/models/Resources, never entities or raw ORM rows; errors are RFC 7807 Problem Details or the project's envelope
5. **Secure and documented by default** — auth at the group/router/controller level with anonymous access as an explicit opt-out; every endpoint carries OpenAPI metadata and a versioned route (`/api/v1`) or the existing scheme
6. **Test with the slice, report output** — the slice's tests are written with it and pass in VERIFY; show build, test and OpenAPI output, never claims

## Workflow

Shared skeleton: `DETECT → SCAFFOLD → REGISTER → VERIFY`. The endpoint scope adds the entry
file's CONFIGURE (new project only), SECURE and DOCUMENT steps.

```
DETECT     Identify the stack and scope from the table below, then LOAD the entry file.
           Scope: a whole feature → feature entry; one endpoint/controller, or API
           auth/versioning/OpenAPI work → endpoint entry. .NET endpoints: [ApiController] /
           ControllerBase → controller entry (conform); MapGet/MapGroup or a new project →
           Minimal API entry. A layered .NET controller codebase always uses the controller
           entry. Mixed repo: use the stack the user named, or ask.

SCAFFOLD   Create the files exactly as the entry file lists them, including tests.

REGISTER   Wire the slice in: route/router registration, DI entry, pipeline behaviors (.NET),
           route + provider (React). Endpoints: auth, rate limits, CORS reuse existing
           middleware; add nothing twice.

VERIFY     Run the entry file's checks (build/type check, lint, the slice's tests — endpoints:
           happy path + 400/422 + 401 + 404, route list, rendered OpenAPI) and the
           cross-feature import check.
```

| Stack | Detection signal | Feature entry | Endpoint entry |
|---|---|---|---|
| .NET | `*.csproj`, `*.sln` | `references/dotnet.md` | `references/dotnet-endpoint-minimal.md` (Minimal API) · `references/dotnet-endpoint-controller.md` (controllers) |
| Python / FastAPI | `pyproject.toml`, `requirements*.txt` | `references/python.md` | `references/python-endpoint.md` |
| PHP / Laravel | `composer.json` | `references/php.md` | `references/php-endpoint.md` |
| React | `react` in `package.json` | `references/react.md` | — (the feature scope's data layer calls the API) |

Deeper files, loaded when the entry file points at them:
- .NET feature: `references/dotnet-feature-folder-patterns.md`, `references/dotnet-pipeline-behaviors.md`, `references/dotnet-testing.md`, `references/dotnet-operating-guide.md`
- .NET Minimal API: `references/dotnet-endpoint-minimal-patterns.md`, `references/dotnet-endpoint-minimal-versioning.md`, `references/dotnet-endpoint-minimal-security.md`, `references/dotnet-endpoint-minimal-operating-guide.md`
- .NET controllers: `references/dotnet-endpoint-controller-convention-detection.md`, `references/dotnet-endpoint-controller-patterns.md`, `references/dotnet-endpoint-controller-security-and-testing.md`, `references/dotnet-endpoint-controller-principles-and-pitfalls.md`
- Python: `references/python-feature-folder-template.md`, `references/python-cqrs-conventions.md`, `references/python-conventions.md`, `references/python-output-templates.md`, `references/python-endpoint-router-template.md`, `references/python-endpoint-security-patterns.md`, `references/python-endpoint-conventions.md`, `references/python-endpoint-output-templates.md`
- PHP: `references/php-feature-folder-template.md`, `references/php-cqrs-conventions.md`, `references/php-domain-principles.md`, `references/php-discipline-and-recovery.md`, `references/php-endpoint-route-template.md`, `references/php-endpoint-security-patterns.md`, `references/php-endpoint-conventions.md`
- React: `references/react-feature-folder-template.md`, `references/react-cqrs-conventions.md`, `references/react-domain-principles.md`, `references/react-discipline-and-recovery.md`, `references/react-output-templates.md`

Each entry file also carries that stack's grounding notes, AI discipline rules and error
recovery (directly or via its deeper files).

## State Block

```
<feature-slice-state>
language: dotnet | python | php | react
scope: feature | endpoint
phase: DETECT | SCAFFOLD | REGISTER | VERIFY | COMPLETE
feature_name: [name]
existing_structure: layered | feature-based | mixed | unknown
files_created: [list]
verify: [check:pass|fail|not-run, ...]
next_action: [what should happen next]
</feature-slice-state>
```

Stack- and scope-specific fields (e.g. .NET `pattern`, controller `base_controller`, React
`query_lib`) are listed in the State Block of the entry file.

## Output Template

```markdown
## Feature Slice Scaffold: [Feature or resource] ([Stack], [feature | endpoint])

### Files Created
- [ ] [paths from the entry file]

### Registration
- [ ] [route / DI / pipeline / auth wiring done]
- [ ] Endpoints: verb · route · request · response · status codes · auth

### Verification
- [ ] [build or type check] · [lint] · [slice tests] · [OpenAPI rendered] — with output
- [ ] No cross-feature imports
```

The .NET controller style emits its Convention Profile first. Full per-stack checklists and
folder diagrams are in each entry file (and `references/<lang>-output-templates.md` /
`references/<lang>-endpoint-output-templates.md` where present).

## Integration with Other Skills

- **`tdd-loop`** — Drive each handler, service, hook or endpoint test-first.
- **`architecture-checklist`** — Quality gate after several slices: isolation, coupling and the stack's own discipline.
- **`owasp-security-review`** — Audit a new slice's validation, authorization and data access.
- **`migration-manager`** — When a slice needs a schema change (EF Core, Alembic or Laravel).
