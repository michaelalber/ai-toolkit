# Python — architecture checklist

Load this after DETECT finds `pyproject.toml` / `setup.py` / `requirements*.txt`. Deeper files, on demand:
[ruff](python-ruff-config.md) · [mypy](python-mypy-config.md) · [review checklist](python-review-checklist.md).

## Core Values (Python)

| # | Value | What it means |
|---|-------|---------------|
| 1 | **Evidence over opinion** | Every finding cites `file:line` and the offending pattern. "Overuses globals" is not a finding; "`config.py:12` mutates a module-level global" is. |
| 2 | **Feature cohesion** | Organized by business capability, not technical layer. Cross-feature coupling is a violation. |
| 3 | **Dependencies point inward** | Domain logic does not import infrastructure (DB, HTTP, filesystem). Boundaries are explicit. |
| 4 | **Explicit error handling** | Failures handled at the right layer; no silent swallowing; errors carry diagnostic context. |
| 5 | **Config & secrets hygiene** | No hardcoded secrets; configuration injected, not reached for globally; secrets from env / secret-manager. |
| 6 | **Tests gate change** | Untested code is a finding; high-risk modules without tests are prioritized. |

## DETECT / SCAN (Python)

```
DETECT     Python version (pyproject.toml / .python-version), framework (FastAPI/Django/Flask),
           layout (src/ vs flat, packages), and whether a test suite exists. Record findings; if a
           version cannot be determined, ask — never assume 3.13.

SCAN       Run the Python Checklist below section by section. Gather evidence with tooling:
             ruff check .         # style + lint + complexity drift
             mypy <pkg>           # type completeness and correctness
             radon cc -s <pkg>    # cyclomatic complexity hot spots
             radon mi <pkg>       # maintainability index
           Every violation becomes a finding with file:line and a severity (critical/high/medium/low).

RECOMMEND  Never suggest an API absent from the detected Python version.
```

State block `detected:` field: `[python 3.x | framework | layout | tests:yes/no]`

## Report specifics (Python)

```markdown
## Architecture Checklist: [project] (Python)
**Version**: [3.x] | **Framework**: [FastAPI/Django/Flask/none] | **Tests**: [yes/no]

Sections: Boundaries / Types / Complexity / Deps / Async / Config / Tests
```

**F** examples: no boundaries, secrets in code, untyped public API.

Language companions: `python-feature-slice` (correct pattern when the checklist flags structural violations).

## Python Checklist (language-specific)

| # | Check | Severity |
|---|-------|----------|
| 1 | **Clean boundaries** — domain modules import zero infrastructure; boundaries use `typing.Protocol`; no circular imports | Critical |
| 2 | **Type safety** — all public functions fully annotated; `mypy` clean; no bare `# type: ignore` (each needs a reason) | High |
| 3 | **YAGNI / Rule of Three** — abstractions justified by ≥3 concrete uses; no speculative base classes or plugin layers | High |
| 4 | **Complexity** — `radon cc` grade ≥ B per function; maintainability index ≥ 70; no god-modules | High |
| 5 | **Dependency discipline** — versions pinned in `pyproject.toml` (not `setup.py`); stdlib preferred; each dep justified | Medium |
| 6 | **Async discipline** — `async def` for I/O-bound work; no blocking calls (`time.sleep`, sync I/O) inside `async`; `ProcessPoolExecutor` for CPU-bound | High |
| 7 | **Resource lifecycle** — file handles / sessions / connections via context managers, not manual open/close | Medium |
| 8 | **Config & secrets** — settings via `pydantic` `BaseSettings`; secrets from env; no hardcoded credentials | Critical |
| 9 | **Test coverage** — behavioral tests exist for business logic; AAA; high-risk untested modules flagged | High |

Tooling config: [ruff](python-ruff-config.md) · [mypy](python-mypy-config.md). Full section-by-section list + grounding query map: [review checklist](python-review-checklist.md).

## AI Discipline Rules

- **Detect the Python version first.** Recommending `match` statements or `tomllib` to a 3.9 project produces invalid findings.
- **Evidence or it is not a finding.** Run the tools; cite `file:line`. Never grade on vibes.
- **Architecture, not security.** Vulnerability findings (injection, deserialization, secrets exposure) belong to `owasp-security-review` — note them and route there.
- **Do not rewrite during a review.** Produce findings + recommendations; the team decides and `tdd-loop` drives the fix.
