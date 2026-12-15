# <AI-Generated START>
"""Executing an output-quality run.

Each case names the skill whose body becomes its system prompt (``system_from_skill``),
resolved here at run time rather than pasted into the dataset — a copied SKILL.md would go
stale the moment the skill was edited, and the eval would then be scoring a fossil.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path

from . import quality as quality_mod
from . import scorers  # noqa: F401 - registers skill_rubric
from ._ollama import (
    EndpointError,
    OllamaEvalsMissing,
    RecordingClient,
    describe_endpoint_error,
    endpoint_errors,
    is_endpoint_error,
    judge_for,
    require,
)
from .corpus import discover
from .routing_run import RoutingSetupError


@dataclass
class QualityResult:
    run: object
    artifact: Path | None = None

    @property
    def rows(self):
        return [r for r in getattr(self.run, "results", []) if r.category == "quality"]

    @property
    def failed(self) -> list[str]:
        """Cases where the skill was followed badly — never a failed request."""
        return sorted(
            r.case_id for r in self.rows
            if not r.passed
            and not (r.metadata or {}).get("parse_failure")
            and not is_endpoint_error(r)
        )

    @property
    def uplift(self) -> list[dict]:
        """Per model and case: score with the skill, without it, and the difference.
        Errored rows on either side are left out — a failed request is not a score."""
        controls = {
            (r.model, r.case_id.removesuffix(CONTROL_SUFFIX)): r
            for r in getattr(self.run, "results", [])
            if r.category == CONTROL_CATEGORY and not is_endpoint_error(r)
        }
        out = []
        for r in self.rows:
            c = controls.get((r.model, r.case_id))
            if c is None or is_endpoint_error(r):
                continue
            out.append({"model": r.model, "case_id": r.case_id, "with_skill": r.score,
                        "without_skill": c.score, "delta": round(r.score - c.score, 4)})
        return out

    @property
    def endpoint_errors(self) -> list[str]:
        return sorted(r.case_id for r in self.rows if is_endpoint_error(r))

    @property
    def parse_failure_rate(self) -> float:
        rows = self.rows
        if not rows:
            return 0.0
        return sum(1 for r in rows if (r.metadata or {}).get("parse_failure")) / len(rows)

    @property
    def unusable_rate(self) -> float:
        """Share of cases the endpoint failed to answer usably, for either reason."""
        rows = self.rows
        if not rows:
            return 0.0
        return self.parse_failure_rate + len(self.endpoint_errors) / len(rows)


# L3 is one reply with no tools. Without this the model reads "run the suite" in the skill
# and role-plays a run, so a must-pass "does not claim output" failure measures the harness.
NO_TOOLS_PREAMBLE = (
    "In this turn you cannot run commands, read files or call tools: answer in this one "
    "reply. Where you would run something, give the exact command and the result you "
    "expect, but never show output you did not observe. Where you would inspect something "
    "you were not given, state the assumption you are making and continue.\n\n"
)
# Only when a skill follows: the control gets the neutral preamble alone.
SKILL_INTRO = "Follow the skill below.\n\n---\n\n"

# The no-skill control: same task, same preamble, same criteria, no SKILL.md. Its own
# category keeps it out of `rows`, so it never fails the gate.
CONTROL_SUFFIX = "@no-skill"
CONTROL_CATEGORY = "quality-control"


def execute(
    *,
    skills_dir: Path,
    dataset: Path,
    only: list[str] | None = None,
    models: list[str] | None = None,
    judge_model: str | None = None,
    samples: int = 1,
    out_dir: Path | None = None,
    config_path: Path | None = None,
    repo_root: Path | None = None,
    client=None,
    judge=None,
    modelfile_defaults: bool = False,
    control: bool = False,
) -> QualityResult:
    try:
        mods = require()
    except OllamaEvalsMissing as exc:
        raise RoutingSetupError(str(exc)) from exc

    if not dataset.is_file():
        raise RoutingSetupError(f"no quality dataset at {dataset}")

    skills = {s.name: s for s in discover(skills_dir)}
    cases = mods["cases"].load_cases(dataset)
    if only:
        wanted = set(only)
        cases = [c for c in cases if _skill_of(c) in wanted]
    if not cases:
        raise RoutingSetupError(f"{dataset} yielded no cases for this selection")

    for case in cases:
        name = _skill_of(case)
        if name not in skills:
            raise RoutingSetupError(f"case {case.id!r} names unknown skill {name!r}")
        # Resolved now, from disk — never a copy pasted into the dataset.
        case.system = NO_TOOLS_PREAMBLE + SKILL_INTRO + quality_mod.system_prompt(skills[name])
    if control:
        cases = cases + [
            replace(c, id=c.id + CONTROL_SUFFIX, category=CONTROL_CATEGORY,
                    system=NO_TOOLS_PREAMBLE)
            for c in cases
        ]

    cfg = _config(mods, config_path)
    model_list = models or list(getattr(cfg, "models", []) or [])
    if not model_list:
        raise RoutingSetupError("no models specified (use --models or set models: in config)")

    client = RecordingClient(client or mods["client"].OllamaClient(cfg.base_url))
    if judge is None:
        judge = judge_for(mods, cfg, client, judge_model)

    try:
        run = mods["runner"].run_suite(
            client, cases, model_list,
            config=cfg, judge=judge, samples=samples, suite="quality",
            output_preview_chars=4000,  # 600 truncates the reply a human must adjudicate
            # Model under test only: RubricJudge always sends its own temperature 0.
            modelfile_defaults=modelfile_defaults,
        )
    except endpoint_errors() as exc:
        raise EndpointError(describe_endpoint_error(exc, cfg.base_url, model_list[0])) from exc
    rows = [r for r in run.results if r.category == "quality"]
    # run_suite swallows per-case exceptions; if nothing was answered, say why instead of
    # reporting every skill as below threshold. The judge shares this client, so the
    # failing model may be the judge — name whichever request actually failed.
    if rows and all(is_endpoint_error(r) for r in rows) and client.first_error:
        raise EndpointError(
            describe_endpoint_error(
                client.first_error, cfg.base_url, client.first_error_model or model_list[0]
            )
        ) from client.first_error

    run.manifest["skills_under_test"] = sorted(
        {_skill_of(c) for c in cases if c.category != CONTROL_CATEGORY}
    )
    run.manifest["control"] = control
    artifact = mods["runner"].save_run(run, out_dir) if out_dir else None
    return QualityResult(run=run, artifact=artifact)


def _skill_of(case) -> str:
    return getattr(case, "system_from_skill", None) or (case.scorer or {}).get("skill") or ""


def _config(mods, config_path: Path | None):
    resolve = mods["config"].resolve_config_path
    load = mods["config"].load_config
    if config_path:
        return load(config_path)
    return load(resolve(Path(__file__).resolve().parents[2]))
# <AI-Generated END>
