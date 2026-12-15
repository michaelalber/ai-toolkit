---
name: frontend-scaffolder
audience: team
description: >
  Scaffolds React or Vue + TypeScript front ends in two scopes. App scope: a new Vite project
  skeleton with strict TypeScript, a typed router with a not-found route, Vitest + Testing
  Library, ESLint with hooks/vue and accessibility plugins, Prettier, VITE_* env handling,
  shell error handling and a feature-folder layout (React Compiler on React). Component
  scope: one component or route in an existing app with typed props (Props interface or
  defineProps), a co-located test, an accessibility baseline and an optional Storybook story.
  Use when starting a new React or Vue app, or adding a component, page or route. Do NOT use
  for a whole feature with a data layer (feature-slice) or to move a Create React App or Vue
  CLI project to Vite (modernization-analyzer).
---

# Frontend Scaffolder

> "A component is a contract. Make its props explicit, its output accessible, its behavior tested."

## Core Philosophy

One workflow for React and Vue, in two scopes: the **app** (the project skeleton) and the
**component** (the front-end unit, as an endpoint is the back-end unit). The first commit sets a
project's defaults and a component's first version sets its contract, so strict types, tests,
lint and accessibility are on from the start, not retrofitted. Commands, file layouts and
templates are in `references/<framework>-<scope>.md`.

**Non-Negotiable Constraints:**
1. **Detect framework and scope first** — load the matching entry file; never clobber an existing `package.json` or component, and route a Create React App / Vue CLI project to `modernization-analyzer`
2. **Strict and typed** — `strict: true` from the first commit; every component has explicit typed props, no implicit `any`
3. **Tested from the start** — Vitest + Testing Library wired in the app; a co-located test created with each component
4. **Accessible by default** — semantic elements, labels, keyboard reachability; the a11y lint plugin (`jsx-a11y`, `vuejs-accessibility`) is wired and clean
5. **Thin views** — components are presentational by default; logic lives in a hook, composable or `computed`, data fetching is opt-in; only `VITE_*` env reaches the client
6. **Report command output, never claims** — typecheck, lint, tests and build are shown passing

## Workflow

Shared skeleton: `DETECT → CREATE/SCAFFOLD → CONFIGURE/ACCESSIBILITY → VERIFY`.

```
DETECT     Framework from package.json (or the user's request for a new app), then scope:
           no app yet → app; existing app → component. LOAD the entry file below. Record
           versions, test runner, Storybook, naming/location convention. CRA/Vue CLI → stop.
CREATE     App: npm create vite@latest with the framework's TS template, install the toolchain.
SCAFFOLD   Component: the component, its test, optional story and re-export, in the
           project's existing location and naming.
CONFIGURE  App: router, error handling, test setup, lint/format, env typing, feature folders.
ACCESS.    Component: meet the a11y baseline; the a11y lint run is clean.
VERIFY     Typecheck (tsc / vue-tsc), lint, tests, and build (app) or story build (component).
```

| Framework / scope | Detection signal | Entry file | Deeper files |
|---|---|---|---|
| React app | new project, or `react` with no app shell | `references/react-app.md` | `references/react-app-project-structure.md`, `references/react-app-toolchain-config.md`, `references/react-app-conventions.md` |
| Vue app | new project, or `vue` with no app shell | `references/vue-app.md` | `references/vue-app-project-structure.md`, `references/vue-app-toolchain-config.md`, `references/vue-app-conventions.md` |
| React component | `react` in `package.json` | `references/react-component.md` | `references/react-component-component-template.md`, `references/react-component-accessibility-baseline.md`, `references/react-component-conventions.md` |
| Vue component | `vue` in `package.json` | `references/vue-component.md` | `references/vue-component-component-template.md`, `references/vue-component-accessibility-baseline.md`, `references/vue-component-conventions.md` |

Each entry file carries that scope's grounding note (no React KB corpus: ground TS in
`collection="javascript"`, a11y in `collection="ui_ux"`, cite react.dev / vuejs.org), discipline
rules, anti-patterns and error recovery via its conventions file.

## State Block

```
<frontend-scaffolder-state>
framework: react | vue
scope: app | component
phase: DETECT | CREATE | SCAFFOLD | CONFIGURE | ACCESSIBILITY | VERIFY | COMPLETE
name: [app or component name]
existing_project: true | false
strict_ts: true | false
tests: wired | created | not_run
a11y_clean: true | false | not_run
verify: [check:pass|fail|not-run, ...]
last_action: [what was just done]
next_action: [what should happen next]
</frontend-scaffolder-state>
```

Scope-specific fields (e.g. app `router_configured`, React `compiler_enabled`, component `kind`,
`storybook_present`) are listed in the State Block of the entry file.

## Output Template

Emit the entry file's scaffold checklist filled in at COMPLETE — app: Toolchain · App Shell ·
Scripts · Verification; component: Contract · Accessibility · Tests · Story · Verification. Full
checklists: `references/<framework>-<scope>-conventions.md`.

## Integration with Other Skills

- **`feature-slice`** — After the app skeleton, add feature slices into `src/features/`; use it instead for a feature with a data layer.
- **`modernization-analyzer`** — For an existing Create React App, Vue CLI or legacy app, plan the move to the Vite skeleton instead of scaffolding fresh.
- **`tdd-loop`** — Drive components and first features test-first on the Vitest harness.
- **`owasp-security-review`** — Check env exposure, CSP, link/URL handling and raw-HTML / `v-html` use.
- **`architecture-checklist`** — Quality gate for hooks or reactivity discipline across components.
- **`dotnet-sql-react-app-scaffold`** — Use instead for a new .NET + SQL Server + React repo on self-hosted GitLab.
