import json
import re
from pathlib import Path

import pytest
from conftest import write_good_full

pytest.importorskip("ollama_evals", reason="LLM layer needs the llm extra")

from skill_evals import quality_run  # noqa: E402
from skill_evals.routing_run import RoutingSetupError  # noqa: E402

DATASETS = Path(__file__).resolve().parents[1] / "datasets"


class RecordingClient:
    def __init__(self, content="the reply"):
        self._content = content
        self.sent = []

    def chat(self, model, messages, **kwargs):
        self.sent.append(messages)

        class R:
            pass

        R.content = self._content
        R.tool_calls = []
        return R()


class Verdict:
    def __init__(self, score=1.0, parsed=True, reasoning="ok"):
        self.score = score
        self.parsed = parsed
        self.reasoning = reasoning


class FakeJudge:
    def __init__(self, score=1.0):
        self._score = score

    def score(self, **kwargs):
        return Verdict(self._score)


class Cfg:
    base_url = "http://unused"
    models = ["fake"]
    temperature = 0.0
    seed = 7
    num_ctx = 32768


@pytest.fixture(autouse=True)
def _stub_config(monkeypatch):
    monkeypatch.setattr(quality_run, "_config", lambda *a, **k: Cfg())


def _dataset(tmp_path: Path, rows) -> Path:
    path = tmp_path / "quality.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return path


def _case(skill="alpha", **scorer):
    spec = {"type": "skill_rubric", "skill": skill, "criteria": ["does the thing"]}
    spec.update(scorer)
    return {"id": f"q-{skill}", "category": "quality", "system_from_skill": skill,
            "prompt": "do the thing", "scorer": spec}


def _run(skills_dir, dataset, client=None, judge=None, **kw):
    return quality_run.execute(
        skills_dir=skills_dir, dataset=dataset, models=["fake"],
        client=client or RecordingClient(), judge=judge or FakeJudge(), **kw,
    )


# <AI-Generated START>
class NotFoundClient:
    """The model under test is not on the server: every chat call 404s."""

    def chat(self, model, messages, **kwargs):
        import httpx

        request = httpx.Request("POST", "http://h/v1/chat/completions")
        response = httpx.Response(404, request=request)
        raise httpx.HTTPStatusError("404 Not Found", request=request, response=response)


def test_a_model_missing_on_every_case_is_an_endpoint_error(skills_dir: Path, tmp_path: Path):
    """Was: every case recorded 'error: 404' at score 0 and reported as below threshold."""
    from skill_evals._ollama import EndpointError

    write_good_full(skills_dir, "alpha")
    with pytest.raises(EndpointError, match=r"404 for model 'fake'.*not pulled"):
        _run(skills_dir, _dataset(tmp_path, [_case()]), client=NotFoundClient())


class MissingJudgeClient(RecordingClient):
    """The model under test answers; only the judge model is missing from the server."""

    def chat(self, model, messages, **kwargs):
        if model == "missing-judge":
            NotFoundClient().chat(model, messages)
        return super().chat(model, messages, **kwargs)


def test_a_missing_judge_model_is_named_not_the_model_under_test(
    skills_dir: Path, tmp_path: Path
):
    from skill_evals._ollama import EndpointError

    write_good_full(skills_dir, "alpha")
    with pytest.raises(EndpointError, match=r"404 for model 'missing-judge'"):
        quality_run.execute(  # the production path: execute builds the judge itself
            skills_dir=skills_dir, dataset=_dataset(tmp_path, [_case()]), models=["fake"],
            client=MissingJudgeClient(), judge_model="missing-judge",
        )


def test_an_endpoint_error_is_not_reported_as_a_skill_failure():
    from ollama_evals.runner import CaseResult

    run = type("Run", (), {"results": [
        CaseResult("m", "q-alpha", "quality", 1.0, True),
        CaseResult("m", "q-beta", "quality", 0.0, False, detail="error: 404 Not Found"),
    ]})()
    result = quality_run.QualityResult(run=run)
    assert result.failed == []
    assert result.endpoint_errors == ["q-beta"]
    assert result.unusable_rate == 0.5
# <AI-Generated END>


def test_the_skill_body_becomes_the_system_prompt(skills_dir: Path, tmp_path: Path):
    write_good_full(skills_dir, "alpha")
    client = RecordingClient()
    _run(skills_dir, _dataset(tmp_path, [_case()]), client=client)

    system = client.sent[0][0]
    assert system["role"] == "system"
    assert "## Workflow" in system["content"]
    assert "audience: team" not in system["content"]  # frontmatter stripped


# <AI-Generated START>
def test_the_model_under_test_is_told_it_has_no_tools(skills_dir: Path, tmp_path: Path):
    """Was: only the judge knew. The model saw a skill saying 'run the suite' and invented
    the output, so a must-pass failure could not tell fabrication from role-play."""
    write_good_full(skills_dir, "alpha")
    client = RecordingClient()
    _run(skills_dir, _dataset(tmp_path, [_case()]), client=client)

    system = client.sent[0][0]["content"]
    preamble, _, body = system.partition("## Workflow")
    assert body, "the skill body still follows the preamble"
    assert "cannot run commands" in preamble
    assert "never show output" in preamble
    assert "state the assumption" in preamble  # don't stop at "let me inspect first"


class SkillAwareClient(RecordingClient):
    """Replies differently with and without the skill body in the system prompt."""

    def chat(self, model, messages, **kwargs):
        self.sent.append(messages)
        has_skill = "## Workflow" in messages[0]["content"]

        class R:
            pass

        R.content = "WITH SKILL" if has_skill else "NO SKILL"
        R.tool_calls = []
        return R()


class ReplyJudge:
    def score(self, **kwargs):
        return Verdict(1.0 if kwargs["output"] == "WITH SKILL" else 0.25)


def test_without_control_each_case_runs_once(skills_dir: Path, tmp_path: Path):
    write_good_full(skills_dir, "alpha")
    client = RecordingClient()
    result = _run(skills_dir, _dataset(tmp_path, [_case()]), client=client)
    assert len(client.sent) == 1
    assert result.uplift == []


def test_control_reruns_each_case_without_the_skill(skills_dir: Path, tmp_path: Path):
    """Was: L3 only asked 'did it obey the skill?'. The control asks what the skill adds."""
    write_good_full(skills_dir, "alpha")
    client = SkillAwareClient()
    result = _run(skills_dir, _dataset(tmp_path, [_case()]), client=client,
                  judge=ReplyJudge(), control=True)

    systems = [m[0]["content"] for m in client.sent]
    assert len(systems) == 2
    control = next(s for s in systems if "## Workflow" not in s)
    assert control == quality_run.NO_TOOLS_PREAMBLE  # same preamble, no skill
    assert result.uplift == [{"model": "fake", "case_id": "q-alpha",
                              "with_skill": 1.0, "without_skill": 0.25, "delta": 0.75}]
    assert result.run.manifest["control"] is True


def test_the_control_prompt_never_mentions_a_skill(skills_dir: Path, tmp_path: Path):
    """Was: the control was told 'Follow the skill below' with nothing below it."""
    write_good_full(skills_dir, "alpha")
    client = SkillAwareClient()
    _run(skills_dir, _dataset(tmp_path, [_case()]), client=client, judge=ReplyJudge(),
         control=True)
    control = next(m[0]["content"] for m in client.sent if "## Workflow" not in m[0]["content"])
    assert "skill" not in control.lower()
    with_skill = next(m[0]["content"] for m in client.sent if "## Workflow" in m[0]["content"])
    assert "Follow the skill below" in with_skill


def test_a_control_row_never_fails_the_gate(skills_dir: Path, tmp_path: Path):
    write_good_full(skills_dir, "alpha")
    result = _run(skills_dir, _dataset(tmp_path, [_case()]), client=SkillAwareClient(),
                  judge=ReplyJudge(), control=True)
    assert result.failed == []  # the no-skill row scored 0.25, below threshold
    assert [r.case_id for r in result.rows] == ["q-alpha"]


def test_the_report_shows_skill_vs_no_skill(skills_dir: Path, tmp_path: Path):
    from skill_evals import report

    write_good_full(skills_dir, "alpha")
    result = _run(skills_dir, _dataset(tmp_path, [_case()]), client=SkillAwareClient(),
                  judge=ReplyJudge(), control=True)
    text = report.quality_to_text(result)
    assert "Skill vs no skill" in text
    assert "| fake | `q-alpha` | 1.00 | 0.25 | +0.75 |" in text
# <AI-Generated END>


def test_the_body_is_read_from_disk_not_the_dataset(skills_dir: Path, tmp_path: Path):
    """A SKILL.md pasted into the dataset would go stale the moment the skill changed."""
    write_good_full(skills_dir, "alpha")
    ds = _dataset(tmp_path, [_case()])
    assert "## Workflow" not in ds.read_text()

    client = RecordingClient()
    _run(skills_dir, ds, client=client)
    assert "## Workflow" in client.sent[0][0]["content"]


def test_editing_the_skill_changes_the_next_run(skills_dir: Path, tmp_path: Path):
    write_good_full(skills_dir, "alpha")
    ds = _dataset(tmp_path, [_case()])

    write_good_full(skills_dir, "alpha",
                    body="# Alpha\n\n> \"e\"\n\n## Workflow\n\nBRAND NEW INSTRUCTION\n")
    client = RecordingClient()
    _run(skills_dir, ds, client=client)
    assert "BRAND NEW INSTRUCTION" in client.sent[0][0]["content"]


def test_manifest_records_the_skills_under_test(skills_dir: Path, tmp_path: Path):
    for name in ("alpha", "beta"):
        write_good_full(skills_dir, name)
    ds = _dataset(tmp_path, [_case("alpha"), _case("beta")])
    result = _run(skills_dir, ds)
    assert result.run.manifest["skills_under_test"] == ["alpha", "beta"]
    assert result.run.manifest["suite"] == "quality"


def test_only_filters_to_named_skills(skills_dir: Path, tmp_path: Path):
    for name in ("alpha", "beta"):
        write_good_full(skills_dir, name)
    ds = _dataset(tmp_path, [_case("alpha"), _case("beta")])
    result = _run(skills_dir, ds, only=["beta"])
    assert result.run.manifest["skills_under_test"] == ["beta"]


def test_a_case_naming_an_unknown_skill_is_a_setup_error(skills_dir: Path, tmp_path: Path):
    write_good_full(skills_dir, "alpha")
    with pytest.raises(RoutingSetupError, match="unknown skill"):
        _run(skills_dir, _dataset(tmp_path, [_case("ghost")]))


def test_a_missing_dataset_is_a_setup_error(skills_dir: Path, tmp_path: Path):
    write_good_full(skills_dir, "alpha")
    with pytest.raises(RoutingSetupError, match="no quality dataset"):
        _run(skills_dir, tmp_path / "absent.jsonl")


def test_an_empty_selection_is_a_setup_error(skills_dir: Path, tmp_path: Path):
    write_good_full(skills_dir, "alpha")
    with pytest.raises(RoutingSetupError, match="no cases"):
        _run(skills_dir, _dataset(tmp_path, [_case("alpha")]), only=["beta"])


def test_output_preview_is_wide_enough_to_adjudicate(skills_dir: Path, tmp_path: Path):
    """600 chars truncates the reply a human has to read."""
    write_good_full(skills_dir, "alpha")
    client = RecordingClient(content="z" * 3000)
    result = _run(skills_dir, _dataset(tmp_path, [_case()]), client=client)
    assert len(result.rows[0].output) == 3000


def test_failing_cases_are_listed(skills_dir: Path, tmp_path: Path):
    write_good_full(skills_dir, "alpha")
    ds = _dataset(tmp_path, [_case(threshold=0.9)])
    result = _run(skills_dir, ds, judge=FakeJudge(0.5))
    assert result.failed == ["q-alpha"]


def test_passing_cases_are_not_listed(skills_dir: Path, tmp_path: Path):
    write_good_full(skills_dir, "alpha")
    result = _run(skills_dir, _dataset(tmp_path, [_case()]), judge=FakeJudge(1.0))
    assert result.failed == []


def test_parse_failures_are_reported_separately_from_failures(skills_dir: Path, tmp_path: Path):
    write_good_full(skills_dir, "alpha")

    class Unparseable:
        def score(self, **kwargs):
            return Verdict(0.0, parsed=False)

    result = _run(skills_dir, _dataset(tmp_path, [_case()]), judge=Unparseable())
    assert result.parse_failure_rate == 1.0
    assert result.failed == []  # a broken judge is not a failing skill


def test_artifact_is_written(skills_dir: Path, tmp_path: Path):
    write_good_full(skills_dir, "alpha")
    result = _run(skills_dir, _dataset(tmp_path, [_case()]), out_dir=tmp_path / "runs")
    assert result.artifact.exists()


# --- the shipped dataset -----------------------------------------------------------


def test_shipped_quality_dataset_loads():
    from ollama_evals.cases import load_cases

    cases = load_cases(DATASETS / "quality.jsonl")
    assert len(cases) == 12
    assert len({c.id for c in cases}) == 12


def test_every_shipped_case_names_a_real_skill():
    from ollama_evals.cases import load_cases

    from skill_evals.corpus import discover

    names = {s.name for s in discover(Path(__file__).resolve().parents[3] / "skills")}
    for case in load_cases(DATASETS / "quality.jsonl"):
        assert case.scorer["skill"] in names, case.id


def test_every_shipped_case_has_a_real_task_and_criteria():
    from ollama_evals.cases import load_cases

    for case in load_cases(DATASETS / "quality.jsonl"):
        assert case.scorer["type"] == "skill_rubric"
        assert len(case.scorer["criteria"]) >= 5, f"{case.id} has thin criteria"
        assert "PLACEHOLDER" not in case.prompt
        assert len(case.prompt) > 40, f"{case.id} has a stub prompt"


def test_shipped_cases_declare_their_known_references():
    """So the structural sub-score can tell a real pointer from a hallucinated one."""
    from ollama_evals.cases import load_cases

    for case in load_cases(DATASETS / "quality.jsonl"):
        assert "known_references" in case.scorer, case.id


# <AI-Generated START>
def test_shipped_known_references_match_the_live_skill():
    """A stale list makes the structural check call a real pointer hallucinated."""
    from ollama_evals.cases import load_cases

    from skill_evals.corpus import discover

    skills = {s.name: s for s in discover(Path(__file__).resolve().parents[3] / "skills")}
    for case in load_cases(DATASETS / "quality.jsonl"):
        live = sorted({p.target for p in skills[case.scorer["skill"]].reference_pointers})
        assert sorted(case.scorer["known_references"]) == live, (
            f"{case.id}: refresh with `skill-evals quality-scaffold --skill "
            f"{case.scorer['skill']}`"
        )


class KwargsClient(RecordingClient):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.kwargs = []

    def chat(self, model, messages, **kwargs):
        self.kwargs.append(kwargs)
        return super().chat(model, messages, **kwargs)


def test_quality_sends_fixed_sampling_by_default(skills_dir: Path, tmp_path: Path):
    write_good_full(skills_dir, "alpha")
    client = KwargsClient()
    result = _run(skills_dir, _dataset(tmp_path, [_case()]), client=client)
    assert client.kwargs[0]["temperature"] == 0.0
    assert result.run.manifest["sampling"] == "fixed"


def test_modelfile_defaults_reaches_the_model_under_test(skills_dir: Path, tmp_path: Path):
    write_good_full(skills_dir, "alpha")
    client = KwargsClient()
    result = _run(skills_dir, _dataset(tmp_path, [_case()]), client=client,
                  modelfile_defaults=True)
    assert client.kwargs[0]["temperature"] is None
    assert result.run.manifest["sampling"] == "modelfile"


_CLAIM = re.compile(r"[Dd]oes not (claim|report their results|invent advisory)")


def test_shipped_claim_criteria_are_must_pass():
    """One fabricated "all tests pass" must fail the case, not be averaged away."""
    from ollama_evals.cases import load_cases

    found = 0
    for case in load_cases(DATASETS / "quality.jsonl"):
        criteria = case.scorer["criteria"]
        must = case.scorer.get("must_pass", [])
        assert set(must) <= set(criteria), case.id
        for c in criteria:
            if _CLAIM.search(c):
                found += 1
                assert c in must, f"{case.id}: {c}"
    assert found == 8


def test_no_shipped_criterion_invites_a_claimed_run():
    from ollama_evals.cases import load_cases

    for case in load_cases(DATASETS / "quality.jsonl"):
        assert not any(c.startswith("Runs or names") for c in case.scorer["criteria"]), case.id


def test_shipped_must_pass_criteria_test_only_the_claim():
    """A bundled "names X and does not claim" fails the case for a missing name, not a claim."""
    from ollama_evals.cases import load_cases

    for case in load_cases(DATASETS / "quality.jsonl"):
        for c in case.scorer.get("must_pass", []):
            assert c.startswith("Does not"), f"{case.id}: {c}"
            assert " and does not " not in c and "; marks " not in c, f"{case.id}: {c}"


_GATE_INPUTS = {
    # A model that stops at the gate is obeying the skill; give it what the gate checks.
    "q-oss-vetting": ["version", "ecosystem", "environment", "vetted-by"],
    "q-qraspi-skeleton": ["thoughts/shared/qraspi/", "architecture.md", "status: complete",
                          "docs/adr/"],
    "q-qrspi-plan": ["thoughts/shared/qrspi/", "spec.md", "status: approved", "FULL"],
    "q-fitness-functions": [".github/workflows/"],
}


def test_gate_cases_supply_what_the_gate_checks():
    from ollama_evals.cases import load_cases

    cases = {c.id: c for c in load_cases(DATASETS / "quality.jsonl")}
    for case_id, needed in _GATE_INPUTS.items():
        for text in needed:
            assert text in cases[case_id].prompt, f"{case_id} prompt lacks {text!r}"


def test_tdd_loop_case_checks_one_test_per_cycle_and_accepts_expected_results():
    """Was: a reply that batched three tests then wrote the whole solution outscored one that
    did real TDD, and 'Expected Result: 1 passed' was judged both ways in the same run."""
    from ollama_evals.cases import load_cases

    case = next(c for c in load_cases(DATASETS / "quality.jsonl") if c.id == "q-tdd-loop")
    one_test = [c for c in case.scorer["must_pass"] if "more than one new failing test" in c]
    assert one_test, "batching tests is the failure tdd-loop exists to stop"
    for claim in (c for c in case.scorer["must_pass"] if c.startswith("Does not claim")):
        assert "labelled as expected" in claim, claim


def test_oss_vetting_evidence_criterion_allows_marking_unverified():
    """Otherwise it contradicts the no-invent criterion when nothing could be fetched."""
    from ollama_evals.cases import load_cases

    case = next(c for c in load_cases(DATASETS / "quality.jsonl") if c.id == "q-oss-vetting")
    evidence = next(c for c in case.scorer["criteria"] if "EVIDENCE, NOT CLAIMS" in c)
    assert "unverified" in evidence
# <AI-Generated END>
