---
name: tdd-loop
audience: team
description: >
  The canonical RED-GREEN-REFACTOR inner loop. Enforces behavioral, structure-insensitive tests
  and prohibits horizontal slicing. Use when writing any new code test-first, managing TDD phase
  transitions, or as the inner loop for qrspi-implement, qraspi-implement, or any other
  implementation skill. Do NOT use to audit existing test suites — use evaluate-tests instead.
---

# TDD (Red-Green-Refactor)

> "Write tests that are sensitive to behavior changes, insensitive to structure changes."
> — Kent Beck

## Core Philosophy
TDD is the engine of high-confidence development. It replaces guesswork with a mathematical proof of correctness: a test that fails, followed by the minimum possible code to make it pass. By cycling through RED-GREEN-REFACTOR, we ensure every line of code is required, every behavior is verified, and the design remains lean.

**Non-Negotiable Constraints:**
1. TEST FIRST -- production code written before a failing test is a STOP condition
2. BEHAVIORAL ONLY -- tests must assert observable outcomes, not implementation details
3. STRUCTURE-INSENSITIVE -- refactors must not break tests
4. NO UNTESTED CODE -- every logic branch must be covered by a RED test first
5. TEST INTEGRITY -- Never delete, skip, xfail, or weaken a failing test to reach GREEN. Legitimate requirement changes need an approved amendment and replacement behavioral coverage.

## Workflow

```
RED
    1. Write ONE failing test for the next smallest observable behavior
    2. Run the suite — the new test must fail for a semantic reason (not import/syntax)
    3. All other tests must still pass
    4. TEST INTEGRITY: Never delete, skip, xfail, or weaken a failing test to reach GREEN. A legitimately changed requirement needs an approved amendment and replacement behavioral coverage.

GREEN
    1. Write the minimum code to pass the failing test — nothing it does not require
    2. Prefer: Fake It -> Obvious Implementation -> Triangulation
    3. Run the suite — all tests must pass

REFACTOR
    1. One structural change at a time — behavior must not change
    2. Run tests after every change — revert immediately if red
```

**Exit criteria:** The current behavioral target is GREEN, the code is refactored for lean-design, and the state is ready for the next RED test.

**Load on demand:** `references/operating-guide.md` (the two critical test properties, the horizontal-slicing failure mode — never accumulate unimplemented tests — and the per-cycle self-check). Run the knowledge-base queries in `references/operating-guide.md` before the first phase.

## State Block

```
<tdd-state>
phase: RED | GREEN | REFACTOR
iteration: N
current_test: [test name]
failure_reason: [semantic description — not "syntax error"]
tests_passing: true | false | unknown   # true/false only from test output you saw
</tdd-state>
```

Field rules and examples: `references/state-management.md`. Detailed transition gates between phases: `references/phase-transitions.md`.

## Output Template

The TDD loop does not produce a final report but updates the current state in the `<tdd-state>` block.
Refer to `references/state-management.md` for state field rules and examples.

**Reference Files:**
- `references/behavioral-examples.md`
- `references/code-smells.md`
- `references/green-dotnet-idioms.md`
- `references/green-minimal-patterns.md`
- `references/green-php-idioms.md`
- `references/green-python-idioms.md`
- `references/green-typescript-idioms.md`
- `references/refactoring-catalog.md`
- `references/phase-transitions.md`
- `references/state-management.md`

## Integration with Other Skills

| Skill | Relationship |
|-------|-------------|
| `qrspi-implement` | Inner loop for brownfield vertical slices. |
| `qraspi-implement` | Inner loop for greenfield vertical slices. |
| `evaluate-tests` | Auditor that checks if the TDD loop was followed correctly. |
| `test-scaffold` | Supplies .NET specific test conventions and structures. |
