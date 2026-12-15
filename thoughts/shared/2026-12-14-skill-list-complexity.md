# Skill list complexity: is the roster too big?

**Date:** 2026-12-14 · **Scope:** read-only review; nothing changed. · **Follows:**
`2026-12-14-skills-value-analysis.md` and the uncommitted session-5 family merge (80 → 66 skills).

**Question:** Is the skills list too complex? It has two jobs: a tool the owner uses every day, and
a professional portfolio item.

---

## Bottom line

Yes. The list is still about 1.5× larger than it needs to be. Almost all of the excess comes from
one pattern: a **language × job grid**, with one skill per language for each job. Session 5
collapsed three rows of that grid (security, architecture, modernization). Five rows remain.
Collapsing them, plus the cuts already proposed, brings 66 skills down to about 41.

Do it on evidence: first confirm that the session-5 merge still routes well (L2), then repeat the
same pattern.

---

## 1. What the sources say

### Knowledge base (grounded-code-mcp)

| Source | Point |
|---|---|
| Chip Huyen, *AI Engineering*, "Tool selection" (`edge-ai/ai-engineering-chip-huyen.md`) | "The more tools there are, the harder it is to efficiently use them." Every description takes context. Test each one by removing it: "If a tool can be removed without a performance drop, remove it." |
| Agent tool-use evals (`edge-ai/ai-evals-agent-tool-use.md`) | Wrong-tool selection: the agent "selects a semantically similar but functionally different tool. Common when tool descriptions overlap." The fix is sharper descriptions. |
| Beck, *XP Explained*, Simplicity (`internal/Extreme-programming-explained-embrace-change.md`) | A design should suit its audience, communicate, be factored (no duplication) and be minimal: "the fewest elements possible." |
| Laws of UX: Hick's Law, Choice Overload, Chunking (`ui-ux/laws-of-ux.md`, `ui-ux/ux-principles/PATTERNS.md`) | Decision time grows with the number of choices. Top-level navigation should be about 5–7 items, with the rest revealed in stages. |
| Senge, *The Fifth Discipline* (`systems-thinking/The-Fifth-Discipline.md`) | Many parts create "detail complexity." "Fighting complexity with complexity" (adding more detail) is the classic mistake. |

### Matt Pocock

| Source | Point |
|---|---|
| `mattpocock/skills` README | **27 skills.** 16 are user-invoked: reachable only when typed, with a one-line description for the human. 11 are model-invoked. "A user-invoked skill may invoke model-invoked skills, but never another user-invoked one." Skills are "small, easy to adapt, and composable." He rejects process frameworks (GSD, BMAD, Spec-Kit) because they "take away your control and make bugs in the process hard to resolve." |
| `writing-for-agents/SKILL.md` | A description is a context pointer: "Every word of an always-loaded pointer costs on every turn." Use "one trigger per branch" and "prompt the positive." Warns against sprawl: "Shorter documents are easier to keep relevant." Split a skill only when "the cut earns it." |
| `writing-for-agents/SKILL-MECHANICS.md` | `disable-model-invocation: true` makes a skill user-only. When user-invoked skills multiply past what you can remember, add one router skill that names them. Reference material shared by several skills belongs in a plain file outside the skill system. |
| aihero.dev, "5 Agent Skills I Use Every Day" | "Skills don't have to be long to be impactful." |
| aihero.dev, "A Complete Guide To AGENTS.md" | AGENTS.md should be "as small as possible": only what every task needs. Everything else goes in skills. |

### How this fits with the earlier analysis

`2026-12-14-skills-value-analysis.md` §2 already cites SkillsBench (2–3 skills per task work best;
"comprehensive" skills do worse than none) and IFScale (instruction-following falls as instructions
grow). The sources above agree with it: fewer, sharper, mostly user-invoked skills.

---

## 2. Where the toolkit stands

| Metric | ai-toolkit (after session 5) | Pocock |
|---|---|---|
| Skills | 66 (plus 43 agents per runtime and 22 commands) | 27, no agents |
| User-only skills (`disable-model-invocation`) | 7 | 16 |
| Description text loaded every session | ~25k chars (~6k tokens) | small |
| Total SKILL.md lines | 7,661 | — |
| Longest SKILL.md | `spec-coach`, 185 lines | — |

### The remaining language × job grid

| Family | Skills now | After a session-5 style merge |
|---|---|---|
| Feature slice: `dotnet-vertical-slice`, `python-`, `php-`, `rust-`, `react-`, `vue-feature-slice` | 6 | `feature-slice` |
| API scaffolders: `minimal-api-`, `dotnet-controller-api-`, `fastapi-`, `php-api-`, `axum-scaffolder` | 5 | `api-scaffolder` |
| Migration managers: `ef-`, `alembic-`, `php-`, `sqlx-migration-manager` | 4 | `migration-manager` |
| Package scaffolds: `nuget-`, `pypi-`, `php-`, `cargo-package-scaffold` | 4 | `package-scaffold` |
| Frontend scaffolders: `react-`/`vue-app-scaffolder`, `react-`/`vue-component-scaffolder` | 4 | `frontend-scaffolder` |
| **Total** | **23** | **5** (saves 18) |

The pattern would be the same as session 5: DETECT picks the stack and loads `references/<lang>.md`.

**Merge with care:** `dotnet-controller-api-scaffolder` conforms to an existing codebase, while
`minimal-api-scaffolder` starts greenfield. Their DETECT step must keep that difference.
`dotnet-vertical-slice` drives the `/new-feature` command, so that command must point at the merged
skill.

### Cuts and folds already proposed (value analysis §3, NOTES.md)

| Skill | Action |
|---|---|
| `session-context` | Cut. It duplicates `/context-prime` and is the top false fire in routing. |
| `pr-feedback-writer` | Cut |
| `technical-debt-assessor` | Cut |
| `pattern-tradeoff-analyzer` | Fold into `architecture-review` |
| `qraspi-graduate` | Fold into `qraspi-implement` CLOSEOUT |
| `secure-by-design` | Fold into `owasp-security-review` as a per-PR mode |
| `architecture-journal` | Fold its ADR format into `qraspi-architecture`'s MADR template |

That saves 7 more. **66 − 18 − 7 ≈ 41 skills.** The agent count would shrink the same way.

---

## 3. Recommendations

1. **Measure before merging more.** Run L2 on one model against the session-5 merge. Compare the
   merged-skill rows with `baselines/routing-2026-12-13.run.json`.
   - If routing holds, repeat the merge for the five families above, one change per family.
   - If routing drops, keep the grid and sharpen the descriptions instead.
2. **Make workflow phase skills user-only.** The 12 QRSPI/QRASPI phase skills already have
   commands. Marking them `disable-model-invocation: true` takes them out of the always-loaded
   routing list, which follows Pocock's user-invoked/model-invoked split.
   `# VERIFY:` that an agent's `skills:` frontmatter still preloads a user-only skill in Claude Code
   and OpenCode.
3. **Rewrite descriptions as pointers.** One trigger, positive phrasing, no "Do NOT use"
   paragraphs. Aim to halve the ~25k characters.
   - This conflicts with the current Description Format rule in `CLAUDE.md`/`AGENTS.md` ("Include
     'Do NOT use when…'"). Changing that rule is a decision for the owner, recorded in Persistent
     Decisions.
4. **Group the README into about 5–7 top-level suites,** with languages one level down: Workflow
   (QRSPI/QRASPI, TDD), Review, Scaffold, Data, Docs & Capture, Federal. That is Hick's Law applied
   to the human reader.
5. **For the portfolio, lead with evidence, not count.**
   - About 40 curated skills shows judgement; 66 reads as breadth.
   - The rarer thing is `tools/skill-evals`: lint, routing and quality checks with a no-skill
     control. Put it, and one measured result, near the top of the README.
   - Example result: with `tdd-loop`, one test per cycle 3/3; without it, 0/3.
   - Publish only results from runs whose setup is safe to make public.
6. **Keep the bug fixes ahead of the evals** (value analysis §3): the QRSPI `approved` gate, the
   php grep, `npm run dev` as VERIFY, Swashbuckle, `2to3`. Merging skills that hold bad advice only
   moves the bad advice.

### Suggested order

1. Commit the session-5 merge (already proposed, waiting on approval).
2. L2 on one model to check the merged descriptions.
3. Fix the confirmed skill bugs.
4. The cuts and folds (7 skills).
5. Family merges, one per change, with an L2 check after each.
6. Descriptions and the user-only flag, then the README regrouping.

---

## Limits

- **Pocock's counts** (27 skills, 16/11 split) come from a subagent reading his README; they were
  not cross-checked against the repo tree.
- **His reason for removing `zoom-out`** was not found. His `write-a-skill` page returned 404;
  `writing-for-agents` is its nearest equivalent.
- **Only two aihero.dev posts were read.**
- **The ~41 target is arithmetic, not a measured optimum.** Measure the actual cost per skill with
  Huyen's remove-and-compare test: the L3 `--control` run, or the planned `pi_bench` skill on/off
  mode (value analysis A1).

## Sources

- https://raw.githubusercontent.com/mattpocock/skills/main/README.md
- https://raw.githubusercontent.com/mattpocock/skills/main/skills/productivity/writing-for-agents/SKILL.md
- https://raw.githubusercontent.com/mattpocock/skills/main/skills/productivity/writing-for-agents/SKILL-MECHANICS.md
- https://www.aihero.dev/5-agent-skills-i-use-every-day
- https://www.aihero.dev/a-complete-guide-to-agents-md
- Knowledge base: `edge-ai/ai-engineering-chip-huyen.md`, `edge-ai/ai-evals-agent-tool-use.md`,
  `internal/Extreme-programming-explained-embrace-change.md`, `ui-ux/laws-of-ux.md`,
  `ui-ux/ux-principles/PATTERNS.md`, `systems-thinking/The-Fifth-Discipline.md`
