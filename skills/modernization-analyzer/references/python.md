# Python Modernization Path

Entry file for the Python stack of `modernization-analyzer`. Load it at the end of DETECT, before SCAN.

**Deeper files (load on demand):** `python-scan-commands.md` (SCAN detection commands + migration-path
catalog) · `python-migration-risk-matrix.md` (scoring + full risk table) · `python-domain-principles.md`
(10 domain principles + KB lookups) · `python-discipline-and-recovery.md` (WRONG/RIGHT rules,
anti-patterns, error recovery) · `python-assessment-summary-template.md` (REPORT deliverable) ·
`python-compatibility-patterns.md` (Python 2→3, sync→async, Flask→FastAPI before/after).

> "The best time to modernize was five years ago. The second best time is now."
> -- Adapted from software engineering practice

## Context

Legacy Python codebases accumulate technical debt in predictable patterns: Python 2 syntax that
`2to3` can partially fix, synchronous I/O that blocks under load, monolithic Flask/Django apps that
resist scaling, `requirements.txt` files with unpinned dependencies, and bare dictionaries where
Pydantic models would provide safety.

Paths: Python 2 to 3.12+, sync to async, Flask/Django monolith to FastAPI, requirements.txt to
pyproject.toml, and bare classes to Pydantic/dataclasses.

**Python-specific constraints:**
- **Preserve business logic unchanged** — the goal is modernization, not reimplementation.
- **Dependencies are the real blockers** — a framework migration blocked by an unmaintained dependency is not viable.
- **Every recommendation must cite evidence** — `grep -r "from flask"` is evidence; "I think this is Flask" is not.

**What this path is NOT:** a migration execution tool (it produces a plan, not code); a code-quality
review (use `architecture-checklist`); a security review (use `owasp-security-review`).

## Phase 1: SCAN
Inventory the codebase: Python version(s); framework (Flask/Django/FastAPI/bare/none); packaging
(`requirements.txt`/`setup.py`/`setup.cfg`/`pyproject.toml`); test framework and coverage; async
usage; ORM/database access pattern; deployment method.
Full detection command set (Python 2 markers, framework greps, packaging, coverage, async,
`lib2to3` diff, `ruff --select UP`, both report-only) is in `python-scan-commands.md`.

## Phase 2: ASSESS
Score each migration path by effort, risk, and blocker potential. The migration-path catalog (tool
+ assessment method) is in `python-scan-commands.md`; scoring dimensions and the full risk table
are in `python-migration-risk-matrix.md`.

## Phase 3: PLAN
Produce a prioritized, phased plan, each phase leaving the app in a working state:
0. **Prerequisites** — tests, CI/CD, Docker (if missing)
1. **Low-risk wins** — packaging, type hints, linting
2. **Framework-independent** — Python version upgrade, dependency updates
3. **Architecture** — service layer extraction, ORM adoption
4. **Framework** — Flask/Django → FastAPI (if applicable)
5. **Async** — sync → async migration (if applicable)
6. **Auth** — authentication modernization (last, highest risk)

## Phase 4: REPORT
Deliver the plan with evidence, risk scores, and effort estimates. Use the risk scoring table in
`python-migration-risk-matrix.md` and the deliverable layout in `python-assessment-summary-template.md`.

Apply the domain principles throughout (`python-domain-principles.md`), and follow the AI
discipline rules in `python-discipline-and-recovery.md` at every phase.

Evidence before recommendation, quantify before scoring, and incremental plans only — with worked
WRONG/RIGHT examples, the 10-row anti-pattern catalog, and error-recovery procedures (tools missing,
unknown dependency compatibility, zero test coverage) — are in `python-discipline-and-recovery.md`.

## State fields (`details:` in `<modernization-state>`)

```
python_version: [2.x / 3.x / unknown]
framework: flask | django | fastapi | bare | unknown
packaging: requirements_txt | setup_py | pyproject_toml | unknown
test_coverage: none | low | medium | high | unknown
async_usage: none | partial | full
```

## Related skills

| Skill | Relationship |
|-------|-------------|
| `architecture-checklist` | Run architecture review after modernization to verify the new structure meets quality gates. |
| `owasp-security-review` | Run security review after framework migration — new frameworks have different security patterns. |
| `alembic-migration-manager` | Database migration is often part of modernization. Use this skill for the migration lifecycle. |
| `fastapi-scaffolder` | When the modernization plan includes FastAPI adoption, use this skill for endpoint scaffolding. |
