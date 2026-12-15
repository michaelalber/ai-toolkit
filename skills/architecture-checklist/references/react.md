# React / TypeScript — architecture checklist

Load this after DETECT finds `react` in `package.json`. Deeper files, on demand:
[eslint configuration](react-eslint-configuration.md) · [review checklist](react-review-checklist.md).

> **Grounding note:** the knowledge base has no React corpus. Use `collection="javascript"` for TS/JS
> idioms, `collection="ui_ux"` for accessibility, and `collection="internal"` for architecture standards;
> cite **react.dev** as the primary React authority. Never invent a `react` collection.

## Core Values (React)

| # | Value | What it means |
|---|-------|---------------|
| 1 | **Evidence over opinion** | Every finding cites `file:line` and the offending pattern. "Too many re-renders" is not a finding; "`features/cart/Cart.tsx:31` recreates `onAdd` every render, breaking the memoized `<Row>`" is. |
| 2 | **Feature cohesion** | Organized by feature, not by technical type (`components/`, `hooks/`, `utils/` dumping grounds). Cross-feature imports are a violation. |
| 3 | **Dependencies point inward** | UI components depend on hooks/services, not the reverse; data-fetching is isolated from presentation. Boundaries are explicit via barrels. |
| 4 | **Hooks honor the rules** | Hooks called unconditionally at the top level; effect dependency arrays complete; effects clean up. A lint suppression of `react-hooks/exhaustive-deps` is a finding. |
| 5 | **Config & secrets hygiene** | No secrets in client bundles; only intentionally-public `VITE_`/`NEXT_PUBLIC_` values exposed; config injected, not hardcoded. |
| 6 | **Tests gate change** | Untested components/hooks are a finding; high-risk interactive components without RTL tests are prioritized. |

## DETECT / SCAN (React)

```
DETECT     React version (package.json `react`), bundler (Vite/CRA/Next.js), TypeScript (tsconfig +
           strict), state library (Redux/RTK/Zustand/Context/none), router, and whether the React
           Compiler is wired (`babel-plugin-react-compiler` / Next.js `experimental.reactCompiler`).
           Record findings; version and compiler presence both change what is idiomatic.

SCAN       Run the React Checklist below section by section. Gather evidence with tooling:
             npx eslint . --max-warnings 0          # baseline — incl. eslint-plugin-react-hooks
             npx tsc --noEmit                        # type errors gate the review
             npx knip@6.47.0                         # dead code / unused exports / deps
             grep -rn "useEffect" src/ | wc -l       # effect surface to audit
           Every violation becomes a finding with file:line and a severity (critical/high/medium/low).
```

State block `detected:` field: `[react-version | bundler | ts:strict/loose | state-lib | tests:yes/no]`

## Report specifics (React)

```markdown
## Architecture Checklist: [app/package] (React)
**React**: [19] | **Bundler**: [Vite/CRA/Next] | **Compiler**: [wired/absent] | **TS**: [strict/loose/none] | **State**: [RTK/Zustand/Context] | **Tests**: [yes/no]

Sections: Hooks / Effects / Cohesion / State / Render / Types / a11y / Boundaries

**Hooks/effects audit**: | location | issue | dep array | cleanup | risk |
```

**F** examples: conditional hooks, `any` everywhere, no a11y, server state in effects throughout.

Language companions: `react-feature-slice` (correct pattern for structural/cross-feature violations) ·
`modernization-analyzer` (findings cluster around legacy patterns — class components, CRA → modernization plan).

## React Checklist (language-specific)

| # | Check | Severity |
|---|-------|----------|
| 1 | **Hooks rules** — hooks called unconditionally at top level; no hooks in loops/conditions; custom hooks prefixed `use` | Critical |
| 2 | **Effect correctness** — complete dependency arrays (no `exhaustive-deps` suppressions); cleanup returned for subscriptions/timers; no derived state that belongs in render | High |
| 3 | **Component cohesion** — one responsibility per component; container/presentation separation where it earns it; no 300-line god components | Medium |
| 4 | **State placement** — state lives at the lowest common owner; no prop-drilling past ~3 levels (lift to context/store); server state in a query cache, not `useState`+`useEffect` | High |
| 5 | **Render performance** — stable list `key`s (never array index for dynamic lists); if the React Compiler is wired, manual `memo`/`useMemo`/`useCallback` are a finding unless justified (compiler bail-out, cross-boundary prop to a non-compiled dep); if not wired, use them only where a measured re-render warrants it | Medium |
| 6 | **Type safety** — `tsconfig` `strict: true`; no `any` without justification; props typed (no implicit `any`); no `as` casts hiding shape mismatches | High |
| 7 | **Accessibility** — semantic elements over `div` soup; interactive elements keyboard-reachable; labels/`alt`/ARIA where needed; `eslint-plugin-jsx-a11y` clean | High |
| 8 | **Boundary & dep hygiene** — no cross-feature deep imports; data-fetching isolated from presentation; error boundaries around async UI; bundle/dep weight justified | Medium |

ESLint config: [eslint configuration](react-eslint-configuration.md). Full section-by-section list (with the hooks & effects audit table) + grounding query map: [review checklist](react-review-checklist.md).

## AI Discipline Rules

- **Lint + types must pass first.** `eslint --max-warnings 0` and `tsc --noEmit` are the baseline; report failures before the architectural checklist.
- **Evidence or it is not a finding.** Cite `file:line`; show the eslint/grep output. Never grade on vibes.
- **Version-gate recommendations.** Do not suggest React 18/19 APIs (`useTransition`, Actions, `use()`, server components) for a React 16/17 codebase.
- **Architecture, not security.** XSS, secret leakage, and dependency CVEs belong to `owasp-security-review` — note them and route there.
