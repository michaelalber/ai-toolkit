# AI Toolkit

[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Skills](https://img.shields.io/badge/skills-16-blue)](#skills)
[![Agents](https://img.shields.io/badge/agents-10-blue)](#agents)
[![Commands](https://img.shields.io/badge/commands-16-blue)](#commands)
[![Platforms](https://img.shields.io/badge/platforms-Claude%20Code%20%7C%20OpenCode%20%7C%20Pi-informational)](#install)

**16 skills, 10 agents, and 16 slash commands for AI-assisted software development** — TDD,
a structured feature workflow, and design, security, scaffolding and migration skills for .NET,
Python, PHP and React, each measured by an eval harness. Works with [Claude Code](https://claude.ai/code), [OpenCode](https://opencode.ai/), and
[Pi](https://pi.dev).

> Edge AI, ML, robotics, and industrial automation skills live in the companion
> [edge-ai-robotics-automation-toolkit](../edge-ai-robotics-automation-toolkit).

---

## Why

I kept writing the same guidance for AI coding assistants: how to run a real TDD cycle, how to review
for OWASP, how to scaffold a vertical slice. This toolkit encodes that guidance as reusable,
opinionated prompts so the assistant reasons the way I'd want a senior engineer to — with discipline,
domain knowledge, and explicit tradeoffs.

## How the skills are tested

A skill stays only if it beats no skill on a measured task. [`tools/skill-evals`](tools/skill-evals/README.md)
is the harness that measures it:

- **L1 lint** (no model) checks every skill's structure, pointers and frontmatter; it gates commits.
- **L2 routing** asks a model which skill fits each of 59 prompts, including prompts where no skill
  should fire.
- **L3 output** runs a skill as the system prompt, with a no-skill control, and judges the reply
  against that skill's own rules.

The roster was cut from 41 skills to 16 and re-measured after every merge. On a local 27B model
(3 samples per prompt), L2 routing picks the right skill first in **53 of 58** scoreable prompts
(0.91), and has it in its top two every time
([`baselines/routing-2026-12-17.run.json`](tools/skill-evals/baselines/routing-2026-12-17.run.json)). See
[`pi/SKILLS-local.md`](pi/SKILLS-local.md) for what that means per skill on local models.

## How it works

| Primitive                                                   | Invoked by               | Lives in                                                    |
| ----------------------------------------------------------- | ------------------------ | ----------------------------------------------------------- |
| **Skills** — domain expertise as structured prompts         | the model, automatically | `skills/<name>/SKILL.md` (+ `references/` loaded on demand) |
| **Agents** — autonomous executors with tools and guardrails | you or another agent     | `claude/agents/`, `opencode/agents/` (kept in parity)       |
| **Commands** — `/name` that injects live shell state first  | you                      | `claude/commands/`, `opencode/commands/`                    |

```
/tdd → injects live test output → tdd-loop skill drives RED-GREEN-REFACTOR → hooks build after each write
```

Global config (`claude/global/`, `opencode/global/`, `pi/global/`) sets standards for every project;
[`project-templates/`](project-templates/README.md) adds per-project context on top.

---

## Install

|          | Claude Code | OpenCode | Pi                                                                                        |
| -------- | ----------- | -------- | ----------------------------------------------------------------------------------------- |
| Skills   | ✅          | ✅       | ✅ (`/skill:<name>`)                                                                      |
| Commands | ✅          | ✅       | ✅ as prompt templates (no `!` shell injection)                                           |
| Agents   | ✅          | ✅       | ❌ no subagents — QRSPI phases are artifact-gated, so you drive them one at a time        |

```bash
bash scripts/install-claude.sh     # → ~/.claude (respects CLAUDE_CONFIG_DIR)
bash scripts/install-opencode.sh   # → ~/.config/opencode
bash scripts/install-pi.sh         # → ~/.pi/agent
bash scripts/install-agents.sh     # → ~/.agents/skills (Goose, Open WebUI, other tools)
```

PowerShell equivalents (`*.ps1`) sit next to each script. Re-running a script removes skills,
agents, and commands deleted from the repo; skills you added by hand are kept.

The scripts install skills, agents, and commands only. **Global config is a manual step** — see each
platform's guide:

- [`claude/global/README.md`](claude/global/README.md) — `CLAUDE.md`, hooks, permissions. Run its
  verification checks: a misconfigured hook fails silently.
- [`opencode/global/README.md`](opencode/global/README.md) — providers, Ollama tuning, permissions.
- [`pi/global/README.md`](pi/global/README.md) — Ollama setup, context length, model choice.

Other tools (Cursor, Windsurf, Copilot) read the root [`AGENTS.md`](AGENTS.md).

Running mostly on local models? See [`docs/LOCAL-FIRST-WORKFLOW.md`](docs/LOCAL-FIRST-WORKFLOW.md)
(when to escalate to a cloud model) and [`docs/LOCAL-AI-CHEATSHEET.md`](docs/LOCAL-AI-CHEATSHEET.md)
(which local tool for which task).

---

## Skills

One line per skill; the `SKILL.md` frontmatter says exactly when each one triggers.

Skills that cover several stacks (.NET, Python, PHP, React) detect the stack and load that
language's reference file (`references/<lang>.md`).

### Workflow

| Skill                 | Purpose                                         |
| --------------------- | ----------------------------------------------- |
| `tdd-loop`            | The canonical RED-GREEN-REFACTOR loop           |
| `evaluate-tests`      | Audit test quality and TDD compliance           |
| `qrspi-questions`     | QRSPI 1/6: set the mode (existing codebase or new system), surface unknowns |
| `qrspi-research`      | 2/6: ticket-hidden codebase research, or the solution landscape for a new system |
| `qrspi-spec`          | 3/6: design brain-dump → structure outline; new system: MADR ADRs + Mermaid C4 |
| `qrspi-skeleton`      | 4/6, new system only: walking skeleton, CI green |
| `qrspi-plan`          | 5/6: vertically sliced plan                     |
| `qrspi-implement`     | 6/6: execute the plan slice by slice; a new system then graduates |

### Design & Security

| Skill                    | Purpose                                                                 |
| ------------------------ | ----------------------------------------------------------------------- |
| `design`                 | Grade a codebase against its own style; Socratic critique; compare 2–3 patterns; ADR journal; DDD domain model |
| `fitness-functions`      | Architecture rules as merge-blocking CI gates                           |
| `owasp-security-review`  | OWASP Top 10 review per stack, a per-change Secure-by-Design gate, or a federal mode (NIST 800-53 / FIPS 140-3 / CUI / POA&M) |
| `oss-vetting`            | Vet one package: integrity, SBOM, advisories, license                   |

### Build

| Skill                           | Purpose                                                          |
| ------------------------------- | ---------------------------------------------------------------- |
| `feature-slice`                 | Scaffold a feature as a vertical slice, or one endpoint with OpenAPI, versioning and auth: .NET (CQRS, Minimal API or existing controllers), FastAPI, Laravel, React |
| `dotnet-sql-react-app-scaffold` | New .NET + SQL Server + React project on GitLab or GitHub (other hosts adapted): standard stack, private feeds, protected branches, CI template |

### Data

| Skill               | Purpose                                                                 |
| ------------------- | ----------------------------------------------------------------------- |
| `migration-manager` | Migration lifecycle with SQL review and a tested rollback: EF Core, Alembic, Laravel |

### PM

| Skill                  | Purpose                                                          |
| ---------------------- | ---------------------------------------------------------------- |
| `requirements-capture` | Meeting transcript or email / SOW → requirements; merge captures into one bundle |

## Agents

10 agents, identical in Claude Code and OpenCode format.

- **General:** `tdd-agent`, `code-review-agent`, `pm-capture-agent`, `oss-vetting-agent`,
  `owasp-security-agent` (any supported language). Other jobs run
  through the skills. Browse [`claude/agents/`](claude/agents/).
- **Workflow (spawned by the commands, not called directly):** `qrspi-orchestrator`
  (no edit access), `qrspi-builder` (edits source), and the read-only `research-file-locator`,
  `research-code-analyzer`, `research-pattern-finder`.

## Commands

| Command                                                                                | What it does                          |
| -------------------------------------------------------------------------------------- | ------------------------------------- |
| `/tdd`                                                                                 | TDD cycle against live test output    |
| `/evaluate-tests [path]`                                                               | Audit test quality and TDD compliance |
| `/code-review`                                                                         | Review the current `git diff`         |
| `/security-review [path]`                                                              | OWASP review of a path                |
| `/oss-vetting [pkg@ver]`                                                               | Vet a package; writes docs/oss-vetting/ |
| `/arch-review [component]`                                                             | Socratic architecture challenge       |
| `/new-feature [Name]`                                                                  | Scaffold a vertical slice (any stack) |
| `/migrate [Name]`                                                                      | Migration with safety checks (any stack) |
| `/research [topic]`                                                                    | Multi-source research briefing        |
| `/context-prime`                                                                       | Session brief from git state          |
| `/qrspi-{questions,research,spec,skeleton,plan,implement} [feature]`                   | One QRSPI phase each                  |

QRSPI phase artifacts go in `thoughts/shared/qrspi/<date>-<slug>/`, for an existing codebase
(brownfield) or a new system (greenfield, which adds the skeleton phase); each phase refuses to run
until the previous artifact exists. See
[`docs/structured-workflows-overview.md`](docs/structured-workflows-overview.md).

---

## Repository layout

```
skills/              16 skills (flat; one directory per skill)
claude/              agents/, commands/, global/ (→ ~/.claude)
opencode/            agents/, commands/, global/ (→ ~/.config/opencode)
pi/global/           Pi config (→ ~/.pi/agent)
project-templates/   per-project context files to copy into your repo
scripts/             install scripts (Bash + PowerShell)
tools/               standalone utilities, each with its own README:
                     pdf2md, web2md, code2md (→ RAG-ready Markdown),
                     ollama-evals (local model evals), skill-evals (lints and evaluates skills/)
bakeoff/             harness that benchmarks agent setups on fixed coding tasks
docs/                workflow and local-AI guides
```

Contributing: read [`CLAUDE.md`](CLAUDE.md) (conventions), [`constraints.md`](constraints.md), and
[`DEVELOPER.md`](DEVELOPER.md) (setup). Run `skill-evals lint` before committing a skill change.

---

## Author

**Michael K. Alber** — [codeberg.org/michaelkalber](https://codeberg.org/michaelkalber)

Related: [grounded-code-mcp](https://codeberg.org/michaelkalber/grounded-code-mcp) (local RAG server
for coding agents)

## License

MIT — see [LICENSE](LICENSE).
