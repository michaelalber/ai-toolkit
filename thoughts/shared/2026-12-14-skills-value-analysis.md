# Skills value analysis: do these skills help AI coding agents?

**Date:** 2026-12-14 · **HEAD:** `a385554` · **Scope:** read-only review. Nothing was changed.

**Sources:**
- The routing baseline `tools/skill-evals/baselines/routing-2026-12-13.run.json` and two L3 runs (`runs/2f92025b069b`, `runs/4a4de56a8ab6`).
- A full read of all 80 `skills/*/SKILL.md`. About a dozen were read directly; a subagent read all 80 and skimmed their `references/`.
- Current guidance from Anthropic's skill authoring best practices, the Claude Code skills docs, the agentskills.io spec and the anthropics/skills `skill-creator`, plus recent published studies (cited below).

---

## Bottom line

Some skills are valuable. Most aren't yet, and the current evals can't tell the two apart.

- **What the evals do show:** local models *pick* the right skill most of the time (L2), and they *partly follow its text* (L3).
- **What they don't show:** that any skill makes the agent's code or decisions better than the same model with no skill. That is the question that matters.

---

## 1. What the tests prove, and what they don't

| Layer | Result | What it means |
|---|---|---|
| **L2 routing** | 0.78–0.96 pass across the 5 local models | Optimistic. Prompts reuse the skill's own words (e.g. "Run cargo-audit and cargo-deny … unsafe block"), and the model gets only the `skill` tool and a short system prompt. Vercel found a skill was never invoked in 56% of cases inside a real agent harness. Read 0.94 as an upper bound. |
| **L3 quality** | 3–9 of 12 passed; the same model swings 8 → 4 between runs | Mostly measures problems in the test setup, not the skills (see below). |
| **"Is the outcome better?"** | **Not measured anywhere** | L3 has no run without the skill. `bakeoff/pi_bench.py` compares a bare run (`--no-skills`) with a guarded run (the full setup), never one skill on vs off. |

### Routing baseline (tool protocol, Modelfile sampling, 3 samples, majority = pass)

| Model | Pass | Unusable tool calls | False fires |
|---|---|---|---|
| qwen3.8 | 0.96 | 3 | 0 |
| gemma4:31b | 0.94 | 1 | 3 |
| gemma4:26b | 0.94 | 0 | 4 |
| inkling-2-mini | 0.90 | 1 | 8 |
| flint | 0.78 | 10 | 0 |

- **Misses are mostly false fires on negatives:** "fix this typo", "what did I commit yesterday", "architecture feels messy".
- **Top over-trigger:** `session-context` (8), then `task-decomposition` (3).
- **Flint:** half its misses are calls to `bash`/`grep` tools the routing harness doesn't provide, because it explores first. That is a limit of the harness, not necessarily a routing fault.

### L3 run 2 (`4a4de56a8ab6`) by case

P = passed, f = failed. Columns are the five local models.

| Case | flint | gemma4:31b | gemma4:26b | inkling | qwen3.8 |
|---|---|---|---|---|---|
| alembic-migration-manager | f 0.73 | P 0.74 | P 0.69 | P 0.82 | P 0.88 |
| automated-code-review | f 0.69 | f 0.67 | f 0.61 | P 0.70 | f 0.00 |
| cargo-package-scaffold | f 0.28 | f 0.67 | f 0.69 | P 1.00 | f 0.25 |
| dotnet-architecture-checklist | P 0.89 | P 0.87 | P 0.88 | P 0.88 | P 0.96 |
| ef-migration-manager | P 0.79 | f 0.61 | f 0.50 | P 0.81 | P 0.90 |
| fitness-functions | f 0.41 | f 0.65 | f 0.60 | P 0.78 | f 0.71 |
| oss-vetting | f 0.54 | P 0.72 | f 0.54 | P 0.94 | P 0.81 |
| php-migration-manager | f 0.00 | P 0.81 | P 0.81 | P 0.88 | f 0.00 |
| python-security-review | P 0.95 | P 0.84 | P 0.85 | P 0.91 | P 0.98 |
| qraspi-skeleton | P 0.89 | f 0.62 | f 0.61 | f 0.00 | f 0.20 |
| qrspi-plan | f 0.00 | P 0.79 | P 0.71 | f 0.00 | f 0.06 |
| tdd-loop | f 0.71 | f 0.61 | f 0.56 | f 0.54 | f 0.64 |

(A 0.70 can be marked f when a must-pass criterion failed or a score rounds up; for example automated-code-review's must-pass failures.)

### Why the L3 numbers can't be trusted yet

- **Correct agent behaviour scores near zero.**
  - Flint on cargo: "Let me inspect the workspace first" scored 0.28.
  - qwen on qrspi-plan: "I'll start by loading the spec" scored 0.06.
  - Looking before acting is exactly what the skill's DETECT phase asks for, but a single reply with no tools can't show the later phases.
- **Making things up scores well.**
  - Every model wrote invented pytest output for tdd-loop.
  - qwen asserted `parse_duration("1h30m") == 3780` (the right answer is 5400), then wrote the general solution in GREEN, which breaks the skill's own minimum-code rule.
  - Cause: the model under test is never told it has no tools. Only the judge is told.
- **Server failures count as skill failures.** An empty reply (flint on qrspi-plan) and an HTTP 500 (inkling on qrspi-plan) both score 0.0.
- **The criteria are circular.** They are generated from each skill's own Non-Negotiable Constraints, so L3 asks "did it obey the skill?", not "was the result good?". A skill full of wrong advice would pass if the model obeyed it.
- **Coverage is thin.** 12 of 80 skills, single-turn, with no repository to work in.

---

## 2. What the published evidence says

| Source | Finding |
|---|---|
| SWE-Skills-Bench (arxiv.org/abs/2603.15401) | 98 software-engineering skills: average success went from 76.6% to 76.9%. 92 of 98 had no significant effect. Harmful skills "anchor the agent on their own templates" and override what the task asked (down to −17 pp). |
| SkillsBench (arxiv.org/html/2602.12670v1) | +16 pp on average, but only **+4.5 pp for software engineering**. 2–3 skills per task worked best (+18.6 pp); 4 or more dropped to +5.9 pp. "Comprehensive" skills did worse than none (−2.9 pp); compact or detailed ones did best. Self-generated skills: −1.3 pp. |
| Vercel, "AGENTS.md outperforms skills" | Skill never invoked in 56% of cases. A skill at default settings scored the same as no skill (53%); an ~8 KB AGENTS.md docs index scored 100%. Context that is always loaded wins for general knowledge; skills suit specific workflows the user triggers. |
| arxiv.org/abs/2602.16653 | 30–80B open models gain substantially from skills; very small models fail to select them. |
| IFScale (arxiv.org/abs/2507.11538) | Instruction-following falls as the number of instructions grows, and rules placed early get followed better. |
| Anthropic best practices | "Claude is already very smart": add only what it lacks. SKILL.md under 500 lines. References one level deep. Scripts for deterministic work. Validator → fix loops. Build evals first and measure a baseline without the skill. Test across several models. |
| anthropics/skills `skill-creator` | Write descriptions so they trigger eagerly ("Claude tends to undertrigger"). Explain the reason instead of ALL-CAPS MUST/NEVER. Run each eval with and without the skill and report pass rate, time and tokens. |

**What helps:** short, specific knowledge the model lacks; exact commands; scripts; validation loops.

**What doesn't:** textbook content, philosophy, long lists of constraints.

---

## 3. Problems in the skills themselves

About 20 of the 80 carry knowledge a model wouldn't already have. The rest is a shared template wrapped around generic content.

### Patterns across all skills (subagent greps over `skills/*/SKILL.md`)

- **80/80 open with an epigraph quote.** About 30 are made up or wrongly credited:
  - A "Fowler" line that isn't in *Refactoring*.
  - A misquoted Alan Kay line (`session-context:9`).
  - Invented "…Principle" credits.
- **80/80 have an Integration table:** tokens with nothing for the agent to do.
- **79 have an XML state block; 53 of those have more than 8 fields.** Anthropic's guidance uses checklists and files written to disk, not state blocks. Asking for a large state block each turn is a big part of why local models fail L3.
- **44 depend on `grounded-code-mcp`, and none says what to do when it's missing.** The 2026-11-10 bake-off found the knowledge base was called 0 times.
- **13 have a "keep context under 40%" rule.** No model can measure that.
- **13 point to a checklist "below" that has moved to `references/`.**
- **The descriptions add up to about 37k characters (~9k tokens),** loaded in every session. That is a real cost on local models.

### Broken behaviour

**Confirmed directly:**
- **The QRSPI gate can't pass.** `qrspi-spec` LOCK sets `status: ready-for-review` (`skills/qrspi-spec/SKILL.md:48`). `qrspi-plan` requires `status: approved` (`skills/qrspi-plan/SKILL.md:44`). No step tells anyone to set `approved`.
- **A grep that errors.** `grep -rn "->bind…"` at `skills/php-feature-slice/SKILL.md:62`: grep reads the leading `-` as a flag.
- **A verify step that never finishes.** `npm run dev` is a VERIFY step (`skills/react-app-scaffolder/SKILL.md:108`, same in vue-app-scaffolder). It never exits, so the agent hangs.
- **Out-of-date tools.**
  - Swashbuckle listed for .NET 10 (`skills/minimal-api-scaffolder/SKILL.md:101`); built-in `Microsoft.AspNetCore.OpenApi` replaced it from .NET 9.
  - `2to3` recommended (`skills/python-modernization-analyzer/SKILL.md:51`); it was removed in Python 3.13.

**Reported by the subagent, not checked:**
- **sqlx:** `sqlx migrate add` without `-r` creates no down file, so the required revert can't work.
- **alembic:** PLAN requires `alembic check` to be clean before generating, which fails by design right after a model change.
- **ESLint:** `--plugin security` and `--plugin jsx-a11y` load the plugins but turn on no rules (react/vue security and scaffolders).
- **php-feature-slice:** `pint --dirty` in VERIFY rewrites files.
- **rust-feature-slice:** a nested `tests/features/<n>/integration_test.rs` is never compiled.
- **security-review-federal FIPS table:** Argon2id, `sodium_*` and `ring` are listed as approved or validated; they aren't. It should lead with FIPS 140-3. DOE O 205.1B may be superseded (needs checking).
- **test-scaffold:** FluentAssertions + NSubstitute contradicts the house stack (Shouldly + Moq). It and dotnet-sql-react-app-scaffold recommend EF InMemory, which Microsoft advises against.
- **ef-migration-manager:** the rollback test runs against whatever database is configured, with no dev-only guard.
- **php-package-scaffold:** runs `git tag` / `git push` with no ask-first step.
- **qraspi-skeleton:** still carries the `edge-ai-device` archetype after the edge spin-out.
- **dependency-mapper:** its example SDP "violation" actually complies with the principle.
- **confluence-guide-writer:** `:::info` callouts are not Confluence syntax.
- **qrspi-research / qraspi-research:** refer to the "Task tool", which is now the Agent tool.

### Duplication

- **The 6 security reviews are about 90% the same text.**
- **The 6 architecture checklists share one template.** dotnet's also contradicts itself: value #2 calls cross-feature imports a violation, while the skill promises not to penalize layered code.
- **The python/react/vue modernization analyzers share one structure.**
- **`session-context`** duplicates `/context-prime` and context-builder-agent. It is also the top false trigger in routing.
- **`qraspi-graduate`** duplicates qraspi-implement's CLOSEOUT step.
- **`architecture-journal`** defines a second ADR format that conflicts with QRASPI's MADR template in `docs/adr/`.

### Where the house standards differ from Anthropic's

- **ALL-CAPS rules.** `skill-creator` treats ALL-CAPS NEVER/MUST as a warning sign and asks for the reason instead; the corpus has 50 of them.
- **This repo's `skill-creator` builds in the bloat.** It requires a 10-row principles table, an 8-row anti-pattern table, and at least 2 reference files.
- **"Do NOT use" clauses.** Harmless, but Anthropic sources don't prescribe them; their advice is to make descriptions *more* eager to trigger.

### Verdict by family (subagent audit)

| Family | Verdict |
|---|---|
| \*-security-review (6) | MERGE into one skill with a reference file per language |
| security-review-federal | KEEP, fix the FIPS facts |
| secure-by-design | MERGE into the security review as a per-PR mode |
| \*-architecture-checklist (6) | MERGE with per-language references; keep the dotnet style detection |
| \*-feature-slice (5) + dotnet-vertical-slice | TRIM the philosophy; fix the commands |
| Endpoint scaffolders | KEEP dotnet-controller-api-scaffolder; TRIM the rest |
| React/Vue app and component scaffolders | TRIM; fix VERIFY |
| dotnet-sql-react-app-scaffold | KEEP (highest organisation-specific value) |
| \*-migration-manager (4) | TRIM; possibly MERGE with per-tool references |
| Modernization analyzers | MERGE python/react/vue; TRIM the others |
| Package scaffolds | KEEP cargo; TRIM the others |
| qrspi-\* (5) | REWRITE the gate wording |
| qraspi-\* (7) | KEEP; MERGE graduate into implement |
| fitness-functions, evaluate-tests, oss-vetting | KEEP |
| tdd-loop | TRIM to ~30 lines |
| test-scaffold | REWRITE to match the house stack |
| automated-code-review, doc-sync, supply-chain-audit, environment-health, research-synthesis | TRIM |
| session-context | CUT (keep `/context-prime`) |
| task-decomposition | REWRITE (frontier only) |
| skill-creator | REWRITE (align with current best practices; call `skill-evals lint`) |
| Coaching (pr-feedback-writer, technical-debt-assessor) | CUT |
| pattern-tradeoff-analyzer | MERGE into architecture-review |
| dependency-mapper | REWRITE as a script |
| architecture-journal | MERGE its ADR format with qraspi-architecture's template |
| spec-coach | TRIM |
| Capture trio, jira-comment-writer, confluence-guide-writer | KEEP; TRIM; fix the syntax |

---

## 4. Suggestions for the 80/20 local/frontier setup

### A. Measure the right thing first

The bake-off harness already grades with hidden tests, so most of this exists.

1. **Add a skill on/off mode to `pi_bench`.** Run the same task with no skill vs one named skill, 3 runs each, graded by the hidden tests. Pairings: tdd-loop on `hard_py_jobs`, php-feature-slice on `hard_php_booking`, and so on. If a skill doesn't beat no-skill on a local model, it isn't earning its keep there.
2. **Fix L3 before trusting it:**
   - Tell the model under test it has no tools.
   - Count empty replies and HTTP errors as errors, not 0.0.
   - Accept "look first, then plan" as a valid reply, or switch to multi-turn with fake tool results.
   - Add a no-skill control and report the difference.
3. **Make routing realistic:**
   - Reword prompts in plain user language, not the description's vocabulary.
   - Give the model a full tool set.
   - Add skills that are close but wrong.

### B. Shrink and sharpen

- **Cut:** session-context, pr-feedback-writer, technical-debt-assessor. Fold qraspi-graduate into qraspi-implement.
- **Merge:** each per-language family into one skill with per-language references. That removes about 2,000 lines that load whenever those skills fire, and 12+ near-identical descriptions from the routing list.
- **Everywhere:**
  - Remove epigraphs, Integration tables and philosophy paragraphs.
  - Make state blocks optional, or a 3–5 line checklist.
  - Add "if grounded-code-mcp is unavailable, continue and say so".
  - Replace the context-% rules with "at the end of each slice".
- **Move deterministic steps into scripts** (tool detection, dependency metrics, validation gates), so a local model runs them instead of re-deriving them.
- **Fix the factual and command bugs above before further evals.** Otherwise the evals measure bad advice.

### C. Which model runs what

This split is a judgement, not a test result; confirm it with A1.

- **Local:** bounded skills with exact commands. Examples: the scaffolders, migration managers, the capture trio, jira-comment-writer, fitness-functions.
- **Frontier or Ollama Cloud:** oss-vetting, security-review-federal, dotnet-sql-react-app-scaffold, the QRSPI/QRASPI Spec/Architecture/Plan phases, task-decomposition.
- **QRSPI/QRASPI Implement:** on a local model, drive it one slice at a time.
- **Rewrite** `pi/SKILLS-local.md` from the A1 results. Today's Green/Yellow/Red labels are opinion.
- **Skills that must always fire** (tdd-loop and others): put a one-line pointer in AGENTS.md. Vercel's results show context that is always loaded beats on-demand skills for knowledge every task needs.

### Suggested order

1. Fix L3: tell the model it has no tools, count empty replies and errors as errors, and add a no-skill control.
2. Fix the confirmed broken skills (QRSPI gate, php grep, `npm run dev`, Swashbuckle, `2to3`).
3. Run A1 on 5–6 high-use skills.
4. Cut, merge and trim based on what A1 shows.
5. Re-run routing and L3, then run the frontier comparison (kimi-k3.1-pro or deepseek-v4-pro on Ollama Cloud).

---

## Limits of this analysis

- **Spot-checked:** about a dozen skills were read fully and 6 subagent claims confirmed. The other findings are reported but unchecked, especially the FIPS, DOE 205.1C, CISA 2026 and Upgrade Assistant claims.
- **Under-counted:** errors inside `references/` files, which were skimmed rather than read.
- **Unverified:** whether skills were ever actually loaded during the 2026-11-10 bake-off's guarded runs; no event logs were kept.
- **Not reviewed:** the prompt-injection dataset and the L4 scorecard.
