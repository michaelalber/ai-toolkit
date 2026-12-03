---
date: 2026-11-28T00:00:00
repository: ai-toolkit
topic: "OCR rule set: owner-layer code-review rule docs for open-code-review (ai-toolkit/ocr/)"
tags: [qraspi, questions, ocr, code-review]
phase: Questions (Q)
qraspi_project: ocr-rules
status: awaiting-answers
---

# Questions: OCR rule set for ai-toolkit/ocr/

## How to use this file
Answer each question inline on its `**A:**` line. Resolve every [BLOCKING] item before
Research. Leave non-blocking items unanswered only if you accept the agent's stated assumption.

## Open questions

### Functional scope
1. [BLOCKING] Which of the six priority items from the handoff are in scope for the FIRST
   implementation — all six (AI section, TS/React rewrite, C# ASP.NET/EF/DI, SQL T-SQL+PG,
   Python, Laravel), or a subset (e.g. AI section + security pass only)?
   **A:**
2. Is the deliverable only the rule docs + a sample `rule.json` wiring, or also a README
   explaining deployment (`~/.opencodereview/rule.json`, `<repo>/.opencodereview/rule.json`, `--rule`)?
   **A:**
3. Should the security review pass (handoff section 12, OWASP 2025 gaps + AI/agentic additions)
   be merged into the same priority items, or kept as a separate second wave?
   **A:**

### Quality attributes (the -ilities)
4. [BLOCKING] Precision target: the existing `go.md`-style docs say "favor precision over recall".
   Are false positives on lint-level items (var, ==, typos) acceptable at all, or should the
   rewritten docs drop every bullet a linter enforces (handoff open question #5)?
   **A:**
5. Should every new bullet carry a "do not flag when..." guard (go.md style) and a severity
   label (blocking vs non-blocking), and is that labeling consistent across all sections
   (open question #3)?
   **A:**

### Integration / external systems
6. [BLOCKING] How are the rule docs selected at review time? Per-file glob mapping in
   `rule.json` only, or do we also rely on the upstream sniffer for content-based selection —
   and for the AI rules, does selection key on imports (anthropic/openai/langchain), file
   patterns, or do AI items live inside `python`/`ts` docs (open question #1)?
   **A:**
7. Framework checks (ASP.NET, Laravel, FastAPI): separate rule docs (needs sniffing, e.g.
   `use Illuminate`) or sections inside the language doc (open question #2)? The handoff's
   default assumption is sections inside the language doc — confirm or override.
   **A:**
8. Does the gov/export-control material (handoff 12.5: CUI markings, ITAR/EAR, FIPS-only crypto)
   stay in a private layer only, or should any of it ship in the public `ocr/` rules?
   **A:**

### Compliance / regulatory
9. Should the public rule docs reference OWASP Top 10 2025 labels (A01–A10) and the LLM/Agentic
   categories explicitly, or keep citations generic to stay evergreen?
   **A:**
10. Any licensing/attribution constraint on the rule text (e.g. must stay original prose, no
    verbatim OWASP checklist copying)?
    **A:**

### Deployment / runtime target
11. [BLOCKING] Confirm the deployment target: rules live at `ai-toolkit/ocr/` and are wired per
    user/repo via `~/.opencodereview/rule.json` or `<repo>/.opencodereview/rule.json` / `--rule`.
    Any CI/validation we must satisfy in ai-toolkit itself (e.g. `skill-evals lint`, markdown lint),
    and is `ocr/` excluded from skill/agent/command counts like `tools/` is?
    **A:**
12. Which upstream `open-code-review` version/tags should the rule docs be validated against
    (the handoff reviewed the repo but never ran a rule against the reviewer — false-positive
    rates unknown)?
    **A:**

### Data & domain model
13. SQL dialect scope (open question #4): T-SQL + PostgreSQL assumed; include MySQL and SQLite
    items or not?
    **A:**
14. Language coverage: handoff scope is .NET, Python, PHP, React/TS, AI, SQL. Confirm Go, Java, Rust
    rule docs are out of scope for this wave.
    **A:**

## Assumptions (only if not answered above)
- Scope defaults to all six priority items + the section-12 security pass, in the handoff's
  priority order (AI section first), unless Q1 says otherwise.
- Framework checks live as sections inside the language rule docs (not separate docs), unless
  Q7 overrides.
- Rule docs follow the `go.md` style: precision-over-recall preamble, verify-before-claim,
  no duplicating deterministic tooling, every bullet ends with a "do not flag when..." guard.
- Gov/export-control items stay private (not shipped in public `ocr/`).
- `ocr/` is documentation + JSON config, excluded from skill/agent/command tallies like `tools/`,
  with a README covering the three deployment paths.
