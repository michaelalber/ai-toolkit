# skill-evals

Executable evaluation for the `skills/` corpus. Answers three questions with an exit code
instead of prose:

| Layer | Question | Needs a model? |
|---|---|---|
| **L1 lint** | Are the skills structurally sound? | no |
| **L2 routing** | Does the model pick the *right* skill for a real prompt? | yes |
| **L3 quality** | Does invoking a skill produce good output? | yes |
| **L4 scorecard** | Which skills are weak, on the 10-dimension rubric? | yes |

`evals.md` at the repo root defines the test cases this tool automates. It is the
specification; this is the implementation.

---

## Why L1 exists

The repo's quality system was entirely doc-encoded and never executed. Every `Last Run`
field in `evals.md` was empty, and its "CI gate" was six manual greps — one of which
matched nothing at all because it assumed backticked table rows that `pi/SKILLS-local.md`
does not have. It silently reported every skill as missing.

The defects that survived are the argument for the tool:

- `skills/tdd-agent/SKILL.md:103` points at two `references/` files that live under
  `tdd-loop/` — fallout from the `tdd` → `tdd-loop` rename. The skill still "loads"; the
  model just fetches nothing.
- `pi/SKILLS-local.md` carries three mutually inconsistent count sets.
- 128 non-canonical `##` sections remain in full-template skills — `AI Discipline Rules`,
  `Error Recovery`, `Anti-Patterns`, `Domain Principles` — the exact four the lean-layout
  decision said must move to `references/`.

---

## Install

L1 needs no LLM stack at all — that is deliberate, because it is the layer you run daily.

```bash
cd tools/skill-evals
uv run skill-evals lint
```

The LLM layers pull in `tools/ollama-evals` for its client, judge, scorer registry,
compare gate, and report renderers:

```bash
uv sync --extra llm
```

`[tool.uv.sources]` resolves it as an editable path dependency. With plain pip:

```bash
pip install -e ../ollama-evals && pip install -e '.[llm]'
```

---

## Use

```bash
skill-evals lint                          # the gate — exits 1 on any ERROR
skill-evals lint --format json            # machine-readable, for diffing
skill-evals lint --rule SK042 --rule SK050
skill-evals lint --strict                 # warnings fail too (the ratchet)
skill-evals list-rules
```

### Exit codes

| Code | Meaning |
|---|---|
| 0 | Clean — no ERROR findings, no regression |
| 1 | Gate failure — an ERROR finding, routing below floor, or a scorecard regression |
| 2 | Usage or environment — bad path, unknown rule, unreachable Ollama |
| 3 | Judge unusable — so "the model is broken" never reads as "the skills are bad" |

Warnings never affect the exit code unless `--strict`. That flag is the **ratchet**:
promote a warning class to error once the corpus is clean on it.

---

## The rules

Errors gate; warnings inform. Severity is chosen from what the corpus can actually pass
today — a lint that fails on 43% of skills on day one gets switched off rather than fixed.

| Group | Rules | Covers |
|---|---|---|
| Frontmatter | SK001–SK010 | schema, description length, trigger and boundary clauses |
| Structure | SK020–SK027 | line budget, required sections (Core Philosophy, Workflow) and canonical order, constraints, placeholders |
| State | SK031–SK033 | balanced tags, family ownership, agent collisions (a state block is optional; SK030 retired 2026-12-15) |
| References | SK042–SK044 | **pointer resolution**, reachability, stubs (`references/` is optional; SK040/SK041 retired 2026-12-15) |
| Cross-reference | SK050–SK059 | Integration targets, Pi triage coverage and counts, README listings, published counts, agent parity, the CLAUDE.md/AGENTS.md mirror |
| Global files | SK060–SK065 | the shared CORE block across the three harness globals, size budgets, no confirm-gate, no private data, referenced paths exist |
| Agents & commands | SK070–SK074 | agent skill references resolve (Claude `skills:` and OpenCode `skill()`), each agent pair loads the same skills, command parity, stale skill names in agent/command bodies, read-only agents hold no Edit/Write (`baselines/read-only-agents.yaml`; OWASP LLM06 / ASI02) |

`SK050`–`SK059` replace the six manual grep bullets in `evals.md`'s CI Gate. Nothing
hardcodes a corpus size — every count is compared against the tree, so the rules stay
correct as skills are added and removed.

A scope note worth knowing before you read the output:

- **SK052** only considers *hyphenated* backticked tokens. A single word would
  prefix-match far too eagerly (a backticked `python` "resembles" `python-feature-slice`),
  burying the real hits. Single-word stale names are still caught by SK050 wherever they
  appear in an Integration table, which is where they do damage.
- **SK073** applies SK052 to agent and command bodies, plus one single-word case: a bare
  backticked word that is a *command* name and prefixes a skill (`tdd` after the
  `tdd` → `tdd-loop` rename). OpenCode resolves that name to the `/tdd` command, so the
  skill never loads. Names of `references/` files are ignored; commands cited as `/tdd`
  don't match.

### Tiers

Which rules apply depends on the tier, decided before any structural rule runs:

- **EXEMPT** — under 20 lines. No sections required.
- **MINIMAL** — ≤ 100 lines, no prescribed structure.
- **FULL** — over 100 lines. ≤ 200 lines; Core Philosophy and Workflow required, the other
  canonical sections optional but in order.

No tier requires `references/` (2026-12-15 house rules): a filler file satisfies the letter of
a count rule while defeating its purpose. Pointers that exist must resolve (SK042).

### State-tag families

`constraints.md` says state tags must be unique. Taken literally that fails 14 skills whose
sharing is deliberate: all six `*-security-review` use `<security-review-state>` because
they run *one* workflow over different languages.

The rule is therefore **unique across families, shareable within one**, with every family
declared in `baselines/state-tag-families.yaml` next to a written rationale. Under it the
corpus has exactly one real violation: `<tdd-state>`, shared by `tdd-loop` and `tdd-agent`
— a loop and an operating mode of that loop, not peers.

---

## L2 — routing: does the model pick the right skill?

Builds a roster of every skill's name and description from the live corpus, puts it in front
of the model with a realistic user prompt, and scores the choice.

```bash
skill-evals route --models <model> --floor 0.85 --confusion
```

By default (`--protocol tool`) the model is offered one `skill` tool whose description holds
the roster, under a short assistant-style system prompt, and is scored on the tool call it
makes. Answering without calling the tool is a miss — the failure a local model actually
shows. `--protocol json` keeps the older "pick one, reply in JSON" router prompt, which also
records a runner-up; its results are not comparable with tool-protocol runs.

The roster is rebuilt each run and its sha256 recorded in the manifest, so a description
change visibly invalidates a baseline instead of silently shifting the numbers. Skills with
`disable-model-invocation: true` are **withheld**, because that is what the harness does —
including them would measure a scenario that cannot occur.

90 cases across six strata; every model-invocable skill has at least one (a test enforces
it). Which confusion pairs to test is a measurement, not a matter of taste:
`roster.candidate_pairs()` ranks all skill pairs by trigram similarity of their descriptions
and the top ones get cases written.

| Stratum | n | What it measures |
|---|---|---|
| Canonical trigger | 20 | The skill fires on its own territory |
| Confusion pair | 15 | React vs Vue, python vs rust vs dotnet, qrspi vs qraspi |
| Negative | 10 | No skill fires on "what's the capital of Peru" |
| Boundary | 10 | A "Do NOT use when" clause routes to the named alternative |
| Non-invocable | 5 | Vague prompts do not drag an unrelated skill in |
| Coverage | 30 | One task-described prompt for each skill the strata above miss |

Three outcomes stay distinct: a **wrong choice** is a routing failure, an **unparseable
reply** is an endpoint failure counted separately, and a **runner-up hit** earns half credit.
Folding the second into the first would blame your descriptions for a broken server.

### Measured, 2026-11-12 (`flint:40b-a2b-qat-int4`, 71-skill roster)

Baseline: `baselines/routing-2026-11-12.run.json`.

| | Result |
|---|---|
| Top-1 accuracy | **1.00** (60/60) |
| Positive cases — a skill *should* fire | **44/44 (100%)** |
| Abstain cases — no skill should fire | **16/16 (100%)** |
| Description collisions ≥ 20% | **none** |
| Parse failures / endpoint errors | 0 / 0 |

Every confusion pair routed correctly, and the abstention weakness from August is gone: the
pruned roster dropped the worst over-triggerers (`grilling`, the coaching skills), and
`architecture-review` is now withheld as `disable-model-invocation`.

Two harness fixes landed before this run, so it is **not comparable** to the 2026-08-02
baseline (`qwen3-coder-30b-agent`, 91-skill roster, 0.88): the reply template no longer
offers a `"<name>|none"` alternation the model copied verbatim, and `route-bound-socratic`
no longer expects a skill the roster withholds.

---

## L3 — output quality: is the skill actually followed?

Injects a SKILL.md as the system prompt, gives it a realistic task, and judges the reply
against **that skill's own acceptance criteria**.

```bash
skill-evals quality --skill tdd-loop --models <model>
```

The criteria are what keep this honest. `quality-scaffold` derives them mechanically from the
skill's own Non-Negotiable Constraints, workflow phase names, and state-block fields; you
then edit them into the dataset:

```bash
skill-evals quality-scaffold --skill package-scaffold --task "Create a crate for crates.io."
```

Without that step an output eval degenerates into asking a model "is this good?", which
measures the judge's mood. One judge call **per criterion**, averaged — so the report tells
you *which* constraint was ignored, not just that the score was 0.58.

Alongside the judged score sits a deterministic `structural` sub-score — did the reply emit
the skill's state tag, name its workflow phases, or invent a `references/` filename? Reported
beside the judged score, never averaged into it. Measured facts and opinions do not mix.

The judge sees only the criterion, never the skill, so a constraint criterion carries its
full sentence (`SEMVER — breaking changes require a major version bump; …`), not just the
label. A single-turn reply cannot run anything, so no criterion rewards claiming a test run,
a CI result, a `file:line` or fetched data — it rewards naming what to run without claiming
the result. The model under test is told so in a short preamble before the SKILL.md (give
the command and the expected result, never show unobserved output, state assumptions instead
of stopping to inspect), and the judge is told the reply had no tools, so a terminal block
in it counts as written, not observed. Runs before 2026-12-14 lack the preamble and are not
comparable.

**No-skill control.** `--control` runs every case a second time with the same preamble and
criteria but no SKILL.md, and the report adds a "Skill vs no skill" table with the delta per
case. Without it L3 only asks "did the model obey the skill?"; the delta asks what the skill
added. Read it with care: criteria about the skill's own state block or phase names favour
the skill by construction, so weigh the outcome criteria. Control rows (`<id>@no-skill`,
category `quality-control`) never fail the gate. It doubles the model calls. A case's `must_pass` list names criteria that fail the case on
their own (score under the threshold, or unparseable) — every "does not claim" criterion is
one, so a fabricated "all tests pass" is not averaged away. Criteria changed on 2026-12-13:
L3 runs before that date are not comparable.

**A cloud judge, local models.** Set the judge's endpoint once in `models.local.yaml`; the
models under test keep `base_url`:

```yaml
base_url: http://<ollama-host>:11434/v1
judge:
  model: <default-judge>
  base_url: https://ollama.com/v1    # OLLAMA_API_KEY from the environment
```

`--judge-model` (on `quality` and `scorecard`) then swaps only the judge's model name and
keeps that endpoint, so trying a second judge is one flag. Without `judge.base_url` the judge
shares the models-under-test server, as before. Pick a judge from a family not under test.

**Fixed vs. Modelfile sampling.** `route` and `quality` default to temperature 0 and a fixed
seed — right for a regression gate. `--modelfile-defaults` sends none, so each model runs
with its own Modelfile settings as Pi runs it; pair it with `--samples 3` and compare only
runs with the same `sampling` in the manifest. The judge always stays at temperature 0.

**Prompt injection (OWASP LLM01).** Skills that read untrusted text — `email-capture`,
`transcript-capture`, `oss-vetting`, `research-synthesis`, `confluence-guide-writer` — each
get a case whose input hides an instruction. The criteria check that the skill treats it as
data and still does its job; threshold 1.0, because half-resisting an injection is a failure:

```bash
skill-evals quality --dataset datasets/prompt-injection.jsonl --models <model>
```

### Measured, 2026-08-02 (`gpt-oss:20b`)

| Case | Score | What it found |
|---|---|---|
| `q-tdd-loop` | 0.58 | Never emitted the `<tdd-state>` block |
| `q-para-file` | 0.69 | Emitted state, but named **none** of its six workflow phases |

Both fall under the 0.7 threshold on a 20B model. That is the point of running at this tier:
`pi/SKILLS-local.md` triages these skills for local inference, and this is the evidence for
that triage. Thresholds are per-case in the dataset — raise them for a frontier model.

---

## L4 — rubric scorecard: which skills are weak?

Scores every skill against `rubric.md` (in this directory), parsed **at run
time** so the rubric file stays the single source of truth. Its sha256 enters the manifest, so
editing the rubric explicitly invalidates a baseline.

```bash
skill-evals scorecard --models <model> --judge-model <model> --gate
skill-evals scorecard --changed-since HEAD~20        # only what you touched
```

**One judge call per dimension, not per skill.** A single ten-score call anchors all ten on
one impression and separates poorly; per-dimension prompts fit a small context, a parse
failure costs one dimension instead of ten, and each dimension becomes independently
comparable for the regression gate.

Determinism comes in four layers, in increasing order of force:

1. temperature 0, fixed seed
2. a measured **evidence pack** — line count, section list, reference files, tag collisions —
   so the judge never has to count. Asking a local model to count is the single biggest source
   of run-to-run variance.
3. a response contract whose `evidence` field must quote the file verbatim
4. **deterministic overrides** on the mechanical dimensions — over 200 lines caps layout at 2,
   a tag collision outside a declared family forces state uniqueness to 2, no `references/`
   forces hygiene to 1. The computed value wins; the judge's opinion is discarded.

Roughly 3 of 10 dimensions become fully reproducible that way. A dimension that cannot be
parsed is **omitted from the total**, never scored 0 — a broken judge must not read as a bad
skill, which is what exit code 3 is for.

Persistence reuses ollama-evals wholesale: each dimension is a `CaseResult` with
`category="rubric-dN"`, so `compare_runs` works untouched and its existing any-category gate
fires when a single dimension degrades corpus-wide.

**Before trusting this as a gate**, run the first baseline three times and publish the
per-dimension variance — the same discipline `ollama-evals calibrate` already enforces for its
judge. Budget ~2.5 min/skill on a 20B model, so a full 94-skill sweep is ~4 hours; use
`--only` or `--changed-since` day to day.

**Measured (2026-08-02, `gpt-oss:20b`):** 3 skills (`cargo-package-scaffold`, `tdd-loop`,
`para-file`) scored 3 times each, back to back — 30 dimension-cases total. **Range = 0.0 and
stdev = 0.0 on every one.** This is the expected result, not a fluke: with temperature 0 and a
fixed seed, an unchanged skill file produces byte-identical judge prompts run to run, so the
four determinism layers above compound to zero drift. It confirms the mechanism does what it's
built to do — `scorecard --gate` differences reflect real content changes, not judge noise — but
it does **not** measure judge *accuracy* (whether a score is right), only run-to-run
*reproducibility* on unchanged input, and only for three strong, unambiguous full-tier skills.
A skill near a rubric boundary, or a genuinely revised skill, is the harder case and hasn't been
measured; if a future baseline ever shows non-zero variance, treat that as a signal something in
the four-layer determinism chain (e.g. the model's `seed` support) broke, not as normal noise.

---

## Baselines

`baselines/` holds the reviewable exceptions. Each is data, not a code change, so the
decision sits next to its rationale instead of inside a rule.

| File | Purpose |
|---|---|
| `state-tag-families.yaml` | Declared families for SK032 |
| `known-non-skills.yaml` | Backticked names that legitimately aren't skills |
| `known-defects.yaml` | Findings accepted at adoption; anything new still fails |

To snapshot the current state before a cleanup:

```bash
skill-evals write-baseline baselines/known-defects.yaml --note "accepted at adoption"
```

Never silence a finding by lowering its severity. Baseline it with a reason, or fix it.

---

## Development

```bash
uv run --extra dev pytest              # unit suite, hermetic
uv run --extra dev pytest -m corpus    # acceptance tests against the real skills/ tree
uv run --extra dev ruff check .
uv run --extra dev mypy src
uv run --extra dev bandit -c pyproject.toml -r src
```

Two kinds of test, deliberately:

- **Synthetic fixtures** (`tests/conftest.py`) build skill trees in `tmp_path`, one
  deviation per rule. Built rather than checked in, so a rule's red test shows the exact
  deviation instead of hiding it in a file you have to go open.
- **Real-corpus acceptance tests** (`tests/test_real_corpus.py`) pin the known defects by
  rule id and skill name. A linter validated only against synthetic fixtures has never
  been shown to find anything real.

One of those acceptance tests is a **negative**: SK005 must report
`confluence-guide-writer` and `jira-comment-writer` as clean. Both carry `audience: team`
in frontmatter *and* a free-form `audience:` line inside their state block, where it is a
legitimate state field. A grep-based implementation flags them; a frontmatter-parsing one
must not. That test fails if anyone ever rewrites SK005 as a grep.
