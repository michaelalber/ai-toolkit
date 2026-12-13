# TDD Operating Guide

## Two Critical Properties
Every test must satisfy both before leaving RED:

| Property | A compliant test... | A violation looks like |
|----------|---------------------|------------------------|
| **Behavioral** | fails when the observable outcome breaks | `assert repo.save.called` — verifies a method was called, not what the system produced |
| **Structure-insensitive** | survives a rename-only or extract-method refactor | `assert order._total == 100` — reads internal state; breaks on any rename |

## The Failure Mode: Horizontal Slicing
The most common TDD failure in AI-generated code is accumulating unimplemented tests.

**WRONG — horizontal slice**
```python
def test_register(): ...
def test_login(): ...
def test_logout(): ...
# ... then all implementation
class Auth: ...
```

**RIGHT — vertical slice**
```python
def test_register(): ...    # one test
class Auth:                 # minimal code to pass it
    def register(): ...
# refactor → commit → next test
def test_login(): ...
```

Horizontal slicing produces tests that were never red, implementations that were never minimal, and refactoring that was never constrained by a safety net. **Never accumulate unimplemented tests.**

## Per-Cycle Self-Check
- [ ] This test was red before I wrote any implementation
- [ ] This test asserts an observable outcome, not a method call or internal state
- [ ] A rename-only refactor would NOT break this test
- [ ] My implementation passes this test and no others I have not written yet
- [ ] All tests are green entering REFACTOR
