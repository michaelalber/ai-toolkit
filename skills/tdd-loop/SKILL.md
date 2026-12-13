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

## Two Critical Properties

Every test must satisfy both before leaving RED:

| Property | A compliant test... | A violation looks like |
|----------|---------------------|------------------------|
| **Behavioral** | fails when the observable outcome breaks | `assert repo.save.called` — verifies a method was called, not what the system produced |
| **Structure-insensitive** | survives a rename-only or extract-method refactor | `assert order._total == 100` — reads internal state; breaks on any rename |

## The Failure Mode: Horizontal Slicing

The most common TDD failure in AI-generated code:

```python
# WRONG — horizontal slice
def test_register(): ...
def test_login(): ...
def test_logout(): ...
# ... then all implementation
class Auth: ...
```

```python
# RIGHT — vertical slice
def test_register(): ...    # one test
class Auth:                 # minimal code to pass it
    def register(): ...
# refactor → commit → next test
def test_login(): ...
```

Horizontal slicing produces tests that were never red, implementations that were never minimal,
and refactoring that was never constrained by a safety net. **Never accumulate unimplemented tests.**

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

## Per-Cycle Self-Check

- [ ] This test was red before I wrote any implementation
- [ ] This test asserts an observable outcome, not a method call or internal state
- [ ] A rename-only refactor would NOT break this test
- [ ] My implementation passes this test and no others I have not written yet
- [ ] All tests are green entering REFACTOR

## State Block

```
<tdd-state>
phase: RED | GREEN | REFACTOR
iteration: N
current_test: [test name]
failure_reason: [semantic description — not "syntax error"]
tests_passing: true | false
</tdd-state>
```

Field rules and examples: `references/state-management.md`. Detailed transition gates between phases: `references/phase-transitions.md`.

## Output Template

The TDD loop does not produce a final report but updates the current state in the `<tdd-state>` block.
Refer to `references/state-management.md` for state field rules and examples.

## Integration with Other Skills

| Skill | Relationship |
|-------|-------------|
| `qrspi-implement` | Inner loop for brownfield vertical slices. |
| `qraspi-implement` | Inner loop for greenfield vertical slices. |
| `evaluate-tests` | Auditor that checks if the TDD loop was followed correctly. |
| `test-scaffold` | Supplies .NET specific test conventions and structures. |
