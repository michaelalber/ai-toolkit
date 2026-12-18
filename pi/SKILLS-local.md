# Skills on Local Inference (Pi + Ollama) — Triage

Which of the 16 skills in `skills/` to use unattended on a local Ollama model, which to use with
care, and which to drive by hand or send to a cloud model.

**This is a routing guide, not a fork.** The skill format is the same in Claude Code, OpenCode and
Pi. `scripts/install-agents.sh` installs the one `skills/` tree to `~/.agents/skills/`, which Pi
reads; invoke a skill with `/skill:<name>`.

---

## What was measured

| Measure | Result | Source |
|---|---|---|
| **L2 routing** — does the model pick the right skill? 59 prompts × 3 samples, 16-skill roster, `qwen3.8:27b-mlx`, 2026-12-17 | top-1 **0.91** (53/58 scoreable), top-2 **1.00**, mean score 0.955; 1 parse failure | `tools/skill-evals/baselines/routing-2026-12-17.run.json` |
| **A1 skill on/off** — `tdd-loop` on bakeoff `hard_py_jobs`, `flint:40b-a2b-qat-int4`, 3 per side | all 6 pass the hidden tests; skill loaded 3/3, ~30% slower. **Inconclusive**: the task ships its tests, so no run wrote one | `bakeoff/pi_bench.py --skill` |
| **L3 output** (skill vs. no-skill control, judged) | not yet run across the current roster | `tools/skill-evals` `quality` |

Routing works on a local model: every skill is found on its own prompts, and the right skill is
always in the top two. The remaining misses are one sample in three and move between runs: `design`
critique/journal prompts sometimes get no skill (7/9 cases clean), and a "catch me up" prompt
sometimes fires `/context-prime`, which is the right tool anyway.

The tiers below are therefore about **running** a skill on a local model, not finding it. They
are judged from each skill's shape, not yet measured: L3 and A1 runs per skill are the next step.

---

## Legend

| Tier | Meaning | Action |
|------|---------|--------|
| 🟢 **Green** | Bounded, procedural, single pass. The skill carries a checklist the model executes. | Use unattended. |
| 🟡 **Yellow** | Single pass, but leans on judgment or a large input or reference load. Structure holds; content is shallower. | Use, and review the output. |
| 🔴 **Red** | Long multi-phase loop or parallel subagent fan-out. | Drive one step at a time, or use a cloud model. |

**Flags:** 📚 uses `grounded-code-mcp` (says so and continues without it) · 🧩 assumes parallel
subagents (Pi has none) · L2 = routing score on its own prompts (cases).

---

## 🟢 Green (6)

| Skill | L2 | Flags | Why it fits local |
|-------|----|-------|-------------------|
| feature-slice | 100% (9) | 📚 | Feature or endpoint scaffold; procedural once the stack's file is loaded |
| migration-manager | 100% (3) | 📚 | Migration lifecycle with fixed safety gates |
| tdd-loop | 100% (1) | | RED-GREEN-REFACTOR — the guardrail a local model needs most |
| qrspi-questions | 100% (2) | | Bounded: write the unknowns, stop for the human |
| qrspi-skeleton | 100% (1) | | Greenfield walking skeleton; exit gate is a real CI run |
| dotnet-sql-react-app-scaffold | 100% (1) | | Fixed file and CI template sequence |

## 🟡 Yellow (8)

| Skill | L2 | Flags | Local caveat |
|-------|----|-------|--------------|
| design | 93% (9) | 📚 | Grade mode is a checklist; critique, patterns and domain modes need the model to be the expert |
| fitness-functions | 100% (1) | | Multi-file: arch tests plus CI wiring, proven by a deliberate violation |
| evaluate-tests | 100% (1) | | Classifying tests is judgment |
| owasp-security-review | 100% (6) | 📚 | Tools are mechanical; exploitability is judgment; federal mode loads a heavy reference set |
| oss-vetting | 67% (1) | 📚 | Needs a web-fetch tool; framework mapping is shallower locally |
| requirements-capture | 100% (3) | 📚 | A full transcript or thread can fill a 32K window |
| qrspi-spec | 100% (2) | | Design brain-dump and structure outline; greenfield adds ADRs and C4 |
| qrspi-plan | 100% (2) | | Turning a spec into exact file paths and test steps is judgment |

## 🔴 Red (2)

| Skill | L2 | Flags | Why not unattended |
|-------|----|-------|--------------------|
| qrspi-implement | 100% (3) | | Slice-by-slice loop; drive one slice per session — the slice log is the restart point |
| qrspi-research | 100% (2) | 🧩 | Parallel fan-out; on Pi use its SEQUENTIAL FALLBACK (three ordered passes) |

---

## Notes

**Multi-phase work runs on Pi.** QRSPI phases (brownfield and greenfield) are artifact-gated: each
phase reads one markdown artifact and writes the next, so you drive phase to phase where the
Claude Code and OpenCode agents would.

**`grounded-code-mcp` (📚, 5 skills).** Run it locally to keep these grounded offline. Without it
they continue on training data and say so — fine for scaffolding, riskier for security and
migrations, where the grounded standard is the value.

**Context window.** Set `OLLAMA_CONTEXT_LENGTH` on the server (see `pi/global/README.md`). On a 32K
window, watch `requirements-capture` and any skill that loads several long `references/` files.

## Next measurements

1. L3 with `--control` on the current roster, per skill: a skill that does not beat the control
   locally moves down a tier or gets fixed.
2. A fair `tdd-loop` A1: a bakeoff task that ships no tests, scored on hidden tests and on whether
   tests were written before source.
3. Frontier comparison on the same cases: local ≈ frontier → Green; local fails where frontier
   passes → Red.

> Counts: 🟢 6 · 🟡 8 · 🔴 2 = 16. Revisit when skills change or the primary local model changes.
