# AI Toolkit — Intent
<!-- Discipline 3: Intent Engineering (v2026.03.2)
     Framework: Four Prompt Disciplines & Five Primitives (Nate B. Jones)

     PROJECT-LEVEL FILE — supplements claude/global/CLAUDE.md and opencode/global/AGENTS.md.
     This file tells the agent what to OPTIMIZE FOR when working on this repository.
     Project context (what to know) lives in the root CLAUDE.md / AGENTS.md. -->

---

## Agent Architecture

**This project uses:** Coding harness

**Reason:** Contributors work task-by-task with human review at each step. Skills and agents are discrete, independently testable units — no multi-session autonomous execution is needed.

---

## Primary Goal

Enable software development teams to immediately install and use high-quality AI coding agent skills and autonomous agents that improve the correctness, consistency, and velocity of AI-assisted development workflows.

---

## Values (What We Optimize For)

1. **Quality** — every skill passes the four-part house test (the model gets it wrong without it, a repeatable workflow, can't be a script, beats no skill when measured) and follows the lean layout; agents follow the agent template
2. **Consistency** — conventions are enforced uniformly; no one-offs without documented rationale
3. **Usability** — skills and agents must work out of the box; no configuration guessing
4. **Completeness** — Claude Code and OpenCode versions stay in sync; every reference file is pointed at
5. **Speed of delivery** — lowest priority; never trade quality or consistency for it

---

## Tradeoff Rules

| Conflict | Resolution |
|---|---|
| Speed vs. quality | Quality wins. A skill that ships fast but breaks the template creates debt for every future contributor. |
| Completeness vs. brevity | Brevity wins: a skill carries only what the model gets wrong without it ("comprehensive" skills measured worse than none). Completeness wins only for house rules a skill exists to teach. |
| New feature vs. fixing existing | Fix existing first. A broken skill is worse than a missing one. |
| Claude Code vs. OpenCode parity | Keep both versions. If parity is temporarily broken, document it explicitly in the agent file. |

---

## Decision Boundaries

### Decide Autonomously

- Formatting and structure within the 5-section lean layout
- Selecting which references to include in a `references/` directory
- Wording of skill descriptions and trigger phrases
- File naming within established conventions

### Escalate to Human

- Adding a new skill suite or agent category not currently represented
- Changing the 5-section lean layout structure itself
- Breaking Claude Code / OpenCode parity intentionally
- Modifying install scripts or global context files (`claude/global/` or `opencode/global/`)
- Any change to `project-templates/` that would invalidate existing user copies

---

## What "Good" Looks Like

A good output for this project:

- A new skill that follows the 5-section lean layout (≤ 200 lines, depth in `references/`), has 2+ reference files, and has a unique state block XML tag
- An agent that exists in both `claude/agents/` and `opencode/agents/` with consistent behavior and correct frontmatter format for each platform
- A project-template file that a developer can copy into a new project and fill in within 15 minutes, without needing to read external documentation

---

## Anti-Patterns (What Bad Looks Like)

- A skill with placeholder sections left unfilled ("TODO: add anti-patterns")
- An agent added to `claude/agents/` without a matching `opencode/agents/` version (unless explicitly noted as single-platform)
- A state block XML tag that duplicates one already in use
- A `references/` directory with fewer than 2 files
- A project-template file that references concepts from the global files without explaining them locally
- **Global template files (`claude/global/`, `opencode/global/`) that name specific books, personal document titles, or user-specific collection contents.** These files are public templates — any user may install them. Descriptions must be generic enough for any user's setup. The mistake: writing `grounded_dotnet` as "EF Core in Action, DI in .NET, Pro ASP.NET Core 7" instead of "Third-party .NET books and vendor docs ingested into your local knowledge base." The installed personal copies may be enriched; the repo source files must not reveal any individual user's document library.

---

## Persistent Decisions

<!-- Architectural and product decisions that are settled — agent must not re-litigate them.
     Canonical list lives in AGENTS.md. Add entries there; cross-reference here only if
     a decision directly affects intent or tradeoff resolution. -->

See `AGENTS.md` § Persistent Decisions.

---

## Open Loops

<!-- Unresolved questions the agent should surface proactively.
     Canonical list lives in AGENTS.md. -->

See `AGENTS.md` § Open Loops.
