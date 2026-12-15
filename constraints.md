# AI Toolkit — Constraints
<!-- Discipline 4: Specification Engineering — Primitive 3: Constraint Architecture
     Framework: Four Prompt Disciplines & Five Primitives (Nate B. Jones, v2026.03.2)

     PROJECT-LEVEL FILE — supplements claude/global/CLAUDE.md and opencode/global/AGENTS.md.
     Global standards (security, commit format, code quality) apply unconditionally.
     This file adds constraints specific to contributing to this repository. -->

---

## Must Do

- Read `AGENTS.md` (root), `intent.md`, and this file before beginning any task.
- Apply the four-part house test before adding a skill (CLAUDE.md § House Rules), and follow the lean layout — use `skills/tdd-loop/SKILL.md` as the gold standard; keep SKILL.md ≤ 200 lines and push depth the model needs (house conventions, decision tables, templates) to `references/`.
- Follow the 10-section agent template exactly — both Claude Code and OpenCode versions must be present.
- Point at every file in a skill's `references/` from its SKILL.md; `references/` itself is optional.
- Ensure every new state block XML tag (state blocks are optional) is unique **across families** before committing. A skill
  *family* — a set of skills running one workflow over different subject matter, such as the six
  `*-security-review` — may share a tag, provided the family is declared in
  `tools/skill-evals/baselines/state-tag-families.yaml` with a written rationale. Verify with
  `cd tools/skill-evals && uv run skill-evals lint --rule SK032`.
- Run `cd tools/skill-evals && uv run skill-evals lint --baseline baselines/known-defects.yaml`
  before committing any change under `skills/`. It exits non-zero on a structural defect.
- Keep `claude/agents/` and `opencode/agents/` versions in sync — behavior must be identical, formats differ.
- Update skill/agent counts whenever a skill or agent is added or removed. Exact locations:
  - `README.md`: skills badge, at-a-glance table (Skills team, Agents Claude Code, Agents OpenCode), repo structure comments (team agent counts)
  - `AGENTS.md` (root): skill and agent count references in the inventory section
- Triage every new skill in `pi/SKILLS-local.md` with a Green / Yellow / Red rating and a one-line rationale before merging.
- When modifying `project-templates/`, verify the change is backward-compatible with existing user copies or document the breaking change.

---

## Must NOT Do

- Do not leave placeholder text (e.g., "TODO", "[fill in]") in any committed skill or agent file.
- Do not reuse a state block XML tag owned by an unrelated skill or agent, and do not add a
  family entry just to silence the check — the rationale field is the point.
- Do not silence a lint finding by lowering its severity. Fix it, or baseline it with a reason.
- Do not add a skill to `claude/agents/` without a matching `opencode/agents/` entry (unless the agent is explicitly marked single-platform with a documented reason).
- Do not modify `claude/global/CLAUDE.md`, `opencode/global/AGENTS.md`, or any file under `pi/global/` without explicit human approval — all three are installed globally and affect every session on the user's machine.
- Do not move a skill or agent without updating all cross-references in `AGENTS.md`, `README.md`, and any skills that reference it in their Integration section.
- Do not call PyTorch's evaluation mode method in Python code examples — the security hook triggers on this string. Use `model.train(False)` instead.
- Do not create a local `spec.md` — task specs live in your issue tracker or spec system.
- Do not embed specific book titles, proprietary document names, personal file paths, or user-specific tool names in `claude/global/` or `opencode/global/` files — these are public templates in a public repo. Collection descriptions must describe domains and topic areas, not the specific documents a particular user has ingested into their grounded-code-mcp instance. The installed versions (`~/.claude/CLAUDE.md`, `~/.config/opencode/AGENTS.md`) may contain personal references; the source template files must not.

---

## Preferences

- Prefer editing an existing skill over creating a new one when the use case overlaps significantly.
- Prefer adding to a `references/` directory over embedding long reference content inline in `SKILL.md`.
- Prefer the grounded-code-mcp knowledge base over training data for language idioms, framework APIs, and security patterns.
- When both Claude Code and OpenCode versions need updating, update them in the same commit.

---

## Escalate Rather Than Decide

- Any proposal to change the 5-section lean layout structure itself.
- Adding a new skill suite or agent category not currently in `AGENTS.md`.
- Any change to `claude/global/`, `opencode/global/`, or `pi/global/` files — all three are installed to user machines and affect every session.
- Any change to install scripts (`scripts/`) that affects the installation target paths.
- Breaking Claude Code / OpenCode agent parity intentionally.
- Any change to `project-templates/` that would invalidate copies already in users' project roots.

---

## File Architecture Constraints

This project has two levels of context files. Agents must not confuse them:

| Level | Claude Code | OpenCode | Scope |
|-------|-------------|----------|-------|
| **Global** | `claude/global/CLAUDE.md` | `opencode/global/AGENTS.md` | All projects on the user's machine |
| **Project** | `CLAUDE.md` (root) | `AGENTS.md` (root) | This repository only |

- Global files define universal standards — do not duplicate their content in the project-level files.
- Project-level files define what is specific to this repository — the template structure, agent formats, and toolkit conventions.
- `project-templates/` contains templates for users to copy into their own projects — these are neither global nor project-level files for this repo.
