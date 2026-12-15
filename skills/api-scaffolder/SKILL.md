---
name: api-scaffolder
audience: team
description: >
  Scaffolds production-grade HTTP API endpoints for .NET, Python (FastAPI), PHP (Laravel) or
  Rust (Axum), with OpenAPI documentation, versioned routes, authentication on by default,
  validated typed contracts and consistent errors. Detects the stack and, for .NET, the style:
  Minimal API endpoint groups with TypedResults and FluentValidation, or controllers
  ([ApiController]/ControllerBase) that conform to the existing base controller, validation,
  service or mediator boundary and response envelope. FastAPI routers with Pydantic v2 and
  Depends auth; Laravel Form Requests, API Resources, Sanctum and throttle; Axum handlers
  with typed extractors, utoipa and Tower middleware. Use when creating a REST API, adding
  endpoints or controllers, or configuring API auth, versioning, rate limiting or OpenAPI. Do
  NOT use to organize a whole feature (feature-slice) or for an Actix-web codebase.
---

# API Scaffolder

> "A good API is not just easy to use but also hard to misuse."
> -- Joshua Bloch

## Core Philosophy

One workflow and one quality bar for every stack; the framework idioms, templates and checks are
in `references/<stack>.md`. An endpoint is a trust boundary and a contract: input is validated
and typed before it reaches logic, output is shaped so internals never leak, and the contract is
documented and versioned from the first commit. In an existing API, matching the team's
conventions beats matching a textbook.

**Non-Negotiable Constraints:**
1. **Detect before generating, conform don't convert** — load the entry file and inventory the existing conventions (versioning, auth, validation, response shape, base classes). Never convert controllers ↔ Minimal APIs or restructure existing endpoints unasked
2. **Secure by default** — auth applied at the group/router/controller level; anonymous access (health, docs) is an explicit opt-out; rate limiting and CORS reuse existing middleware
3. **Validated, typed contracts** — requests validated at the boundary (FluentValidation/DataAnnotations, Pydantic, Form Requests, typed extractors); responses are DTOs/models/Resources, never entities or raw ORM rows
4. **Documented and versioned** — every endpoint carries OpenAPI metadata for all status codes; routes are versioned (`/api/v1`) or follow the existing scheme
5. **Thin handlers, consistent errors** — handlers bind, delegate to the service/mediator/feature layer and map the result; errors are RFC 7807 Problem Details or the project's established envelope
6. **Report command output, never claims** — build, tests and the rendered OpenAPI document are shown

## Workflow

Shared skeleton: `DETECT → CONFIGURE → SCAFFOLD → SECURE → DOCUMENT → VERIFY`.

```
DETECT     Identify the stack (table below). .NET: controllers ([ApiController]) → controller
           entry; MapGet/MapGroup or a new project → Minimal API entry. LOAD the entry file,
           run its KB lookups, record the convention profile. Actix-web → stop.
CONFIGURE  New project only: versioning, auth, OpenAPI, rate limiting, CORS, health checks.
           Existing project: confirm what is already wired; add nothing twice.
SCAFFOLD   Endpoints/controllers, request and response types, validation, wiring — in the
           entry file's layout and the project's naming.
SECURE     Auth default and policies, rate limits, CORS; no secrets inline.
DOCUMENT   OpenAPI metadata on every endpoint; the spec renders and lists them.
VERIFY     Build, tests (happy path + 400/422 + 401 + 404), route list, OpenAPI document.
```

| Stack / style | Detection signal | Entry file | Deeper files |
|---|---|---|---|
| .NET Minimal API | `*.csproj` + `MapGet`/`MapGroup`, or a new API project | `references/dotnet-minimal.md` | `references/dotnet-minimal-endpoint-patterns.md`, `references/dotnet-minimal-versioning-strategies.md`, `references/dotnet-minimal-security-patterns.md`, `references/dotnet-minimal-operating-guide.md` |
| .NET controllers | `*.csproj` + `[ApiController]` / `ControllerBase` | `references/dotnet-controller.md` | `references/dotnet-controller-convention-detection.md`, `references/dotnet-controller-controller-patterns.md`, `references/dotnet-controller-security-and-testing.md`, `references/dotnet-controller-principles-and-pitfalls.md` |
| Python / FastAPI | `fastapi` in `pyproject.toml` / `requirements*.txt` | `references/python.md` | `references/python-router-template.md`, `references/python-security-patterns.md`, `references/python-conventions.md`, `references/python-output-templates.md` |
| PHP / Laravel | `laravel/framework` in `composer.json` | `references/php.md` | `references/php-route-template.md`, `references/php-security-patterns.md`, `references/php-api-conventions.md` |
| Rust / Axum | `axum` in `Cargo.toml` | `references/rust.md` | `references/rust-router-template.md`, `references/rust-middleware-patterns.md`, `references/rust-conventions.md` |

Each entry file carries that stack's knowledge-base lookups, principles, AI discipline rules,
anti-patterns and error recovery (directly or via its conventions/operating-guide file).

## State Block

```
<api-scaffolder-state>
stack: dotnet-minimal | dotnet-controller | python | php | rust
phase: DETECT | CONFIGURE | SCAFFOLD | SECURE | DOCUMENT | VERIFY | COMPLETE
project: new | existing
resource: [endpoint group / controller / router name]
versioning: [scheme]
auth_default: [scheme, level]
openapi_complete: true | false
verify: [check:pass|fail|not-run, ...]
last_action: [what was just done]
next_action: [what should happen next]
</api-scaffolder-state>
```

Stack-specific fields (e.g. controller `base_controller`, `data_boundary`; Laravel
`openapi_tool`; Axum `utoipa_configured`) are listed in the State Block of the entry file.

## Output Template

Report as `## API Scaffold: [resource] ([stack])` with an endpoint table (verb · route · request ·
response · status codes · auth), files created, security applied and verify output; the .NET
controller style first emits its Convention Profile. Per-stack templates are named in each entry
file's Output Template section.

## Integration with Other Skills

- **`feature-slice`** — Owns the service/handler layer behind the endpoints; use it for a whole feature, this skill for endpoint quality.
- **`migration-manager`** — Sequence the schema change before shipping an endpoint that needs it.
- **`owasp-security-review`** — Audit auth, validation, mass assignment, CORS and rate limits after scaffolding.
- **`architecture-checklist`** — Grade handler thinness and the project's style before and after.
- **`test-scaffold`** — .NET integration tests with `WebApplicationFactory<Program>`.
- **`tdd-loop`** — Drive each endpoint test-first (request → 4xx/2xx) before generating the handler.
