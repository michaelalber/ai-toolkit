# <AI-Generated START>
"""--judge-model swaps the judge's model name only; it keeps the judge's own endpoint.

Before this, --judge-model built the judge on the models-under-test client, so a cloud judge
(judge.base_url: https://ollama.com/v1) was sent to the local server and 404'd.
"""

from pathlib import Path

import pytest
from conftest import write_good_full

pytest.importorskip("ollama_evals", reason="LLM layer needs the llm extra")

from ollama_evals.config import Config, JudgeConfig  # noqa: E402

from skill_evals import _ollama, quality_run, scorecard_run  # noqa: E402

CLOUD = "https://ollama.com/v1"


class FakeOllamaClient:
    def __init__(self, base_url, **kwargs):
        self.base_url = base_url


@pytest.fixture
def fake_http(monkeypatch):
    import ollama_evals.client

    monkeypatch.setattr(ollama_evals.client, "OllamaClient", FakeOllamaClient)


def _cfg(judge_base_url=None, provider="local"):
    return Config(base_url="http://local:11434/v1",
                  judge=JudgeConfig(provider=provider, model="configured-judge",
                                    base_url=judge_base_url))


def test_judge_model_keeps_the_configured_cloud_endpoint(fake_http):
    local = object()
    judge = _ollama.judge_for(_ollama.require(), _cfg(CLOUD), local, "cloud-judge")
    assert judge._model == "cloud-judge"
    assert judge._client is not local and judge._client.base_url == CLOUD


def test_judge_model_without_a_judge_endpoint_shares_the_local_client(fake_http):
    local = object()
    judge = _ollama.judge_for(_ollama.require(), _cfg(None), local, "other-judge")
    assert judge._model == "other-judge" and judge._client is local


def test_no_judge_model_uses_the_config_as_is(fake_http):
    judge = _ollama.judge_for(_ollama.require(), _cfg(CLOUD), object(), None)
    assert judge._model == "configured-judge" and judge._client.base_url == CLOUD


def test_judge_model_still_means_the_rubric_judge_when_config_says_remote(fake_http):
    # Unchanged behaviour: --judge-model has always selected the local rubric judge.
    judging = _ollama.require()["judging"]
    judge = _ollama.judge_for(_ollama.require(), _cfg(None, provider="remote"), object(), "j")
    assert isinstance(judge, judging.RubricJudge)


# --- both commands that take --judge-model go through the helper -------------------------


def _spy(monkeypatch, module):
    seen = {}

    def fake_judge_for(mods, cfg, client, judge_model):
        seen["judge_model"] = judge_model

        class J:
            def score(self, **kwargs):
                return mods["judging"].Verdict(1.0)

        return J()

    monkeypatch.setattr(module, "judge_for", fake_judge_for)
    return seen


def test_quality_routes_judge_model_through_the_helper(monkeypatch, skills_dir: Path,
                                                       tmp_path: Path):
    import json

    monkeypatch.setattr(quality_run, "_config", lambda *a, **k: _cfg(CLOUD))
    seen = _spy(monkeypatch, quality_run)
    write_good_full(skills_dir, "alpha")
    ds = tmp_path / "q.jsonl"
    ds.write_text(json.dumps({"id": "q-alpha", "category": "quality",
                              "system_from_skill": "alpha", "prompt": "do the thing",
                              "scorer": {"type": "skill_rubric", "skill": "alpha",
                                         "criteria": ["does it"]}}) + "\n")

    class Client:
        def chat(self, model, messages, **kwargs):
            class R:
                content, tool_calls = "reply", []
            return R()

    quality_run.execute(skills_dir=skills_dir, dataset=ds, models=["m"], client=Client(),
                        judge_model="cloud-judge")
    assert seen["judge_model"] == "cloud-judge"


def test_scorecard_routes_judge_model_through_the_helper(monkeypatch, skills_dir: Path):
    monkeypatch.setattr(scorecard_run, "_config", lambda *a, **k: _cfg(CLOUD))
    seen = _spy(monkeypatch, scorecard_run)
    monkeypatch.setattr(scorecard_run.scorecard_mod, "load_rubric", lambda root: "rubric")
    class JudgeBuilt(Exception):
        """Stop once the judge exists: scoring is not under test here."""

    def stop(*a, **k):
        raise JudgeBuilt

    monkeypatch.setattr(scorecard_run.scorecard_mod, "score_skill", stop)
    write_good_full(skills_dir, "alpha")
    with pytest.raises(JudgeBuilt):
        scorecard_run.execute(skills_dir=skills_dir, repo_root=skills_dir.parent,
                              models=["m"], client=object(), judge_model="cloud-judge")
    assert seen["judge_model"] == "cloud-judge"
# <AI-Generated END>
