# AI Toolkit — Project Context

> **Mirror pair — edit both copies together.** This repository keeps `CLAUDE.md` and `AGENTS.md`
> byte-for-byte identical. Claude Code reads `CLAUDE.md`; OpenCode and Pi read `AGENTS.md`. They are
> the same document under two filenames — any change to one MUST be made to the other. (Verify with
> `diff CLAUDE.md AGENTS.md` — it should print nothing.)

This is the **project-level** context file. It *supplements*, and does not replace, the global
standards installed at `~/.claude/` (Claude Code), `~/.config/opencode/` (OpenCode), and
`~/.pi/agent/` (Pi). Global standards — coding style, security rules, quality gates, the
grounding/MCP workflow, and the Session Boot Ritual — live in those global files and are not
repeated here. Related project context files: `intent.md` (goals, values, tradeoff hierarchy),
`constraints.md` (musts, must-nots, escalation triggers), `evals.md` (test cases and CI gates).

---

## Project Overview

- **Name:** AI Toolkit
- **Purpose:** A collection of 41 shareable skills and autonomous agents for AI-assisted software development. Supports Claude Code, OpenCode, and Pi. Edge AI, ML, robotics, and industrial-automation skills live in the companion `edge-ai-robotics-automation-toolkit`.
- **Phase:** Maintain — stable toolkit; work consists of adding new skills/agents, fixing existing ones, and keeping platform parity.
- **Jira project key:** N/A — task specs are tracked in conversation context or ad hoc
- **Definition of success:** Every skill and agent installs cleanly, follows its template (skills: the house rules and lean layout; agents: the agent section template), and works out of the box without requiring external documentation.

---

## Technology Stack

- **Content format:** Markdown + YAML frontmatter — no compiled language, no build system
- **Agent platforms:** Claude Code (claude.ai/code), OpenCode, and Pi (pi.dev / Ollama local models)
- **Global install targets:** `~/.claude/` (Claude Code), `~/.config/opencode/` (OpenCode), `~/.pi/agent/` (Pi)
- **Package manager:** None for skills/agents; `bun` used in `opencode/global/` for OpenCode config dependencies

---

## Architecture

- **Pattern:** Flat directories by domain — skills, agents, global config, and project templates are siblings, not layers
- **Two-level context stack:**
  - `claude/global/CLAUDE.md` + `opencode/global/AGENTS.md` + `pi/global/AGENTS.md` — universal standards, installed once globally
  - `CLAUDE.md` (root) + `AGENTS.md` (root) — this repo's context only (this mirrored file)
- **Key directories:**
  - `skills/<name>/` — skill definition (`SKILL.md`) + supporting docs (`references/`); flat, no `team`/`professional` subdirectory — Claude Code only discovers `skills/<name>/SKILL.md` one level deep, so the `audience:` frontmatter field is metadata only (it no longer selects an install subdirectory for skills; it still does for `claude/agents/` and `opencode/agents/`, which keep their `team`/`professional` split)
  - `claude/agents/` — Claude Code agent definitions, flat (`.md` with `skills:` frontmatter array)
  - `opencode/agents/` — OpenCode agent definitions, flat (`.md` with boolean tool flags + `skill()` body calls)
  - `claude/commands/` — Claude Code user-invoked slash commands with shell injection (flat, no audience subdir)
  - `opencode/commands/` — OpenCode command equivalents with agent routing and subtask isolation (flat)
  - `claude/global/` — global Claude Code files installed to `~/.claude/`
  - `claude/global/settings.json` — permissions (allow/deny/ask) + hook wiring (PreToolUse credential + shell-exec-chain stops, PostToolUse bash audit log + build/lint gates) + status line; merged into `~/.claude/settings.json`
  - `claude/global/hooks/` — hook script bodies (`*.sh`), installed to `~/.claude/hooks/`; `settings.json` references them by path
  - `opencode/global/` — global OpenCode files installed to `~/.config/opencode/`
  - `pi/global/` — global Pi files installed to `~/.pi/agent/`
  - `project-templates/` — context file templates users copy into their own project roots (do not edit globally)
  - `tools/` — standalone runnable utilities that are not skills/agents/commands (e.g. `tools/pdf2md/`, `tools/web2md/`, `tools/code2md/`, `tools/ollama-evals/`); excluded from primitive counts and parity checks
- **Platform primitive support** — harness and model provider are orthogonal (all three run local
  or cloud models); what differs is which primitives each harness natively supports:

  | Primitive | Claude Code | OpenCode | Pi |
  |---|---|---|---|
  | Skills | yes | yes | yes — same `skills/` tree, `/skill:<name>` to invoke |
  | Commands | `claude/commands/` | `opencode/commands/` | prompt templates (`~/.pi/agent/prompts/*.md`) — args only, **no `!` shell injection** |
  | Agents / subagents | yes | yes | **no** — Pi extensions cannot spawn child agents |
  | Hooks | shell, `settings.json` | yes | TypeScript extension events (`tool_call` can block, `tool_result` can rewrite) |
  | MCP | native | native | via an extension; `grounded-code-mcp` also ships a CLI Pi calls directly |

  **Pi is a first-class target for skills and commands, and deliberately not for agents** — the
  boundary is Pi's capability surface plus the local model tier, not neglect. Multi-phase work
  still runs on Pi: QRSPI/QRASPI phases are artifact-gated (each phase reads a markdown artifact
  and writes the next), so the human drives phase-to-phase where the agents would.
- **Non-obvious constraints:** `claude/global/`, `opencode/global/`, and `pi/global/` files affect every project on the user's machine — changes require explicit human approval before committing

---

## Quick Reference

- **Skills:** `skills/<n>/SKILL.md` — flat, no subdir; `audience:` frontmatter (`team` | `professional`) is metadata only. lean layout (required: Core Philosophy + Workflow; depth → `references/`), gold standard: `skills/tdd-loop/SKILL.md`
- **Agents:** `claude/agents/<n>.md` (Claude Code) | `opencode/agents/<n>.md` (OpenCode) — flat, must stay in parity
- **Commands:** `claude/commands/<n>.md` (Claude Code) | `opencode/commands/<n>.md` (OpenCode) — flat, no audience subdir
- **Global files:** `claude/global/` → installs to `~/.claude/` | `opencode/global/` → installs to `~/.config/opencode/` | `pi/global/` → installs to `~/.pi/agent/`
- **Hooks:** `claude/global/settings.json` (wiring) + `claude/global/hooks/*.sh` (bodies) — credential + shell-exec-chain stops (PreToolUse), bash audit log + post-write build/lint gates (PostToolUse)
- **Permissions:** the `permissions` key of `claude/global/settings.json` — bash/read/edit allow, deny and ask arrays
- **Project templates:** `project-templates/` — copy into target project roots, do not edit globally

---

## Key Files

| File | Why It Matters |
|---|---|
| `skills/tdd-loop/SKILL.md` | Gold standard for the lean skill layout (depth in `references/`) |
| `project-templates/AGENTS.md` | Template pattern this file follows |
| `claude/global/CLAUDE.md` | Global Claude Code standards — do not duplicate here |
| `opencode/global/AGENTS.md` | Global OpenCode standards — do not duplicate here |
| `pi/global/AGENTS.md` | Global Pi standards — do not duplicate here |
| `intent.md` | Goals, values, tradeoff hierarchy, and persistent decisions for this repo |
| `constraints.md` | Contribution constraints — read before any task |
| `tools/pdf2md/` | Standalone Python utility (not a skill/agent/command): converts PDFs to RAG-ready Markdown. Self-contained `pyproject.toml` + tests; see its `README.md`. |
| `tools/web2md/` | Standalone Python utility: converts web pages and documentation sites to RAG-ready Markdown via docling. Supports single-page, crawl, and sitemap modes. Self-contained `pyproject.toml` + tests; see its `README.md`. |
| `tools/code2md/` | Standalone Python utility: converts a codebase to language-tagged Markdown for RAG ingestion. Self-contained `pyproject.toml` + tests; see its `README.md`. |
| `tools/ollama-evals/` | Standalone Python utility: evaluates and regression-tests local Ollama models (coding via code-execution, chat via LLM-as-judge, tool-use, structured JSON-schema). Frontend-agnostic — measures the model behind Pi / Goose / Open WebUI once at the `/v1` API. Model-vs-model comparison matrix + non-zero-exit regression gate; local rubric judge (offline) with optional DeepEval/remote. Self-contained `pyproject.toml` + tests; see its `README.md`. |
| `tools/skill-evals/` | Standalone Python utility: the executable eval harness for `skills/`. **L1** structural lint (no model, 30+ rules, exits non-zero), **L2** routing eval (does the model pick the right skill?), **L3** output quality (SKILL.md as system prompt, judged against that skill's own criteria), **L4** rubric scorecard (skill-creator's 10 dimensions, one judge call each). Reuses `tools/ollama-evals` for the client/judge/compare/report spine. Implements `evals.md`; run `skill-evals lint` before committing any skill change. |

---

## Skill Conventions

Each skill lives in `skills/<name>/` with a `SKILL.md` and a `references/` directory — flat, no
`team`/`professional` subdirectory. Claude Code only discovers `skills/<name>/SKILL.md` one level
deep, so nesting by audience breaks discovery. `claude/agents/` and `opencode/agents/` are flat too
(see the 2026-08-08 Persistent Decision). The `audience:` frontmatter field (`team` | `professional`)
is retained as pure metadata — it groups a skill (and its paired agent, if any) into the README's
Team/Professional sections but no longer selects an install path anywhere — and is backfilled by
`scripts/add_frontmatter.py`, which now walks `skills/*/`.

### SKILL.md Frontmatter

```yaml
---
name: skill-name
audience: team  # team | professional — metadata; selects the install subdir for this skill's paired agent (if any), not for the skill itself
description: >
  What the skill does. Trigger phrases like "keyword1", "keyword2".
disable-model-invocation: true  # optional: prevents auto-invocation; use for interactive or conversational skills
---
```

### House Rules (2026-12-15)

A skill exists only if **all four** hold:

1. **The model gets it wrong without it.** It carries house rules or conventions, not what the model already knows.
2. **It is a repeatable workflow you actually run**, not a one-off.
3. **It can't be a script, template or tool.**
4. **It beats no skill on a measured task** — an L2 (routing) or L3 (output) run in `tools/skill-evals`.

`skill-evals lint` checks integrity (pointers resolve, tags have one owner, budgets, frontmatter);
it cannot check quality. Test 4 is the quality gate.

### Skill Tiers

| Tier | When to use | SKILL.md size | References |
|------|------------|--------------|------------|
| **Minimal** | Mode switches, conversational tools, single-instruction skills, thin workflow-phase drivers (≤ ~40 imperative directives) | ≤ 100 lines | optional |
| **Full-template** | Domain-expert skills with a workflow | ≤ 200 lines (depth → `references/`) | optional — add a file only for depth the model needs |

Minimal-tier skills have no prescribed section structure — just focused instructions.
Full-template skills follow the **lean layout** below. Every always-loaded section is a
per-invocation token tax, so depth — principle tables, anti-patterns, discipline rules, recovery
steps, and code/report templates — lives in `references/` and loads just-in-time, not in SKILL.md.

### Description Format

The description field is the **only thing the model sees when deciding which skill to load**. Quality here determines trigger reliability.

- Max 1024 chars
- Third person: "Scaffolds...", "Audits...", "Extracts..." — not "I will..." or "You can..."
- First sentence: what the skill does
- Second sentence: "Use when [specific trigger scenarios]"
- Include "Do NOT use when..." for negative triggers

**Good:**
```yaml
description: >
  Scaffolds NuGet package metadata, CI/CD pipeline, and test harness.
  Use when publishing a new library to NuGet.org. Do NOT use for
  internal workspace-only libraries; use feature-slice instead.
```

**Bad (too vague — triggers on everything):**
```yaml
description: >
  A comprehensive and powerful tool for NuGet package management.
  Very useful for .NET developers.
```

### Lean Layout (in order)

A full-template SKILL.md carries only what the model needs to *act*. Everything else is depth that
loads on demand from `references/`. Required sections are marked; the rest are optional and, when
present, come in this order (SK021/SK022). No other `##` sections (SK023).

1. **Title** -- `# Skill Name`. No epigraph needed.
2. **Core Philosophy** (required) -- design rationale + a numbered **Non-Negotiable Constraints**
   list (3–6): the rules the model gets wrong without this skill.
3. **Workflow** (required) -- phased lifecycle (e.g., DETECT, SCAN, REPORT, RECOMMEND) in one
   compact block, with exit criteria. Decision trees and long step prose go to `references/`.
4. **State Block** (optional) -- a unique XML tag (e.g., `<tdd-state>`) with 3–5 fields, only for a
   multi-turn skill with no progress file on disk.
5. **Output Template** (optional) -- **pointers** to the report/code templates in `references/`, not
   the templates inline.
6. **Integration with Other Skills** (optional) -- name the skills this one hands off to; every
   name must resolve (SK050).

**Pushed to `references/` (depth, loaded just-in-time):** house conventions, decision tables and
code/report templates the model would otherwise get wrong. Every reference file is named by a
pointer in SKILL.md (SK043), and files over 100 lines open with a table of contents. Don't write
generic background the model already knows.

Gold-standard lean example: `skills/tdd-loop/SKILL.md`.

### When Adding a Skill

**Choose a tier first** (see the Skill Tiers table above). Set `audience:` in the frontmatter
(`team` | `professional`) — pure metadata, grouping the skill (and its paired agent, if any) into
the README's Team/Professional sections. `scripts/add_frontmatter.py` backfills it when missing.

**Minimal-tier steps:**
1. Create `skills/<new-name>/SKILL.md` with focused instructions (no template to copy)
2. Add `disable-model-invocation: true` for interactive or conversational skills
3. Add `skills/<new-name>/references/` only if there is depth to split out
4. Skip the agent/command/registration steps below unless the skill is user-invocable

**Full-template steps:**
1. Check the four-part test above; copy the gold standard's layout: `mkdir -p skills/<new-name> && cp skills/tdd-loop/SKILL.md skills/<new-name>/`
2. Lean layout — Core Philosophy + Workflow required, optional sections only when they earn their place; push depth to `references/`
3. Measure it: an L2 or L3 run with and without the skill (test 4)
4. Add agent entries in **both** `claude/agents/` and `opencode/agents/`
5. Add command entries in **both** `claude/commands/` and `opencode/commands/` if user-invocable
6. Update counts and tables: README.md badge + at-a-glance + structure comments; this file's Purpose line + Open Loops + Skill Suites table
7. Add a Green / Yellow / Red entry for the new skill in `pi/SKILLS-local.md`

---

## Agent Conventions

Agents exist in two flavors with identical behavior but different formats:

### Claude Code (`claude/agents/<name>.md`)

```yaml
---
name: agent-name
description: What the agent does
tools: Read, Edit, Write, Bash, Glob, Grep
model: inherit
skills:
  - skill-name-1
  - skill-name-2
---
```

### OpenCode (`opencode/agents/<name>.md`)

```yaml
---
description: What the agent does
mode: subagent
tools:
  read: true
  edit: true
  write: true
  bash: true
  glob: true
  grep: true
---
```

Key difference: Claude uses `skills:` array in frontmatter; OpenCode uses `skill({ name: "..." })` calls in the body.

### 10 Mandatory Agent Sections (in order)

1. Title + Epigraph
2. Core Philosophy
3. Guardrails
4. Autonomous Protocol
5. Self-Check Loops
6. Error Recovery
7. AI Discipline Rules
8. Session Template
9. State Block (unique XML tag per agent, e.g., `<tdd-state>`, `<code-review-state>`)
10. Completion Criteria

---

## Command Conventions

Commands are user-invoked (typed as `/command-name`). Use `!` shell injection to give the agent
live state before it acts. Skills are model-invoked — different primitive, different directory.

**Claude Code format:**
```markdown
---
description: What it does. Trigger phrase for slash-command discovery.
allowed-tools: Bash(dotnet test:*), Read, Edit
---

<live_state>
!`command that captures current state`
</live_state>

Instruction using the injected state above.
```

**OpenCode additions** — `agent:`, `subtask:`, optional `model:`:
```markdown
---
description: What it does.
agent: build
subtask: true
---
```

Use `subtask: true` for read-heavy commands (review, research, context-prime).
Use `subtask: false` for commands that write files (new-feature, migrate) — they need primary context.

---

## Hook Enforcement (settings.json)

`claude/global/settings.json` installs deterministic hooks that run outside the LLM:

| Hook | Matcher | Action |
|------|---------|--------|
| PreToolUse | `^Bash$` | Shell-exec-chain scan (pipe-to-shell, `find -exec sh`) — exit 2 blocks the call |
| PreToolUse | `^(Write\|Edit\|NotebookEdit)$` | Credential pattern scan of the content being written — exit 2 blocks the call |
| PostToolUse | `^Bash$` | Appends the command to `~/.claude/logs/bash-audit.log` |
| PostToolUse | `^(Write\|Edit)$` | Dispatches by extension: `.cs` → build the owning `.csproj`, `.csproj` → restore it, `.py` → `ruff check` (advisory) |

Hook bodies live in `claude/global/hooks/*.sh` and install to `~/.claude/hooks/`; `settings.json`
only references them by path. Three rules govern whether a hook works at all — each has silently
disabled these hooks before:

- **`matcher` matches the tool NAME only**, as a literal or unanchored regex. Permission-rule
  syntax (`Bash(*)`, `Write(*.cs)`) does **not** work here and matches nothing. Filter by file
  extension inside the script, or with the hook's separate `if` field (`"if": "Edit(*.cs)"`, tool
  events only), never in the matcher.
- **Tool input arrives as JSON on stdin** — read it with `jq` (`.tool_input.command`,
  `.tool_input.file_path`). There are no `CLAUDE_TOOL_INPUT_*` environment variables; referencing
  them yields an empty string and the hook fails **open**, silently allowing what it should block.
- **Exit 2 blocks only on PreToolUse.** PostToolUse runs after the tool call and cannot block —
  its output is advisory. Messages must go to **stderr** to be surfaced.

A misconfigured hook produces no error — it simply never runs. Verify with the checks in
`claude/global/README.md` rather than assuming.

These run regardless of model instruction and cannot be bypassed by prompt injection. Permissions
(interactive allow/deny/ask) live in the same file under `permissions` — hooks for deterministic
enforcement, permissions for interactive approval. One file because `~/.claude/settings.json` is
the only user-scope settings file Claude Code reads; `settings.local.json` is project-scope only.

---

## Contributor Validation

No compiled artifacts. Validation is structural.

```bash
# Count skills
find skills -name "SKILL.md" | wc -l

# Structural check for every skill (required sections, pointers, budgets)
cd tools/skill-evals && uv run skill-evals lint && cd ../..

# Check agent parity (counts must match) — agents live under team/ and professional/ subdirs
find claude/agents -name "*.md" | wc -l
find opencode/agents -name "*.md" | wc -l

# Check command parity (counts must match) — commands are flat
ls claude/commands/*.md | wc -l
ls opencode/commands/*.md | wc -l

# Confirm this mirror pair is in sync (should print nothing)
diff CLAUDE.md AGENTS.md
```

---

## Editing Guidelines

- Follow the house rules and lean layout when creating or modifying skills; push depth to `references/`.
- Keep both `claude/agents/` and `opencode/agents/` versions in sync.
- `references/` is optional; every file in it is pointed at from SKILL.md.
- State block XML tags, where a skill has one, must be unique across all skills and agents (or shared within a declared family).
- Frontmatter `description` fields must include trigger phrases for slash-command discovery.
- In Python code examples, avoid PyTorch evaluation mode calls that trigger security hooks. Use `model.train(False)` instead.
- **Keep `CLAUDE.md` and `AGENTS.md` byte-identical** — any edit to one must be made to the other; confirm with `diff CLAUDE.md AGENTS.md`.

---

## Global File Caution

Files in `claude/global/`, `opencode/global/`, and `pi/global/` affect **every project on the user's machine** after install.
Changes to any global file require explicit review before committing.
Do not batch-edit them alongside skill or agent changes.

**These files are public templates.** Never embed specific book titles, personal document names,
personal file paths, or user-specific tool references in them. Collection descriptions must describe
topic domains only (e.g., "Rust language: ownership, async, Tokio"), not the specific documents a
particular user has ingested. Personal enrichment belongs in the installed copies
(`~/.claude/CLAUDE.md`, `~/.config/opencode/AGENTS.md`, `~/.pi/agent/AGENTS.md`), not the repo source.

---

## Persistent Decisions

| Date | Decision | Rationale |
|---|---|---|
| 2026-03-01 | 10-section template for skills and agents | Enforces completeness; gold standard is `skills/professional/architecture-review/SKILL.md` |
| 2026-03-01 | Claude Code uses `skills:` frontmatter array; OpenCode uses `skill()` body calls | Platform format requirements differ; behavior must be identical |
| 2026-04-18 | Specs live in Jira / Confluence, not local `spec.md` | Professional dev workflow; `spec.md` creates stale duplicates |
| 2026-04-18 | `project-templates/` renamed from `templates/` | "project-templates" makes the scope explicit — these are not global files |
| 2026-04-18 | Global files live in `claude/global/` and `opencode/global/` | Separates global standards from project-level context; aligns with install script targets |
| 2026-04-24 | Pi global files live in `pi/global/`; AGENTS.md installs to `~/.pi/agent/`; SYSTEM.md is a per-project template | Pi's `SYSTEM.md` is project-scoped (not a global config file); keeping it in `pi/global/` as a user-copyable template matches Pi's per-project design |
| 2026-04-24 | Commands layer added alongside agents | Commands are user-invoked (typed as `/command-name`); skills are model-invoked (autonomous). Different primitives, same platform directory scope. |
| 2026-04-24 | Hooks in `settings.json`, permissions in `settings.local.json` | Separation of concerns — deterministic enforcement (hooks) vs. interactive approval (permissions). Keep in separate files. |
| 2026-04-25 | Two-tier skill system: minimal (≤ 100 lines, ≥ 1 reference) and full-template (10 sections, ≤ 400 lines, ≥ 2 references) | Ported from mattpocock/skills — minimal tier handles mode switches, conversational tools, and single-instruction skills without the overhead of the 10-section template. |
| 2026-04-25 | `disable-model-invocation: true` frontmatter for interactive/conversational skills | Ported from mattpocock/skills — prevents auto-invocation by the model; grill-me and grill-with-docs use this. |
| 2026-04-26 | Global template files (`claude/global/`, `opencode/global/`) must contain only generic, domain-level descriptions — no specific book titles, personal document names, or user-specific tool references | These files are public templates installable by any user. Personal enrichment belongs in the installed copies (`~/.claude/CLAUDE.md`, `~/.config/opencode/AGENTS.md`), not the repo source. |
| 2026-06-02 | QRSPI replaces RPI: deprecate the 4 rpi-* skills + `rpi-planner`/`rpi-implement` agents now (`disable-model-invocation: true` on skills + `DEPRECATED` description prefix); remove all rpi-* files at sunset ~2026-09-01 (Slice 7). The 3 read-only subagents were renamed `research-*` (workflow-neutral) and kept. | RPI delivered poor results (instruction-budget overflow, magic-words dependency, plan-reading illusion). Coexistence leaves the poor-outcome path discoverable; QRSPI is its replacement, so RPI is deprecated then removed. |
| 2026-06-02 | QRSPI vendors **0 new primitive skills** — `qrspi-implement` references the existing `tdd` skill as its inner loop; `qrspi-spec`/`qrspi-plan` carry the vertical-slice gate in their own content; all five cross-link `tdd` and the `*-feature-slice` scaffolders via Integration | `tdd` already IS the canonical RED-GREEN-REFACTOR loop purpose-built as a shared inner loop; a new `red-green-refactor` skill would be ~100% duplication. Honors DRY and the "Companion Skills" non-overlap doctrine. |
| 2026-06-02 | Minimal-tier definition broadened to include **thin, self-sufficient workflow-phase drivers (≤ ~40 imperative directives)**. All five `qrspi-*` phase skills use the minimal tier (≤ 100 lines, ≥ 1 reference), self-sufficient when invoked directly, overflow pushed to `references/` loaded just-in-time | QRSPI exists because prompts past ~150–200 instructions degrade; the full 10-section template reproduces the exact bloat QRSPI was created to fix, and is worst on smaller local models. Every section is an always-on per-invocation token tax. |
| 2026-06-02 | QRSPI artifacts co-locate in a per-feature folder `thoughts/shared/qrspi/YYYY-MM-DD-{slug}/` (`questions.md`, `research.md`, `spec.md`, `plan.md`, `implementation/slice-NN-*.md`) rather than scattering across `thoughts/shared/research|plans/` | QRSPI produces five tightly-coupled artifacts per feature; co-locating them makes a fresh session cheap (read the folder, not the transcript) and gives each slice log a clean resumption point. `spec.md`/`plan.md` carry a lifecycle `status:` (the `approved` gate blocks `qrspi-implement`). |
| 2026-06-03 | QRASPI greenfield workflow added: six phases Q→R→A→S→P→I + a terminal graduation handoff, the greenfield (V0/V1) counterpart to QRSPI. **2-agent topology split by edit access**: `qraspi-orchestrator` (no-Edit: Questions/Research/Architecture/Plan/Graduate) + `qraspi-builder` (Edit: Skeleton/Implement). | Greenfield's edit boundary differs from QRSPI's (Skeleton and Implement write source; Q/R/A/P/graduate are markdown), but it still splits cleanly into who-may-edit. A 3rd agent buys nothing — Skeleton and Implement share tools and the green-gate philosophy. QRASPI maps a problem domain; QRSPI maps an existing codebase. |
| 2026-06-03 | QRASPI extracts **one** new primitive skill, `fitness-functions` — the first new primitive since the QRSPI "vendored 0 primitives" decision. ADR-writing, C4, and walking-skeleton scaffolding were instead **folded** into the phase skills + `references/`. | `fitness-functions` has ≥2 callers (`qraspi-architecture` specifies them, `qraspi-skeleton` lands them as CI gates) and cross-workflow reuse (a brownfield QRSPI feature can add a CI-gate fitness function); no existing skill covers the surface (`dependency-mapper` covers only the coupling-metric category). The doctrine holds in spirit: extract only at ≥2 callers with no existing cover. |
| 2026-06-03 | QRASPI artifacts co-locate per project in `thoughts/shared/qraspi/YYYY-MM-DD-{slug}/` with **per-slice** `plan-{slice}.md` + `implementation-log-{slice}.md` (vs QRSPI's single `plan.md` + `implementation/slice-NN-*.md`); accepted ADRs live in the **target repo's** `docs/adr/NNNN-*.md`. | Greenfield grows slice-by-slice on the skeleton, so Plan/Implement run once per slice (default: the next unbuilt backlog slice from `skeleton.md`). ADRs are project artifacts QRSPI later reads, so they belong in the repo, not the qraspi feature folder. |
| 2026-06-03 | QRASPI ADRs use the **MADR** template (Title/Status/Context/Considered Options/Decision/Consequences) with **≥2 alternatives required** and an align-before-lock gate (proposed → human aligns → accepted). | "Alternatives Considered" is a MADR/Tyree addition, not original Nygard; QRASPI requires alternatives so a fait-accompli ADR cannot reach WRITE, and MADR carries them natively. `architecture-journal` keeps its own ADR variant; QRASPI's MADR template lives in `qraspi-architecture/references/adr-template.md`. |
| 2026-06-03 | QRASPI C4 diagrams use **Mermaid** `C4Context`/`C4Container` (Context + Container levels only). | The repo is markdown-native with no build system; Mermaid renders inline in GitHub/Codeberg/VS Code, is diffable, and is AI-generatable. Structurizr DSL is richer but needs tooling the repo lacks. |
| 2026-06-03 | QRASPI Skeleton's exit gate is **CI green** — a real CI/test run (build + unit + lint + fitness gates) exiting 0, captured as `ci_green`, never a claim. Hardware archetypes: host gates green + device-deploy as a documented manual gate. | A walking skeleton is executable by definition; an aspirational scaffold defeats the phase. The fitness functions `qraspi-architecture` specified are wired by `fitness-functions` and must pass as part of CI green; `qraspi-implement` keeps them green per slice. |
| 2026-06-03 | Deprecate `spec-implement` alongside RPI (`disable-model-invocation: true` + `DEPRECATED` description prefix; removal at sunset ~2026-09-01). Its `rpi-*` pointers in `spec-implement`, `tdd`, and `spec-coach` were scrubbed to QRSPI/QRASPI. | `spec-implement` was branded "the greenfield counterpart to RPI" and routed to the now-deprecated `/rpi-research` in five places; QRASPI (greenfield) and QRSPI (brownfield) subsume its spec → criteria → per-slice TDD flow with artifact-gated phases. Leaving it live keeps a stale path to a sunset workflow discoverable. |
| 2026-06-03 | Cross-language **architecture + security parity** for .NET/Python/PHP/Rust. Architecture: four `<lang>-architecture-checklist` skills sharing an identical Core Values + `DETECT→SCAN→REPORT(A–F)→RECOMMEND` workflow + output, differing only in language checks/tooling; `python-arch-review` (a misfit TDD-authoring hybrid) renamed/re-scoped to `python-architecture-checklist`; `php-architecture-checklist` created. Security: four `<lang>-security-review` bases share an OWASP core; **gov collapses to ONE language-agnostic `security-review-federal` overlay** (NIST 800-53 · CUI · DOE · POA&M · EO 14028 + per-language FIPS table), replacing `dotnet-security-review-federal` + `python-security-review-federal`. All trimmed lean; depth in `references/`. | User wants the four languages "in sync" (same workflow/values, language-specific specifics) and lean. Per-language skills (not one detecting skill) preserve trigger routing and match every other family. The federal overlay is ~80% language-agnostic policy, so one shared skill gives gov parity for all four languages at once and one place to keep NIST/CUI/POA&M in sync — far leaner than duplicating it 4×. `python-arch-review` was the lone misfit whose triggers collided with `tdd`/`python-feature-slice`/`python-security-review`. |
| 2026-06-03 | **React skill family** added (first frontend family), mirroring the .NET/Python/PHP/Rust families: `react-architecture-checklist`, `react-security-review`, `react-feature-slice`, `react-component-scaffolder`, `react-app-scaffolder`, `react-modernization-analyzer` (6 skills) + 6 agents in both runtimes (`react-feature-slice-agent`, `react-component-scaffold-agent`, `react-app-scaffold-agent`, `react-security-agent`, `react-modernization-agent`, `react-arch-checklist-agent`). React is a frontend library, so two backend archetypes were **remapped**: the HTTP `api-scaffolder` slot → `react-component-scaffolder` + `react-app-scaffolder` (the component/app is the front-end "unit"), and the DB `migration-manager` slot → `react-modernization-analyzer` (class→hooks, CRA→Vite, 17→18→19, JS→TS); the `*-package-scaffold` (npm) archetype was **dropped** to keep the family at the standard 6 skills. Federal overlay gained a React/TS FIPS row; `security-review` command dispatch adds `react`. | User asked for React "to mirror the php, python, etc." The remapping keeps the family the same size and shape while respecting that a frontend library has no HTTP endpoint or DB migration. **Grounding gap noted:** the KB has no React corpus (`grounded_javascript` is JS/TS + Vue, not React), so every React skill grounds TS via `collection="javascript"`, a11y via `collection="ui_ux"`, OWASP via `collection="internal"`, and cites **react.dev** as the primary authority. Follow-up (separate repo): add a `grounded_react` collection to grounded-code-mcp. |
| 2026-06-03 | Consolidate the TDD cluster 8→5. **Delete** `tdd-implementer` and `tdd-refactor` — their per-phase content folds into the canonical `tdd` skill's GREEN/REFACTOR sections + `references/` (green idioms, `code-smells`, `refactoring-catalog`, loaded on demand). **Merge** `tdd-verify` into `evaluate-tests` as a second "TDD compliance" mode (commit-history scorecard + AI anti-patterns). **Keep** `tdd` (the one loop), `tdd-agent` + `tdd-pair` (operating modes that defer to `tdd`), `evaluate-tests`, `test-scaffold`. Agents `tdd-agent`/`test-generation-agent` updated; no agent/command count change. | Eight overlapping TDD skills created an unanswerable routing question ("for GREEN, use `tdd` or `tdd-implementer`?"). The per-phase skills re-derived single phases of the loop `tdd` already owned whole, and the two auditors (`tdd-verify`, `evaluate-tests`) overlapped. One loop + modes + one auditor is focused and token-efficient; depth moved to load-on-demand `references/`. TDD/RGR is critical to AI-agent coding — clarity of "which skill" matters most here. |
| 2026-06-03 | **Full-template tier adopts the 5-section lean layout**, retiring the "10 Mandatory Sections" standard. SKILL.md keeps only Title+Epigraph · Core Philosophy (with a Non-Negotiable Constraints list) · Workflow · State Block · Output Template (pointers) · Integration. The four heavy sections — Domain Principles table, AI Discipline (WRONG/RIGHT), Anti-Patterns table, Error Recovery — plus all code/report templates move to `references/`, loaded just-in-time. Size budget drops 400 → 200 lines. Gold standard moves from `architecture-review` (10-section) to `qraspi-skeleton` + `cargo-package-scaffold`. Rollout migrates the heaviest full-template skills first (Tier A); pilot `cargo-package-scaffold` went 367 → 103 lines with zero information loss. | The 10-section template "reproduces the exact bloat QRSPI was created to fix" (2026-06-02 decision): every always-loaded section is a per-invocation token tax, worst on smaller local models. The qraspi/qrspi family proved the 5-section shape in production. Depth is preserved (relocated, not deleted) and stays discoverable via mandatory pointers in SKILL.md, so trigger reliability and authority are unaffected while the always-on token cost drops ~60–70%. |
| 2026-06-19 | **RPI sunset executed early (Slice 7, originally scheduled ~2026-09-01).** Deleted the 4 `rpi-*` skill dirs + `spec-implement`, and the `rpi-planner`/`rpi-implement` agents in both runtimes; scrubbed all live `rpi-*` references from README, `pi/SKILLS-local.md`, `docs/`, and the `qrspi-*`/`session-context`/`spec-coach` skills. Counts: skills 103→98, agents 49/49→47/47, commands unchanged. The 3 read-only `research-*` subagents stay. | Both workflows were already deprecated (`disable-model-invocation: true` + `DEPRECATED` prefix); pulling the sunset forward removes the dead path now instead of carrying it to September. QRSPI (brownfield) + QRASPI (greenfield) fully subsume RPI and `spec-implement`. Historical `thoughts/` logs left intact as records. |
| 2026-06-20 | **Quality prune: dropped 8 skills + 2 paired agents.** Removed the device-specific edge/IoT/robotics cluster — `picar-x-behavior`, `jetson-deploy`, `sensor-integration`, `edge-cv-pipeline`, `fleet-management`, `anomaly-detection` (professional) — plus `caveman` (communication-mode gimmick, Pocock port) and `tdd-pair` (over-segmented third TDD variant; `tdd` + `tdd-agent` cover the loop + autonomous mode). Deleted paired agents `sensor-anomaly-agent` + `fleet-deployment-agent` in both runtimes; scrubbed README (badges, stats table, prose, suite tables, tree), `pi/SKILLS-local.md`, and `.matt-pocock-attribution.yml` (caveman entry). Counts: skills 98→90 (team 80→78, professional 18→12), agents 47/47→45/45, commands unchanged. Kept `model-optimization` + `model-optimization-agent` (quantization/ONNX is reusable beyond edge) and `ollama-model-workflow` (general local-LLM). | Toolkit targets general software teams; the hardware cluster requires specific boards (Jetson/Picar-X/SBC sensors) and delivers no value without that hardware. `caveman`/`tdd-pair` were thin/redundant. QRASPI/QRSPI retained in full — actively used. |
| 2026-06-25 | **`tools/` houses standalone utilities** — runnable programs that are not skills, agents, or commands. First entry: `tools/pdf2md/` (Python CLI, PDF → RAG-ready Markdown), self-contained with its own `pyproject.toml`, tests, and `README.md`. These do not count toward skill/agent/command tallies and are excluded from platform-parity checks. | The toolkit's three primitives (skills/agents/commands) are prompt artifacts; a PDF converter is executable code with its own dependency graph and test suite, so it does not belong under `skills/`. A dedicated `tools/` directory keeps executable utilities discoverable without polluting the primitive counts or the Claude/OpenCode parity invariant. |
| 2026-06-28 | **`tools/web2md/` added and committed** (commit `2aa467e` on `main`) — Python CLI that converts web pages and documentation sites to RAG-ready Markdown using docling. Three modes: single-page (default), `--crawl` (BFS from a root URL, same-domain), and `--sitemap` (parse sitemap.xml including sitemap index files). Supports `--chunk-by-heading`, `--metadata`, `--max-pages`, `--same-prefix`, `--max-depth` (bounds crawl link-hops from the start URL; root = 0, unlimited by default). 49 tests, 92% coverage. | Companion to `tools/pdf2md/`; docling handles HTML natively so no custom extraction pipeline is needed — the tool is mostly orchestration (crawler + sitemap parser + mode routing). Same `tools/` conventions: self-contained `pyproject.toml` + tests, excluded from skill/agent/command counts. |
| 2026-07-05 | **`tools/ollama-evals/` added** — Python CLI that evaluates and regression-tests local Ollama models across four suites: coding (code-execution against hidden tests), chat (LLM-as-judge rubric), tool-use (trajectory), and structured output (JSON-schema). Frontend-agnostic: Pi, Goose, and Open WebUI share the Ollama backend, so model quality is measured once at the OpenAI-compatible `/v1` endpoint (LAN host via `OLLAMA_BASE_URL` / gitignored `models.local.yaml`, never committed). Ships a model-vs-model comparison matrix, pairwise win/loss/tie, and a `compare` regression gate that exits non-zero (CI-usable). Judge is a local Ollama rubric by default (offline, zero extra deps) with an optional DeepEval/remote path. 79 tests, 98% coverage (code-exec sandbox 100%, exceeding the 95% security-critical gate). | User wanted to confirm local Ollama models perform well and compare new models against previous ones across their Pi/Goose/Open WebUI setups. Because all three share the Ollama backend, one API-level harness covers all three; hand-rolled Python core (matches `tools/pdf2md` + `tools/web2md`) owns the comparison/regression report and the execution sandbox, with DeepEval folded in only for the optional judge. Excluded from skill/agent/command counts and parity checks per the `tools/` convention. |
| 2026-06-20 | **Spun out the edge-AI/robotics/automation supplement repo.** Created `edge-ai-robotics-automation-toolkit` (sibling repo) for Local AI, Edge AI, ML, Robotics, and Industrial Automation. Moved the remaining AI/edge skills out of ai-toolkit into it: `model-optimization` (+ `model-optimization-agent`, both runtimes), `ollama-model-workflow`, `rag-pipeline-python`, `rag-pipeline-dotnet`, `mcp-server-scaffold`. These join the 6 edge skills (`picar-x-behavior`, `jetson-deploy`, `sensor-integration`, `edge-cv-pipeline`, `fleet-management`, `anomaly-detection`) + 2 agents (`sensor-anomaly-agent`, `fleet-deployment-agent`) pruned earlier the same day — all now live in the supplement. Scrubbed README (badges, stats, AI/ML Bridge Suite, professional agent section, tree, prose), `pi/SKILLS-local.md`, and skill Integration cross-refs. The supplement does **not** duplicate global config — it layers on ai-toolkit. Counts: skills 90→85 (team 78→74, professional 12→11), agents 45/45→44/44, commands unchanged. | This earlier-kept cluster ("reusable beyond edge") is, in practice, the AI/ML/local-inference domain the new toolkit is built to own. Consolidating all AI/edge/robotics/automation skills in one supplement gives a clean two-repo portfolio split: ai-toolkit = general software engineering; the supplement = the physical/edge/AI stack. Single-homed skills, no duplication. |
| 2026-06-26 | **Lean-layout migration completed across all oversized full-template skills.** 25 SKILL.md files brought under the 200-line ceiling (21 in a batch + the 4 stragglers `rust-migration-analyzer`, `rust-feature-slice`, `spec-coach`, `architecture-review`); `oss-vetting` refactored to the 5-section layout; the architecture-checklist/security-review families and `task-decomposition` had non-canonical headings normalized (`Output Templates`→`Output Template`, `Core *Values`→`Core Philosophy`, descriptive `Workflow:` headings→`Workflow`). Depth relocated to `references/`, never deleted; pre-existing dangling `references/` pointers fixed. No skill/agent/command count change. | Closes the 2026-06-03 lean-layout decision: every full-template skill now follows the 5-section layout with depth in `references/` and ≥2 reference files. Verified structurally — every `SKILL.md` is ≤200 lines with the 5 canonical sections and no dangling reference pointers. |
| 2026-06-26 | **`CLAUDE.md` and `AGENTS.md` made a byte-identical mirror pair.** The two root context files now carry the same union of content (project overview, architecture, skill/agent/command conventions, hooks, validation, decisions, open loops, skill suites). Claude Code reads `CLAUDE.md`; OpenCode and Pi read `AGENTS.md`. Kept in sync manually with a banner + `diff CLAUDE.md AGENTS.md` check. | Whichever agent opens the project must get the same project context. Previously `CLAUDE.md` was a thin pointer to `AGENTS.md`, so a Claude Code session and an OpenCode session saw materially different guidance. Two real files (not a symlink) keep it portable across tools that don't follow symlinks. |
| 2026-07-11 | **`code-review-agent` slimmed to defer to the `automated-code-review` engine (both runtimes); Fowler code smell catalog added.** The agent (394 → ~160 lines in each runtime) previously re-inlined the skill's entire SCAN→ANALYZE→SYNTHESIZE→REPORT workflow, five-category checklist, self-checks, and output template while also declaring the skill as a dependency. It now keeps only the autonomous-specific parts (guardrails, KB grounding, session lifecycle, its own unique `<code-review-state>` block) and defers the engine to `automated-code-review`. Landed Martin Fowler's *Refactoring* smell catalog as `automated-code-review/references/code-smells.md` — the canonical checklist for the maintainability category, carrying Matt Pocock's "repo overrides" suppression rule; the agent and `/code-review` command inherit it via deferral. No skill/agent/command count change. | Same smell the 2026-06-03 TDD consolidation fixed: an operating-mode agent re-deriving a loop the canonical skill already owns whole. Deferral removes ~250 duplicated lines with zero information loss (the engine holds all of it) and gives one place to maintain the review workflow. The Fowler catalog was the reusable nugget from mattpocock's `code-review` skill; folding it into the existing maintainability category (not a new 6th category or a competing skill) honors the five-category invariant and the non-overlap doctrine. Agent state tag kept distinct from the skill's `<automated-review-state>` per the uniqueness invariant. |
| 2026-07-19 | **Vue skill family added** (second frontend family, mirroring React exactly): `vue-architecture-checklist`, `vue-security-review`, `vue-feature-slice`, `vue-component-scaffolder`, `vue-app-scaffolder`, `vue-modernization-analyzer` (6 skills) + 6 agents in both runtimes (`vue-arch-checklist-agent`, `vue-security-agent`, `vue-modernization-agent`, `vue-feature-slice-agent`, `vue-component-scaffold-agent`, `vue-app-scaffold-agent`). Same shape/doctrine as the 2026-06-03 React decision: 5-section lean layout, structural CQRS via composables instead of hooks, `<script setup lang="ts">` + `defineProps`/`defineEmits` for type safety, Composition API reactivity discipline (no destructured `reactive()`) in place of hooks-rules checks, Vite + Vue Router + Vitest + Vue Testing Library skeleton, Options→Composition/Vue-CLI→Vite/Vue-2→3/Vuex→Pinia modernization paths. Counts: skills 87→93 (team 75→81), agents 45/45→51/51. | User asked for a Vue family alongside the existing React one — the toolkit's other major frontend framework was otherwise unrepresented (`grounded_javascript` already carries a Vue 2/3 corpus, unlike the React gap noted in the 2026-06-03 decision, so Vue skills ground TS/Vue idioms directly via `collection="javascript"` rather than falling back to an external-authority note only). Mirroring React's exact shape (not inventing a new pattern) keeps the two frontend families symmetric and keeps routing simple: same 6-skill/6-agent shape, same Integration cross-reference style, same no-commands-layer precedent. |
| 2026-07-22 | **Minimal-tier `references/` requirement relaxed for sub-20-line skills** — a SKILL.md under 20 lines needs no `references/` directory at all. Applies to the vendored grill family (`grilling` 19, `grill-with-docs` 15, `grill-me` 14 lines). | The rule exists to keep depth out of the always-loaded SKILL.md. A skill that fits in 19 lines has no depth to relocate, so the requirement can only be satisfied by a filler file — boilerplate that costs a reader a click and buys nothing. The invariant should track the reason it exists, not be met for its own sake. |
| 2026-07-22 | **Re-vendored the mattpocock grill family in sync with upstream `ed37663`.** Upstream split the inlined interview engine into three files; adopted as-is: `grilling` (the engine, model-invocable) + `grill-me` and `grill-with-docs` (thin `disable-model-invocation` entry points). `grill-with-docs` composes the local `domain-model` (upstream's `domain-modeling`) to capture ADRs + a glossary. Added `/grill-with-docs` in both runtimes. Backfilled the missing `domain-model` attribution entry and pinned `source_commit` on all four grill-family entries. Counts: skills 93→95 (team 81→83), commands 25→26, agents unchanged. | Staying in sync with upstream on vendored primitives beats carrying a diverged fork: the engine gained three real behavioral improvements the local copy lacked — wait for feedback between questions, look up *facts* but always put *decisions* to the human, and a terminal "do not act until I confirm" gate. The three-file split is upstream's, not invented here; the only local deviation is the composed skill's name. |
| 2026-07-22 | **Removed `zoom-out`; reviewed the other two vendored mattpocock skills against upstream `ed37663`.** `zoom-out` deleted upstream in `e112a6b` (2026-06-17, "Remove zoom-out skill and all references") — not renamed, not deprecated — so the local fork was orphaned; removed here too along with its attribution entry. `codebase-design`: dropped the local `disable-model-invocation` to match upstream, which leaves it model-invocable so other skills can pull the vocabulary in on demand. `improve-codebase-architecture`: adopted two upstream ideas — the `disable-model-invocation` flag (missing locally, a real defect on an interactive skill) and a git-log hot-spot Scoping phase — but deliberately did NOT sync the rest. Counts: skills 95→94 (team 83→82). | Upstream rewrote `improve-codebase-architecture` to emit a Tailwind/Mermaid HTML report driven by an Explore subagent and a grilling loop. That deliverable cuts against this repo's markdown-native, no-build-system grain, and the local quantified issue table with S/M/L effort estimates matches the architecture-checklist family's house style. Recorded in `.matt-pocock-attribution.yml` as a standing decision so a future re-vendor doesn't read it as drift. |
| 2026-07-22 | **`domain-model` reviewed against upstream `ed37663`; four defects fixed.** Dropped `disable-model-invocation` — it blocked the mid-session composition that `grill-with-docs`, `improve-codebase-architecture`, `codebase-design`, and `qraspi-architecture` all depend on. Replaced the hard "no `CONTEXT.md`, stop" gate with upstream's lazy file creation. Moved the ADR write path `docs/decisions/` → `docs/adr/NNNN-*.md`, aligning with the 2026-06-03 decision and the four QRASPI skills. Added `source`/`source_commit` frontmatter (it was the only vendored skill without it). Also adopted upstream's `CONTEXT-MAP.md` multi-context layout and its three-part ADR test. Kept the local DDD interrogation protocol. No count change. | Three of the four were latent bugs independent of upstream: the ADR path made `domain-model` the only skill in the repo writing outside `docs/adr/`, so a `qraspi-architecture` session and a `domain-model` session scattered ADRs across two directories; the `CONTEXT.md` gate stalled any composing skill in a fresh repo. Upstream has since narrowed `domain-modeling` to an in-session maintenance discipline — explicitly *not* an interview — so the structured interrogation stays local; it is this skill's reason to exist and has no upstream equivalent to sync to. |
| 2026-07-30 | **Flattened `skills/` from `skills/{team,professional}/<name>/` to `skills/<name>/`; renamed the `tdd` skill to `tdd-loop`.** Claude Code only discovers `skills/<name>/SKILL.md` one level deep, so the category subdirectory silently broke discovery for all 94 skills — none ever loaded. `audience:` frontmatter is retained as metadata (it still selects the install subdir for a skill's paired agent under `claude/agents/<audience>/` and `opencode/agents/<audience>/`, which were NOT flattened). `scripts/add_frontmatter.py` now walks `skills/*/` and no longer infers `audience` from the path — it warns instead of failing when a `SKILL.md` lacks the field. All four `install-*.sh`/`install-*.ps1` pairs updated to prune by `skills/*/` instead of the now-nonexistent `team`/`professional` dirs (the `.ps1` variants had silently stopped pruning at all — Copy-Item only adds/overwrites, so a removed skill would have lingered and stayed invocable). The `tdd` skill collided with the `/tdd` command and always lost, so every `skill({ name: "tdd" })` call resolved to the command instead; renamed to `tdd-loop` and updated 14 references across `claude/`, `opencode/`, `skills/`. | A structural bug this deep (nothing ever loaded) needed a mechanical, repo-wide fix rather than a per-skill patch. Flattening only `skills/` and not `claude/agents/`/`opencode/agents/` keeps the fix minimal — those two trees' one-level nesting is correct for how Claude Code discovers agents, only skill discovery required the flat form. |
| 2026-08-02 | **`tools/skill-evals/` added — the eval harness that makes `evals.md` executable.** Four layers: L1 structural lint (no model; 30+ rules mapped to evals.md test cases; exits non-zero), L2 routing eval (60 stratified cases against the live 91-skill roster), L3 output quality (per-case SKILL.md injection, criteria derived from the skill's own Non-Negotiable Constraints), L4 rubric scorecard (skill-creator's rubric parsed at run time, one judge call per dimension, deterministic overrides on the mechanical dimensions). First run found **63 real errors**; 55 were fixed (the `tdd`→`tdd-loop` rename tail across 18 Integration tables and 2 reference pointers, three inconsistent count sets in `pi/SKILLS-local.md`, stale counts in README/CLAUDE.md/AGENTS.md, four agent/skill state-tag collisions), 8 baselined with written rationale. The 4 SK041 findings (`qraspi-graduate`, `qraspi-implement`, `qraspi-plan`, `qrspi-research`) were resolved same-day by trimming genuine content back under the minimal-tier 100-line ceiling, leaving 4 baselined (`evaluate-tests`, `substack-writer` — SK021+SK030, never adopted the 5-section layout). **State-tag rule amended**: unique across families, shareable within a declared family. `evals.md` gained TC9/TC10, Automated-by pointers, and a corrected gate section. | `evals.md` was a specification nobody could run: every `Last Run` field was empty and its "CI gate" was six greps, one of which matched nothing at all (it assumed backticked rows that `pi/SKILLS-local.md` does not have) and so reported every skill as untriaged forever. A rule that cannot fail teaches nothing. Building the linter first, proving it against real defects, and only then fixing them keeps the acceptance tests honest. Reusing `tools/ollama-evals` as an optional extra keeps L1 — the layer run daily — installable with no LLM stack. |
| 2026-08-08 | **Removed the 9 vendored/adjacent skills whose upstream or rationale no longer held, plus doc sync.** Deleted `grilling`, `grill-me`, `grill-with-docs`, `codebase-design`, `domain-model`, `improve-codebase-architecture` (mattpocock vendor — "his are more up-to-date," i.e. point users at his repo directly rather than carry a copy that drifts), `para-file`, `para-review` (PARA suite), and `substack-writer` (Writing & Portfolio). `.matt-pocock-attribution.yml` removed. Counts: skills 94→84 (team 83→73, professional 12→11 — `substack-writer` was the only professional-track loss). `claude/agents/team/{qrspi-implement,tdd-agent,test-generation-agent,qraspi-builder}.md` had a stale `skills: - tdd` frontmatter entry from the 2026-07-30 `tdd`→`tdd-loop` rename (OpenCode's `skill()` calls were already correct); fixed to `tdd-loop`. `claude/commands/{grill-me,grill-with-docs,para-file,para-review}.md` and their `opencode/commands/` counterparts now point at deleted skills — left in place pending a decision on whether to delete or replace them. | The vendored-skill decisions (Companion Skills doctrine, 2026-07-22 grill re-vendor, 2026-07-22 `domain-model` fixes) assumed staying in sync with upstream was worth the carrying cost; that assumption changed — upstream is authoritative and closer, so the local copies were dropped rather than re-synced again. This entry exists because the removal commit (`a2e1643`) shipped without a paired doc update, leaving `CLAUDE.md`/`AGENTS.md`/README counts and Skill Suites tables stale against the actual `skills/` tree for weeks. |
| 2026-08-08 | **Flattened `claude/agents/` and `opencode/agents/` from `<team\|professional>/<name>.md` to `<name>.md`, completing the flatten the 2026-07-30 skills decision deliberately deferred.** `professional/` held zero agents (emptied by the edge-toolkit spin-out), so the split was pure indirection with no discovery benefit — unlike skills, agents were never broken by the nesting, just needlessly split. `audience:` frontmatter is now pure metadata everywhere (skills and agents both) — it groups a skill/agent into the README's Team/Professional sections and nothing else. No install-script changes needed: all four `install-*.sh`/`install-*.ps1` already installed agents via a recursive `find`/`Get-ChildItem -Recurse`. Counts unchanged (51/51 agents, still in parity). | User-requested, mirroring the skills flatten for consistency across all three primitive trees (skills, commands, agents are now uniformly flat). Removes a documentation trap: the 2026-07-30 entry explicitly said "flattening only `skills/`... those two trees' one-level nesting is correct" — true at the time (nesting didn't break agent discovery), but the empty `professional/` agent dir left since the edge-toolkit spin-out meant the split was already vestigial before this change. |
| 2026-08-08 | **Deleted the 4 orphaned commands flagged by the same-day removal: `/grill-me`, `/grill-with-docs`, `/para-file`, `/para-review`** in both `claude/commands/` and `opencode/commands/`. Each invoked a skill (`grill-me`/`grill-with-docs`/`para-file`/`para-review`) removed in the 2026-08-08 vendored-skill cleanup above, making all four non-functional. Counts: commands 26/26 → 22/22. | Deleting was chosen over repointing — none of the four had a replacement skill to point at, and the commands existed only to invoke the deleted ones. Resolves the "left in place pending a decision" note in the same-day removal entry. |
| 2026-09-05 | **Removed the `jira-review` skill** (team, `SKILL.md` + 6 `references/` files) — superseded by `jira-comment-writer` and downstream Jira tooling; no longer maintained as a standalone readiness-review skill. No paired agent or command existed. Counts: skills 84→83 (team 73→72). Same-day follow-up scrubbed the dangling `jira-review` references in `jira-comment-writer`, `email-capture`, `transcript-capture`, `capture-consolidate` (Integration tables), `pi/SKILLS-local.md`, and the README Skill Suites row/badge/tagline — the 2026-08-08 doc-desync mistake was not repeated. | Part of a broader local cleanup of Ollama modelfiles and Pi model config; `jira-review` was dropped in the same pass as stale. |
| 2026-11-09 | **Removed `pi/global/SYSTEM.md`** (supersedes the SYSTEM.md half of the 2026-04-24 entry) and its references in `pi/global/README.md`, `install-pi.sh`/`.ps1`, README tree, and `project-templates/README.md`. | It never took effect: Pi reads `.pi/SYSTEM.md` or `~/.pi/agent/SYSTEM.md`, never a project-root `SYSTEM.md` (Pi 1.5.0 `docs/configuration.md`; same since the feature shipped). Placed correctly it would have *replaced* Pi's small tool-aware default prompt, and it duplicated `AGENTS.md` while adding "Do NOT begin until confirmed" (stalls non-interactive runs) and an implicit commit instruction that contradicts ask-before-commit. Project-specific instructions belong in a project `AGENTS.md` (or Pi's `.pi/APPEND_SYSTEM.md`). |
| 2026-11-09 | **`pi/global/` realigned to the measured local setup.** `AGENTS.md` replaced with a short agent-loop-safe version (interactive vs non-interactive mode, grounding trigger, no confirm-gate). `models.json`: cloud `baseUrl` fixed `/api`→`/v1`; non-existent cloud tags (`qwen3-coder-next`, `devstral-2:123b`) dropped; local lineup → Flint 40B-A2B + Gemma 4 31B/26B `-agent` variants; `maxTokens` 8192→32768. `settings.json`: default `flint-agent`, thinking `medium` (Pi's default). Qwen `Modelfile-20b`/`Modelfile-moe-agent` → `Modelfile-flint-agent`/`Modelfile-gemma4-agent`. Deleted `router-config.json.example`. README rewritten (context, build choice, troubleshooting); install scripts + `pi/SKILLS-local.md` updated. | Bake-off (M4 Pro 48 GB, 30 runs/model): Flint 30/30 at ~95 tok/s, Gemma 4 31B 30/30. 8192 `maxTokens` truncated reasoning-model replies (`stopReason: length`) and ended non-interactive runs early. The README's "Pi passes `contextWindow` as `num_ctx`" claim was false — Ollama's `/v1` endpoint cannot set context per request, so a Modelfile or `OLLAMA_CONTEXT_LENGTH` is required. No file in Pi 1.5.0 references `router-config`, so the "opt-in auto-routing" did nothing. |
| 2026-11-10 | **The three global instruction files share one linted CORE block.** `claude/global/CLAUDE.md`, `opencode/global/AGENTS.md` and `pi/global/AGENTS.md` each hold a byte-identical `<!-- core:start -->`…`<!-- core:end -->` block (priorities, Interactive vs Non-interactive mode, read-before-edit, look-it-up, tests define done, design, language defaults, boundaries, security, output) plus a short per-harness section (knowledge-base access; git and issue-tracker rules for Claude Code and OpenCode). Budgets: Claude ≤ 8 KB, OpenCode ≤ 6 KB, Pi ≤ 4 KB. `skill-evals` rules SK060–SK065 enforce one core per file, identical cores, the budget, no unconditional confirmation gate, no private IPs or blocklisted terms (blocklist kept outside the repo), and that referenced `*/global/` paths exist. Personal additions live outside the repo in `~/.config/ai-globals/personal.md`, loaded by Claude Code's `@` import, OpenCode's `instructions`, and Pi's `APPEND_SYSTEM.md`. `opencode run` and `sudo systemctl stop/start` moved allow → ask in both harnesses. | The three files had drifted: OpenCode's was 23 KB, and Pi's "wait for confirmation" gate stalled a headless `pi -p` run for over 10 minutes. Bake-off (Flint 40B-A2B on the Mac mini, 3 hard tasks × 3 runs, guarded = full installed setup): Pi guarded 9/9 with no stalls; OpenCode 9/9 before and after, first-request tokens 29.1k → 25.7k; Claude Code / Sonnet 9/9. The knowledge base was called 0 times in every harness — these tasks don't need it, so the grounding acceptance criterion (B3) is unmet and headless grounding stays unverified. One core means one place to fix a rule; the lint makes drift fail `skill-evals lint` instead of showing up as a stalled agent. |
| 2026-11-12 | **Focus prune: removed 4 skills, merged 1.** Deleted `tdd-agent` (skill — duplicated the `tdd-agent` agent, which is self-contained and loads `tdd-loop`; the agent stays) and three deliberate-practice drills: `system-design-kata` (still carried edge-fleet scenarios from before the spin-out), `security-review-trainer`, `code-review-coach`. Merged `refactor-challenger` into `technical-debt-assessor` as a "Snippet" challenge scope; its `smell-severity.md` + `refactoring-priorities.md` moved to the assessor's `references/`. `code-review-agent` (both runtimes) now points at the matching `<lang>-security-review` instead of the trainer/coach. Also fixed: `claude/agents/research-agent.md` preloaded `rag-pipeline-python` (lives in the edge supplement); Skill Suites table listed a non-existent `4d-schema-migration` and had no React row. `supply-chain-audit`'s NuGet section was kept — it audits a project's dependency set, which does not overlap `oss-vetting`'s per-package vetting. Counts: skills 83→78 (team 72→71, professional 11→7); agents and commands unchanged. | The removed skills were practice loops for the human or a duplicate of an agent, not development work; `refactor-challenger` and `technical-debt-assessor` both answered "what is worth fixing, and what is the business case?" One skill with two scopes removes a routing question. |
| 2026-11-13 | **Git rules and the non-interactive approval rule moved into the shared CORE block** (amends 2026-11-10, which kept git rules in per-harness sections). Claude Code's and OpenCode's separate git sections were removed; Pi previously had only a one-line git clause. Non-interactive mode now skips ask-first actions, finishes the rest, and lists them with exact commands under `Needs approval:`; `[CANNOT COMPLETE]` only when the task needs a skipped action. Core wording tightened to keep Pi under its 4 KB budget (4079 bytes). The Claude template's `grounded_dotnet` was corrected to the `dotnet` collection. | Git rules differed across the three harnesses, and "don't stop to ask" (non-interactive) contradicted "always ask first (both modes)" with no stated resolution. Verified against grounded-code-mcp: `collection="grounded_dotnet"` returns `Unknown collection`; `dotnet` works. |
| 2026-11-13 | **Claude permissions merged into `claude/global/settings.json`; `claude/global/settings.local.json` deleted** (supersedes 2026-04-24 "permissions in `settings.local.json`"). One file now carries `permissions` + `hooks` + `statusLine`, merged into `~/.claude/settings.json` by the `jq` one-liner in `claude/global/README.md` (keeps the user's own keys, fills `YOUR_USERNAME`). Hook config stays under `hooks` in `~/.claude/settings.json`; scripts stay in `~/.claude/hooks/`, referenced as `$HOME/.claude/hooks/*.sh`. `install-claude.sh`, README, `evals.md` and `opencode.json` comments repointed. | Claude Code's settings docs (code.claude.com/docs/en/settings) list `~/.claude/settings.json` as the only user-scope file; `settings.local.json` is project-scope (`.claude/`) only. Anyone who followed the old "copy to `~/.claude/settings.local.json`" step got the hooks but none of the deny rules. The owner's working install already had everything in one `settings.json`. The hooks docs show script paths only for projects (`$CLAUDE_PROJECT_DIR/.claude/hooks/`); a user-level `~/.claude/hooks/` works because shell-form commands run through `sh -c`. |
| 2026-11-13 | **`pi/global/` and `opencode/global/` realigned to the owner's working install** (amends 2026-11-09). Pi: local provider renamed `ollama-lan` → `ollama` (the ID Pi's own docs use); local models are the base tags (`flint:40b-a2b-qat-int4` default, `gemma4:31b-nvfp4`, `gemma4:26b-nvfp4`); server-wide `OLLAMA_CONTEXT_LENGTH=131072` is the recommended way to set context, the `-agent` Modelfiles are now optional. OpenCode: `plan`/`explore` cap `steps` (20/10); commented examples added for an `escalate` cloud primary agent, small-model `title`/`summary`/`compaction`, remote `grounded-code-mcp`, and Playwright MCP; README provider example uses the base tag plus an Ollama Cloud entry. Personal values (LAN host, ports, model picks, plugins, personal instructions path) kept out. | The owner's machine is the reference setup: one server setting replaces a custom build per model, and base tags are what `ollama pull` gives a new user. Step caps stop a looping local model on the read-only agents. |
| 2026-11-13 | **Lean-layout section canonicalization completed** (closes the 2026-08-02 amendment). The last 90 non-canonical `##` sections across 31 full-template skills were relocated: each skill's AI Discipline Rules, Error Recovery, Knowledge Base Lookups, Domain Principles, Anti-Patterns, language checklists and similar sections now live verbatim in one `references/operating-guide.md`, named by a single "Load on demand" line at the end of the Workflow section (which also says to run the knowledge-base queries before the first phase). Exceptions: sections that were already a one-line pointer kept the sentence in Workflow; three skills with only a short KB table appended it to an existing reference file instead of creating a stub; "Reference Files"/"References" pointer lists moved under Output Template. Reference files linked only from a relocated section are named on the pointer line, so SKILL.md still points at every file. `skill-evals lint`: SK023 90 → 0, warnings 322 → 188, no new findings. | One file per skill, not one per section, because most sections are under the 20-line SK044 stub threshold. Content was moved, not rewritten, so nothing was lost; every SKILL.md stays well inside its 200-line budget. |
| 2026-08-02 | **Amend the 2026-06-26 lean-layout-complete claim: it was verified on line count only.** `skill-evals lint --rule SK023` found 125 non-canonical `## ` sections remaining across 38 full-template skills — `AI Discipline Rules`, `Error Recovery`, `Knowledge Base Lookups`, `Domain Principles`, `Anti-Patterns`, and others that the 2026-06-03 decision said must move to `references/`. These are section-level, not line-count, findings; SK023 reports them as warnings (non-gating). The 25-file line-count migration itself stands — this amends the completeness claim, not the work already done. Migrating those files is tracked as follow-up, not attempted in this session (large diff, 38 affected skills). | The migration's exit gate was "every SKILL.md ≤ 200 lines," necessary but not sufficient for the 5-section lean layout: a skill can be short and still carry non-canonical headings instead of the five canonical sections. `tools/skill-evals/tests/test_real_corpus.py::test_lean_layout_migration_is_incomplete_on_sections` pins SK023 as still-firing and is designed to fail (prompting this entry's removal) once the section migration is actually done. |
| 2026-12-01 | **`oss-vetting` realigned to evidence-based package vetting; NIST SP 800-171 removed.** The report carries a one-word status (OK / Concern / Disqualifying / N/A) per evidence section instead of 1–5 scores, a fixed D1–D7 disqualifier list, and named conditions that cite the finding they address. Criteria: SSDF 800-218 v1.1 (v1.2 draft = watch), SP 800-161r1 Update 1, CISA *OSS Security Principles and Practices* (2026, C4 framework), CISA 2026 SBOM Minimum Elements; EOs and OMB M-26-05 as context only. Output: `docs/oss-vetting/<package>@<version>.md`. `oss-vetting-agent` is least-privilege (Claude: Read, Write, WebFetch; OpenCode: read, webfetch, edit=ask, no bash) and was removed from `read-only-agents.yaml`; the commands dropped the shell-injection block. Open-weight AI models get no verdict (policy-owner approval). No counts changed. | Fetch tools may be limited to web fetch, and Claude Code's `WebFetch` can return a model-summarised page, so hashes are labelled registry-reported and the lockfile-hash comparison is the real integrity check. 800-171 protects CUI on systems and is not a package-vetting criterion. The CISA OSS guide judges how software is produced, not who produced it, so identity and nationality are never inferred: documented foreign-adversary control escalates, a binding prohibition (FASCSA order, FAR 52.204-23/-25, restricted list) disqualifies. |
| 2026-12-14 | **Merged the per-language review families into one skill each, with one reference file per language** (supersedes the per-language half of the 2026-06-03 cross-language parity decision). `owasp-security-review` replaces the six `<lang>-security-review`; `architecture-checklist` replaces the six `<lang>-architecture-checklist` (keeps the .NET rule that a codebase is graded against the style it uses); `modernization-analyzer` replaces `python`/`react`/`vue-modernization-analyzer`, `legacy-migration-analyzer` and `rust-migration-analyzer`. DETECT picks the stack and loads `references/<lang>.md` (that language's rules plus its old operating guide, moved verbatim); deeper files moved to `references/<lang>-<topic>.md` and are all named in SKILL.md. Agents merged too: `owasp-security-agent`, `arch-checklist-agent`, `modernization-agent` replace 11 per-language agents in both runtimes; `python-federal-security-agent` and `migration-orchestrator` stay and load the merged skills. `/security-review` points at `owasp-security-review`. `<arch-checklist-state>` and `<security-review-state>` now have one owner each, so their state-tag families were removed. Routing-dataset case ids kept; same-family confusables dropped. Counts: skills 80 → 66, agents 51/51 → 43/43, commands unchanged. | The skills value analysis (`thoughts/shared/2026-12-14-skills-value-analysis.md`) found the families were ~90% the same text: about 2,000 duplicated lines and 12+ near-identical descriptions in every session's routing list, which SkillsBench and IFScale both link to worse results. The 2026-06-03 rationale (per-language skills keep routing reliable) was never measured; the merged descriptions name every stack and tool so language-specific requests still match. Content was moved, not rewritten, so the known factual issues (e.g. `2to3`, Swashbuckle, the FIPS table) are unchanged and still need fixing. |
| 2026-12-14 | **Removed the `session-context` skill** (`SKILL.md` + 4 `references/` files). `/context-prime` runs `context-builder-agent`, which already carries the change-summary and ADR-relevance rules itself; the agent no longer preloads the skill (both runtimes). `jira-comment-writer` now points at `/context-prime`; the `skill-creator` Integration row was dropped. Routing case `route-cov-session-context` kept, now expecting no skill. Counts: skills 66 → 65; agents and commands unchanged. | The skill duplicated `/context-prime` + `context-builder-agent` and was the top routing false-fire. Step 3 of the skills value analysis (`thoughts/shared/2026-12-14-skills-value-analysis.md`). |
| 2026-12-14 | **Removed the `pr-feedback-writer` skill** (`SKILL.md` + 3 `references/` files; user-invoked only, no routing or L3 cases). `code-review-agent` no longer preloads it (both runtimes); the `automated-code-review`, `jira-comment-writer` and `technical-debt-assessor` references were dropped. Same edit fixed `code-review-agent`'s stale `<lang>-security-review` row → `owasp-security-review`, now also in the Claude agent's `skills:` frontmatter for parity with OpenCode (lint SK parity check). Counts: skills 65 → 64; agents and commands unchanged. | A practice coach for writing review comments, not development work; `automated-code-review` already sets severity and the findings format. Step 3 of the skills value analysis. |
| 2026-12-14 | **Removed the `technical-debt-assessor` skill** (`SKILL.md` + 5 `references/` files, including the `smell-severity` and `refactoring-priorities` files merged in from `refactor-challenger` on 2026-11-12; user-invoked only, no routing or L3 cases). `dependency-audit-agent` no longer loads it (both runtimes); Integration rows dropped from `architecture-journal`, `dependency-mapper`, `evaluate-tests`, `pattern-tradeoff-analyzer`, `supply-chain-audit`. Counts: skills 64 → 63; agents and commands unchanged. | A judgment-practice coach rather than development work; code smells stay covered by `automated-code-review/references/code-smells.md`. Step 3 of the skills value analysis. |
| 2026-12-14 | **Merged `pattern-tradeoff-analyzer` into `architecture-review` as a pattern-tradeoff mode.** Its workflow, state block, templates and operating guide moved verbatim into `architecture-review/references/pattern-tradeoffs.md`; `pattern-catalog.md` and `tradeoff-matrices.md` moved unchanged; SKILL.md gained a short mode pointer and a description clause. `architecture-journal` and `dependency-mapper` now point at the mode. No agents, commands, routing or L3 cases referenced it. Counts: skills 63 → 62. | Both skills ran the same CACR coaching loop on design choices — one for a whole system, one for a single decision — so one skill with two scopes removes a routing question. Step 3 of the skills value analysis. |
| 2026-12-14 | **Merged `qraspi-graduate` into `qraspi-implement`; graduation moves from `qraspi-orchestrator` to `qraspi-builder`** (amends the 2026-06-03 QRASPI two-agent split: the builder now runs Skeleton, Implement and Graduate). The skill body moved verbatim into `qraspi-implement/references/graduation.md`; `graduation-template.md` moved unchanged; SKILL.md gained a GRADUATE line in CLOSEOUT and graduation triggers in its description (still 100 lines). The orchestrator's GRADUATE phase, self-check and completion criterion moved to the builder in both runtimes. `/qraspi-graduate` kept (both runtimes), now routed to `qraspi-builder`; commands stay 22/22. Routing case `route-cov-qraspi-graduate` now expects `qraspi-implement`. Counts: skills 62 → 61; agents unchanged. | Graduation always ran right after the last slice, which `qraspi-implement`'s CLOSEOUT already handled; one skill removes a routing choice. It writes one markdown file, so the builder (which has Write) runs it with no new permissions; keeping the command keeps every "→ /qraspi-graduate" hint valid. User decision, session 7. |
| 2026-12-14 | **Folded `secure-by-design` into `owasp-security-review` as a per-change mode.** Its constraints, `DETECT → ANALYZE → VERIFY → GATE` workflow and state block moved verbatim into `owasp-security-review/references/secure-by-design-mode.md`; `change-review-checklist.md` and `secure-by-design.md` moved unchanged. SKILL.md gained a short mode section; its description now covers per-PR / new-design gating instead of excluding it. `qrspi-questions`, `qrspi-spec`, `qraspi-questions` and `qraspi-architecture` now point at the mode; the generic SECURE-BY-DESIGN GATE wording in the implement skills is unchanged. Routing case `route-cov-secure-by-design` now expects `owasp-security-review`; the `q-python-security-review` L3 case's `known_references` was refreshed (+3 files). Counts: skills 61 → 60; agents and commands unchanged. | The two skills split one subject by scope (one change vs a whole codebase) and named each other as the alternative, a routing collision. One security skill with two scopes. Step 3 of the skills value analysis (complexity note). |
| 2026-12-14 | **Merged `architecture-journal` into `architecture-review` as a decision-journal mode** (user decision, session 7 — not the planned fold into `qraspi-architecture`, which would have dropped the 30/90/180-day retrospectives and pointed general callers at a greenfield phase skill). Workflow, state block, ADR template and operating guide moved verbatim into `architecture-review/references/decision-journal.md`; `adr-templates.md` and `retrospective-prompts.md` moved unchanged. SKILL.md gained a short mode section and a description clause (now 180 lines). `context-builder-agent` and `documentation-agent` load `architecture-review` instead (both runtimes); `doc-sync`, `spec-coach`, `dependency-mapper`, `confluence-guide-writer`, `qraspi-architecture` repointed. `qraspi-architecture` keeps its own MADR template. Counts: skills 60 → 59; agents and commands unchanged. | One skill now owns architecture judgment: critique a system, compare patterns for one decision, record and revisit decisions. Both were user-invoked only, so routing is unaffected. Last of the 7 cuts/folds in step 3 of the skills value analysis. |
| 2026-12-14 | **Merged the six feature-slice skills into `feature-slice`** (session 8, user decision: name `feature-slice`, agents merged, `/new-feature` detects the stack). `dotnet-vertical-slice` and `python`/`php`/`rust`/`react`/`vue-feature-slice` became `skills/feature-slice/` with one entry file per stack (`references/<lang>.md` = the old SKILL.md body, moved with `git mv`; the state tag renamed to `<feature-slice-state>`) and deeper files renamed `references/<lang>-<topic>.md`, all named in SKILL.md. The .NET rule that a layered (N-tier) controller API is not converted moved into the shared constraints and routes to `dotnet-controller-api-scaffolder`. `feature-slice-agent` replaces the five per-language feature-slice agents in both runtimes (.NET had none); `/new-feature` (both runtimes) now detects the stack instead of assuming .NET. About 40 skills, agents and commands repointed. Counts: skills 59 → 54, agents 43/43 → 39/39, commands unchanged. | First of the five step-4 family merges in `thoughts/shared/2026-12-14-skill-list-complexity.md`, same pattern as the 2026-12-14 review-family merge (L2 held at 86/90 after it). Content was moved, not rewritten. |
| 2026-12-15 | **Merged the four migration-manager skills into `migration-manager`** (session 9, second step-4 family merge). `ef-`, `alembic-`, `php-` and `sqlx-migration-manager` became `skills/migration-manager/` with one entry file per stack (`references/{dotnet,python,php,rust}.md` = the old SKILL.md body, moved; the state tag renamed to `<migration-manager-state>`) and deeper files renamed `references/<lang>-<topic>.md`, all named in SKILL.md. The shared constraints are the ones all four already held: review the SQL, prove the rollback, stop on data loss, one concern per migration, never wipe a shared database. `migration-agent` replaces `alembic-`, `php-` and `sqlx-migration-agent` in both runtimes (EF had none); `migration-orchestrator` loads `migration-manager`. `/migrate` (both runtimes) now detects the stack instead of assuming EF Core. Callers repointed. Counts: skills 54 → 51, agents 39/39 → 37/37, commands unchanged. | Same pattern and rationale as the 2026-12-14 feature-slice merge (`thoughts/shared/2026-12-14-skill-list-complexity.md` step 4). Content was moved, not rewritten. |
| 2026-12-15 | **Merged the four package scaffolds into `package-scaffold`; it is the new lean gold standard** (session 9, third step-4 family merge; user decision: gold standard → `package-scaffold`, corpus test renamed). `nuget-`, `pypi-`, `php-` and `cargo-package-scaffold` became `skills/package-scaffold/` with one entry file per stack (`references/{dotnet,python,php,rust}.md` = the old SKILL.md body, moved; the state tag renamed to `<package-scaffold-state>`) and deeper files renamed `references/<lang>-<topic>.md`, all named in SKILL.md. SKILL.md is 95 lines — minimal tier by size with all 5 canonical sections — so it keeps the role `cargo-package-scaffold` held in `skill-evals` (`test_real_corpus.py` case 2, `tier.py`); every gold-standard pointer (`CLAUDE.md`/`AGENTS.md`, `constraints.md`, `evals.md`, `skill-creator`) moved to it. `package-scaffold-agent` replaces `pypi-package-agent`, `php-package-agent` and `cargo-package-scaffold-agent` in both runtimes (NuGet had none); it pushes a package or release tag only with the user's go-ahead (the old PHP agent tagged and pushed on its own). Counts: skills 51 → 48, agents 37/37 → 35/35, commands unchanged. | Same pattern as the feature-slice and migration-manager merges. The gold standard has to be a live skill; the merged SKILL.md is itself the layout example (5 sections, depth in `references/`), so it replaces the deleted one rather than picking an unrelated skill. |
| 2026-12-15 | **Merged the four React/Vue app and component scaffolders into `frontend-scaffolder`** (session 9, fourth step-4 family merge). `react-app-`, `vue-app-`, `react-component-` and `vue-component-scaffolder` became `skills/frontend-scaffolder/` with two scopes per framework: one entry file per framework and scope (`references/{react,vue}-{app,component}.md` = the old SKILL.md body, moved; the state tag renamed to `<frontend-scaffolder-state>`) and deeper files renamed `references/<framework>-<scope>-<topic>.md`, all named in SKILL.md. DETECT picks the framework from `package.json` and the scope from whether an app exists. `frontend-scaffold-agent` replaces the four per-framework app/component agents in both runtimes. Callers repointed. Counts: skills 48 → 45, agents 35/35 → 32/32, commands unchanged. | Same pattern as the earlier family merges; app and component share one skill with two scopes (as `architecture-review` has modes), because they share the toolchain, the a11y baseline and the grounding note, and DETECT can tell them apart. |
| 2026-12-15 | **Merged the five API scaffolders into `api-scaffolder`** (session 9, fifth and last step-4 family merge). `minimal-api-scaffolder`, `dotnet-controller-api-scaffolder`, `fastapi-scaffolder`, `php-api-scaffolder` and `axum-scaffolder` became `skills/api-scaffolder/` with one entry file per stack and .NET style (`references/{dotnet-minimal,dotnet-controller,python,php,rust}.md` = the old SKILL.md body, moved; the state tag renamed to `<api-scaffolder-state>`) and deeper files renamed `references/<stack>-<topic>.md`, all named in SKILL.md. DETECT keeps the .NET split: `[ApiController]`/`ControllerBase` → the controller entry, which conforms to the existing codebase and never converts it; `MapGet`/`MapGroup` or a new project → the Minimal API entry. `feature-slice` now routes a layered .NET controller API to `api-scaffolder` (controller style). `api-scaffold-agent` replaces `fastapi-`, `php-api-` and `axum-scaffold-agent` in both runtimes and also covers .NET, which had no API agent. Callers repointed; the README's per-language scaffolder table and the Enterprise .NET, Python, PHP and Rust suite rows are gone. Counts: skills 45 → 41, agents 32/32 → 30/30, commands unchanged. | Completes step 4 of `thoughts/shared/2026-12-14-skill-list-complexity.md`: the language × job grid is now one skill per job (54 → 41 skills this session). Same pattern as the earlier merges. |
| 2026-12-15 | **House rules replaced: the four-part test, and only Core Philosophy + Workflow required** (supersedes the "≥ 2 reference files", mandatory state block, epigraph and Integration requirements of the 2026-06-03 lean-layout decision and the 2026-07-22 minimal-tier relaxation; zero-based roster plan Phase 0.1). A skill exists only if the model gets the task wrong without it, it is a repeatable workflow, it can't be a script or template, and it beats no skill on a measured L2/L3 task. Lint: SK021 requires only Core Philosophy and Workflow (SK022 order and SK023 no-extra-sections stay); SK030 (state block required), SK040 (`references/` required) and SK041 (reference count per tier) retired; SK031–SK033 and SK042–SK044 still check any state block or reference file that exists. `intent.md` "Completeness wins for skill bodies" → brevity wins. No skill changes; lint stays clean. | The three retired rules checked shape as a stand-in for quality, and forced filler (the 2026-07-22 decision already found the count rule did). SkillsBench measured "comprehensive" skills worse than none. Lint checks integrity; quality is measured by L2/L3 (`thoughts/shared/2026-12-15-skills-zero-based.md` §1). Owner decision, session 10. |
| 2026-12-15 | **Gold standard → `tdd-loop`** (supersedes the same-day `package-scaffold` choice, which Phase 2 drops). 87 lines, minimal tier by size, all five canonical sections. `test_real_corpus.py` case 2 and the `tier.py` docstrings now name it; pointers in this file, `constraints.md`, `evals.md` moved. | The gold standard must outlive the roster cut; `tdd-loop` is kept in every version of the plan. Owner decision, session 10. |
| 2026-12-15 | **L4 rubric moved to `tools/skill-evals/rubric.md`** (was `skills/skill-creator/references/scoring-rubric.md`) and re-checked against the new house rules. Still 10 dimensions, so baselines keep their keys; D3 (layout) grades the required sections, D5 renamed State Tracking (a state block is optional; a multi-turn skill with no way to resume scores 1), D7 renamed Handoff Declaration (no table required), D8 renamed References Value (house-specific content, not principle/anti-pattern table counts), D9 (hygiene: pointed-at files, a table of contents over 100 lines; no `references/` is fine), D10 drops the WRONG/RIGHT requirement. Overrides: D5's "no state block → 1" and D9's "count → 1 or 3" removed; D3 line bands and the D5 collision override stay. The rubric sha changes, so earlier L4 baselines are not comparable. | `skill-creator` is dropped in Phase 2, and the rubric is harness data, not a skill reference. Dimensions that rewarded the retired rules would score lean skills down. Owner decision, session 10. |
| 2026-12-15 | **Phase 6 workflow shape decided: keep the `qrspi-*` names, add a greenfield mode, phases stay model-invocable.** One artifact folder per feature with `mode: brownfield \| greenfield` in `questions.md`; QRASPI's greenfield phases fold in as that mode. Agents keep preloading phase skills via `skills:`. Implemented in Phase 6, not yet. | Keeps the existing command names and agent preloading working; the one prefix avoids a rename across 4 agents and 12 commands. Owner decision, session 10. |

---

## Open Loops

- [ ] Skill count (currently 41) — update this file and README when skills are added or removed. API-scaffolder merge 2026-12-15 (was 45 → 41): `minimal-api-scaffolder`, `dotnet-controller-api-scaffolder`, `fastapi-scaffolder`, `php-api-scaffolder` and `axum-scaffolder` became `api-scaffolder` — see the paired Persistent Decision entry. Frontend-scaffolder merge 2026-12-15 (was 48 → 45): `react-app-`, `vue-app-`, `react-component-` and `vue-component-scaffolder` became `frontend-scaffolder` — see the paired Persistent Decision entry. Package-scaffold merge 2026-12-15 (was 51 → 48): `nuget-`, `pypi-`, `php-` and `cargo-package-scaffold` became `package-scaffold` — see the paired Persistent Decision entry. Migration-manager merge 2026-12-15 (was 54 → 51): `ef-`, `alembic-`, `php-` and `sqlx-migration-manager` became `migration-manager` — see the paired Persistent Decision entry. Feature-slice merge 2026-12-14 (was 59 → 54): `dotnet-vertical-slice` and the five `<lang>-feature-slice` skills became `feature-slice` — see the paired Persistent Decision entry. `architecture-journal` merged into `architecture-review` 2026-12-14 (was 60 → 59). `secure-by-design` folded into `owasp-security-review` 2026-12-14 (was 61 → 60). `qraspi-graduate` merged into `qraspi-implement` 2026-12-14 (was 62 → 61). `pattern-tradeoff-analyzer` merged into `architecture-review` 2026-12-14 (was 63 → 62). `technical-debt-assessor` cut 2026-12-14 (was 64 → 63). `pr-feedback-writer` cut 2026-12-14 (was 65 → 64). `session-context` cut 2026-12-14 (was 66 → 65) — see the paired Persistent Decision entry. Cross-language merge 2026-12-14 (was 80 → 66): the six `<lang>-security-review`, six `<lang>-architecture-checklist`, three `<lang>-modernization-analyzer`, `legacy-migration-analyzer` and `rust-migration-analyzer` became `owasp-security-review`, `architecture-checklist`, `modernization-analyzer` — see the paired Persistent Decision entry. Focus prune 2026-11-12 (was 83 → 78, team 72 → 71, professional 11 → 7): `tdd-agent` (skill), `system-design-kata`, `security-review-trainer`, `code-review-coach` removed; `refactor-challenger` merged into `technical-debt-assessor` — see the paired Persistent Decision entry. `jira-review` removed 2026-09-05 (was 84 → 83, team 73 → 72) — see the paired Persistent Decision entry. Vendored/adjacent skill removal 2026-08-08 (was 94 → 84, team 83 → 73, professional 12 → 11): `grilling`, `grill-me`, `grill-with-docs`, `codebase-design`, `domain-model`, `improve-codebase-architecture` (mattpocock vendor, sunset — see the 2026-08-08 Persistent Decision), `para-file`, `para-review`, `substack-writer` — commit `a2e1643`/`6904917`. `zoom-out` removed 2026-07-22 (was 95 → 94, team 83 → 82) — deleted upstream, local fork orphaned. Grill family re-vendored 2026-07-22 (was 93 → 95, team 81 → 83): `grilling` + `grill-with-docs` added alongside the re-vendored `grill-me`; `/grill-with-docs` added in both runtimes (commands 25 → 26). Vue family added 2026-07-19 (was 87 → 93, team 75 → 81): 6 skills (`vue-architecture-checklist`, `vue-security-review`, `vue-feature-slice`, `vue-component-scaffolder`, `vue-app-scaffolder`, `vue-modernization-analyzer`), mirroring the React family exactly; no commands (React has none either). Product & GitHub suite retired 2026-07-11 (was 90 → 87, team 78 → 75): dropped `to-prd` + `to-issues` (mattpocock PRD writer + PRD→GitHub-issues decomposer), then `triage-issue` (GitHub/Jira bug triage) — all as out-of-scope for the engineering-workflow toolkit: specs live in Jira/Confluence and the QRSPI/QRASPI workflows own technical spec/plan. All three skill-only, no agents/commands. `to-prd`/`to-issues` attribution entries removed from `.matt-pocock-attribution.yml`; the Product & GitHub suite row removed from the Skill Suites table. `codebase-design` added 2026-07-11 (was 89 → 90): the mattpocock deep-module vocabulary skill (team, team 77 → 78) — glossary of module/interface/depth/seam/adapter/leverage/locality + `references/DEEPENING.md` + `references/DESIGN-IT-TWICE.md`; `disable-model-invocation` vocabulary provider, no agent/command. Fills the APOSD vocabulary dependency the earlier `improve-codebase-architecture` port assumed but never imported; cross-linked from that skill's intro + Integration. `substack-writer` added 2026-07-04 (was 88 → 89): multi-pass editorial pipeline turning raw technical notes into publication-quality Substack/blog posts (professional); skill-only, no agent/command (professional 11 → 12, team unchanged at 77). `oss-vetting` added 2026-06-25 (was 87 → 88): federal OSS/SBOM vetting assessment skill (team), with paired `oss-vetting-agent` in both runtimes (agents 44/44 → 45/45) and `/oss-vetting` command in both runtimes (commands 24/24 → 25/25). PARA knowledge-management pair added 2026-06-20 (was 85 → 87): `para-file` + `para-review` (team), each with `/para-file` + `/para-review` commands in both runtimes (commands 22 → 24); no agents. Edge supplement spin-out 2026-06-20 moved 5 more out (was 90 → 85): `model-optimization`, `ollama-model-workflow`, `rag-pipeline-python`, `rag-pipeline-dotnet`, `mcp-server-scaffold` → `edge-ai-robotics-automation-toolkit`. Quality prune 2026-06-20 dropped 8 (was 98 → 90): the edge/IoT/robotics cluster (`picar-x-behavior`, `jetson-deploy`, `sensor-integration`, `edge-cv-pipeline`, `fleet-management`, `anomaly-detection`) + `caveman` + `tdd-pair`. `dotnet-controller-api-scaffolder` added 2026-06-03 (was 102 → 103): controller-based Web API scaffolder that conforms to existing conventions; skill-only, no agent/command (matches the .NET family convention — `minimal-api-scaffolder` et al. have no agents). Same change made `dotnet-architecture-checklist` style-aware (layered/N-tier controller branch via `references/layered-ntier.md`) — no count change. QRSPI added 5 phase skills 2026-06-02 (was 81); QRASPI added 8 (`fitness-functions` + the 7 phase/graduate skills) 2026-06-03 (was 86, → 94); TDD cluster consolidated 8→5 on 2026-06-03 (→ 91); cross-language architecture+security parity 2026-06-03 (renamed `python-arch-review`→`python-architecture-checklist`; +`php-architecture-checklist`, +`php-security-review`, +`security-review-federal`; −`dotnet-security-review-federal`, −`python-security-review-federal` → 92); PHP family parity 2026-06-03 (+`php-feature-slice`, +`php-api-scaffolder`, +`php-package-scaffold`, +`php-migration-manager` → 96); React family parity 2026-06-03 (+`react-architecture-checklist`, +`react-security-review`, +`react-feature-slice`, +`react-component-scaffolder`, +`react-app-scaffolder`, +`react-modernization-analyzer` → 102 → 103 with `dotnet-controller-api-scaffolder`); RPI sunset 2026-06-19 removed the 4 `rpi-*` skills + `spec-implement` (→ 98).
- [x] Agent count parity — Claude Code (30) vs. OpenCode (30) — api-scaffolder merge 2026-12-15 replaced `fastapi-`, `php-api-` and `axum-scaffold-agent` with `api-scaffold-agent` in both runtimes (was 32/32 → 30/30); frontend-scaffolder merge 2026-12-15 replaced `react-app-`, `vue-app-`, `react-component-` and `vue-component-scaffold-agent` with `frontend-scaffold-agent` in both runtimes (was 35/35 → 32/32); package-scaffold merge 2026-12-15 replaced `pypi-package-agent`, `php-package-agent` and `cargo-package-scaffold-agent` with `package-scaffold-agent` in both runtimes (was 37/37 → 35/35); migration-manager merge 2026-12-15 replaced `alembic-`, `php-` and `sqlx-migration-agent` with `migration-agent` in both runtimes (was 39/39 → 37/37); feature-slice merge 2026-12-14 replaced the five `<lang>-feature-slice-agent` (python/php/rust/react/vue) with `feature-slice-agent` in both runtimes (was 43/43 → 39/39); cross-language merge 2026-12-14 replaced 11 per-language agents (`python`/`react`/`rust`/`vue-security-agent`, `react`/`rust`/`vue-arch-checklist-agent`, `python`/`react`/`vue-modernization-agent`, `rust-migration-agent`) with `owasp-security-agent`, `arch-checklist-agent`, `modernization-agent` in both runtimes (was 51/51 → 43/43); Vue family added `vue-arch-checklist-agent`, `vue-security-agent`, `vue-modernization-agent`, `vue-feature-slice-agent`, `vue-component-scaffold-agent`, `vue-app-scaffold-agent` in both runtimes 2026-07-19 (was 45/45 → 51/51); `oss-vetting-agent` added in both runtimes 2026-06-25 (was 44/44 → 45/45); edge supplement spin-out 2026-06-20 moved `model-optimization-agent` to `edge-ai-robotics-automation-toolkit` in both runtimes (was 45/45 → 44/44); quality prune 2026-06-20 removed `sensor-anomaly-agent` + `fleet-deployment-agent` in both runtimes (was 47/47 → 45/45); QRSPI added `qrspi-orchestrator` + `qrspi-implement` 2026-06-02 (was 35/35, resolved 2026-05-19); QRASPI added `qraspi-orchestrator` + `qraspi-builder` 2026-06-03 (was 37/37); PHP family parity 2026-06-03 added `php-feature-slice-agent`, `php-api-scaffold-agent`, `php-package-agent`, `php-migration-agent` in both runtimes (was 39/39, → 43/43); React family parity 2026-06-03 added `react-feature-slice-agent`, `react-component-scaffold-agent`, `react-app-scaffold-agent`, `react-security-agent`, `react-modernization-agent`, `react-arch-checklist-agent` in both runtimes (was 43/43, → 49/49); RPI sunset 2026-06-19 removed `rpi-planner`/`rpi-implement` in both runtimes (→ 47/47).
- [x] Commands layer — `claude/commands/` (22 commands) and `opencode/commands/` (22 commands) — `/grill-me`, `/grill-with-docs`, `/para-file`, `/para-review` deleted 2026-08-08 (orphaned by the same-day skill cleanup; was 26/26 → 22/22). `/grill-with-docs` added in both runtimes 2026-07-22 (was 25/25 → 26/26) — `/oss-vetting` added in both runtimes 2026-06-25 (was 24/24 → 25/25) — PARA pair added `/para-file` + `/para-review` 2026-06-20 (was 22/22) — QRSPI added 5 (`/qrspi-questions`…`/qrspi-implement`) 2026-06-02 (was 10/10); QRASPI added 7 (`/qraspi-questions`…`/qraspi-graduate`) 2026-06-03 (was 15/15). No `rpi-*` commands, so sunset leaves commands at 22.
- [x] Lean-layout migration (line count) — every full-template `SKILL.md` is ≤ 200 lines (completed 2026-06-26). Re-verify with the Contributor Validation commands after adding or editing a skill.
- [x] Lean-layout migration (section canonicalization) — completed 2026-11-13: `skill-evals lint --rule SK023` is clean (was 125 sections across 38 full-template SKILL.md files on 2026-08-02; 90 across 31 before the final pass). See the 2026-11-13 Persistent Decision.

---

## Skill Suites

| Suite | Skills | Focus |
|-------|--------|-------|
| TDD | tdd-loop (the canonical loop) + evaluate-tests (quality & compliance audit); the `tdd-agent` agent is the autonomous operating mode | Test-Driven Development lifecycle |
| Cross-language | owasp-security-review, architecture-checklist, modernization-analyzer, feature-slice, migration-manager, package-scaffold, frontend-scaffolder, api-scaffolder | One skill per job for every stack (.NET, Python, PHP, Rust, React, Vue; modernization also C/C++ → Rust; migrations and packages .NET, Python, PHP, Rust; frontend scaffolding React and Vue, app or component scope; API scaffolding .NET Minimal API or controllers, FastAPI, Laravel, Axum). DETECT picks the stack and loads `references/<lang>.md`; deeper files are `references/<lang>-<topic>.md`. Driven by `owasp-security-agent`, `arch-checklist-agent`, `modernization-agent`, `feature-slice-agent`, `migration-agent`, `package-scaffold-agent`, `frontend-scaffold-agent`, `api-scaffold-agent`. |
| Security (cross-language) | security-review-federal, oss-vetting | Shared language-agnostic federal/gov work. `security-review-federal` is the overlay (NIST 800-53, FIPS, CUI, POA&M, EO 14028, DOE 205.1B) applied on top of the base `owasp-security-review`; `oss-vetting` vets one package and writes `docs/oss-vetting/<package>@<version>.md` — evidence statuses (identity/integrity, Scorecard, SBOM vs CISA 2026 minimum elements, advisories, maintenance/license, transitives), a D1–D7 disqualifier list, and an Approve / Approve with conditions / Reject verdict, scored against SSDF v1.1, SP 800-161r1 and the CISA OSS guide (C4); does not assess CUI suitability. |
| Coaching | architecture-review (incl. pattern-tradeoff and decision-journal modes), dependency-mapper | Engineering judgment and communication modes. |
| Agent Support | automated-code-review, test-scaffold, doc-sync, supply-chain-audit, environment-health, research-synthesis, task-decomposition | Domain knowledge for agents |
| Agent Design | spec-coach | Interactive spec design coach — skills, agents, PRDs, and GitHub Spec Kit |
| QRSPI Workflow | qrspi-questions, qrspi-research, qrspi-spec, qrspi-plan, qrspi-implement | Questions-Research-Spec-Plan-Implement: instruction-budget-disciplined replacement for RPI. No-magic-words artifact gates, ticket-hidden research, Design Brain-Dump → Structure Outline, vertical-slice plans, per-slice Red-Green-Refactor. Driven by the `qrspi-orchestrator` (alignment) + `qrspi-implement` (execution) agents and the renamed `research-*` read-only subagents. For an EXISTING codebase / adding a feature. |
| QRASPI Workflow | fitness-functions, qraspi-questions, qraspi-research, qraspi-architecture, qraspi-skeleton, qraspi-plan, qraspi-implement (ends with the graduation handoff) | Questions-Research-Architecture-Skeleton-Plan-Implement for a NEW system (greenfield V0/V1), then graduation to QRSPI. Locks path-dependent decisions as MADR ADRs with alternatives + Mermaid C4, lands a runnable walking skeleton with fitness functions as merge-blocking CI gates (CI-green exit gate), grows it slice-by-slice with Red-Green-Refactor, then hands off to QRSPI. Driven by `qraspi-orchestrator` (no-edit Q/R/A/P) + `qraspi-builder` (edit Skeleton/Implement/Graduate); `fitness-functions` is the one extracted primitive. For a NEW system from scratch — the greenfield counterpart to QRSPI. |
| Other | jira-comment-writer, confluence-guide-writer, dotnet-sql-react-app-scaffold | Language/tool-specific reviews and documentation generation |

---

## Team

| Name | Role | Notes |
|---|---|---|
| Michael K. Alber | Owner / Primary contributor | Reviews all changes to global files and project-templates |

---

## Project Boot Ritual

Follow the global Session Boot Ritual (see global `CLAUDE.md` / `AGENTS.md`). Repo-specific deltas:
read this file plus `intent.md` and `constraints.md`, and confirm the **Persistent Decisions** and
**Open Loops** above before starting. Tooling (grounded-code-mcp, Microsoft Learn MCP, grounding
workflow) is defined globally — not repeated here.
