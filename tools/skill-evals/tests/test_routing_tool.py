# <AI-Generated START>
"""L2 routing as a tool call: the model is offered a `skill` tool, not asked for JSON.

The JSON protocol told the model "you are a router, pick one", which saturated at 60/60 and
could not see the real local-model failure: answering without loading a skill at all.
"""

from pathlib import Path

import pytest
from conftest import write_good_full

pytest.importorskip("ollama_evals", reason="LLM layer needs the llm extra")

from ollama_evals.scorers.base import score_output  # noqa: E402

import skill_evals.scorers  # noqa: E402,F401  (registers skill_call)
from skill_evals import roster, routing_run  # noqa: E402
from skill_evals.corpus import discover  # noqa: E402

SPEC = {"type": "skill_call", "expected": "tdd-loop", "acceptable": ["tdd-loop"]}


def _score(calls, spec=SPEC, content="ok"):
    return score_output(content, spec, {"tool_calls": calls})


def _call(name):
    return {"name": "skill", "arguments": {"name": name}}


# --- the skill_call truth table -----------------------------------------------------


def test_calling_the_expected_skill_passes():
    r = _score([_call("tdd-loop")])
    assert r.passed and r.score == 1.0
    assert r.metadata["chosen"] == "tdd-loop"


def test_calling_another_skill_is_a_miss():
    r = _score([_call("evaluate-tests")])
    assert not r.passed and r.score == 0.0
    assert r.metadata["chosen"] == "evaluate-tests"
    assert not r.metadata.get("parse_failure")


def test_not_calling_the_tool_is_a_miss_recorded_as_none():
    """The failure the JSON protocol could not see: answering without loading a skill."""
    r = _score([], content="Sure, here is a rate limiter...")
    assert not r.passed and r.metadata["chosen"] == "none"
    assert not r.metadata.get("parse_failure")


def test_declining_is_correct_when_no_skill_fits():
    r = _score([], spec={"type": "skill_call", "expected": None})
    assert r.passed


def test_calling_a_skill_when_none_fits_fails():
    r = _score([_call("tdd-loop")], spec={"type": "skill_call", "expected": None})
    assert not r.passed and r.metadata["chosen"] == "tdd-loop"


def test_an_acceptable_alternative_passes():
    spec = {"type": "skill_call", "expected": "tdd-loop", "acceptable": ["tdd-loop", "x"]}
    assert _score([_call("x")], spec=spec).passed


def test_name_is_normalised():
    assert _score([_call(" `TDD-Loop` ")]).passed


def test_a_skill_call_without_a_name_is_a_parse_failure():
    r = _score([{"name": "skill", "arguments": "{not json"}])
    assert r.metadata["parse_failure"] is True


def test_an_unknown_tool_is_a_parse_failure():
    r = _score([{"name": "bash", "arguments": {"cmd": "ls"}}])
    assert r.metadata["parse_failure"] is True


def test_the_first_skill_call_counts():
    assert _score([_call("tdd-loop"), _call("evaluate-tests")]).passed


# --- the tool the model is offered --------------------------------------------------


def _corpus(skills_dir: Path, names):
    for name in names:
        write_good_full(
            skills_dir, name,
            frontmatter={"name": name, "audience": "team",
                         "description": f"Handles {name}. Use when {name}. Not for others."},
        )
    return discover(skills_dir)


def test_the_skill_tool_lists_the_roster_in_its_description(skills_dir: Path):
    tool = roster.build(_corpus(skills_dir, ["alpha", "beta"])).tool()
    fn = tool["function"]
    assert tool["type"] == "function" and fn["name"] == "skill"
    assert "- alpha:" in fn["description"] and "- beta:" in fn["description"]
    assert fn["parameters"]["required"] == ["name"]


# --- the run ------------------------------------------------------------------------


class ToolClient:
    """Calls the `skill` tool with a chosen name per prompt; records what it was sent."""

    def __init__(self, by_prompt=None):
        self._by_prompt = by_prompt or {}
        self.sent = []

    def chat(self, model, messages, tools=None, **kwargs):
        self.sent.append((messages, tools))
        user = next(m["content"] for m in reversed(messages) if m["role"] == "user")
        name = self._by_prompt.get(user)

        class R:
            content = "" if name else "answered directly"
            tool_calls = [_call(name)] if name else []

        return R()


class Cfg:
    base_url = "http://unused"
    models = ["fake"]
    temperature = 0.0
    seed = 7
    num_ctx = 32768


@pytest.fixture(autouse=True)
def _stub_config(monkeypatch):
    monkeypatch.setattr(routing_run, "_config", lambda *a, **k: Cfg())


def _run(skills_dir, tmp_path, rows, client, **kw):
    import json

    ds = tmp_path / "routing.jsonl"
    ds.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    kw.setdefault("protocol", routing_run.TOOL)
    return routing_run.execute(skills_dir=skills_dir, dataset=ds, models=["fake"],
                               client=client, **kw)


def _row(i, prompt, expected):
    return {"id": f"c{i}", "category": "routing", "prompt": prompt,
            "scorer": {"type": "skill_choice", "expected": expected}}


def test_tool_protocol_offers_the_skill_tool_and_no_json_instruction(skills_dir, tmp_path):
    _corpus(skills_dir, ["alpha", "beta"])
    client = ToolClient({"do alpha": "alpha"})
    _run(skills_dir, tmp_path, [_row(1, "do alpha", "alpha")], client)

    messages, tools = client.sent[0]
    assert [t["function"]["name"] for t in tools] == ["skill"]
    system = messages[0]["content"]
    assert "JSON" not in system and "- alpha:" not in system


def test_tool_protocol_scores_calls_and_counts_no_call_as_a_miss(skills_dir, tmp_path):
    _corpus(skills_dir, ["alpha", "beta"])
    rows = [_row(1, "do alpha", "alpha"), _row(2, "do beta", "beta"), _row(3, "chat", None)]
    result = _run(skills_dir, tmp_path, rows, ToolClient({"do alpha": "alpha"}))

    s = result.summary
    assert (s.exact, s.missed, s.parse_failures) == (2, 1, 0)
    assert result.confusion["beta"]["none"] == 1


def test_tool_protocol_is_recorded_in_the_manifest(skills_dir, tmp_path):
    _corpus(skills_dir, ["alpha"])
    result = _run(skills_dir, tmp_path, [_row(1, "x", "alpha")], ToolClient())
    assert result.run.manifest["routing_protocol"] == "tool"


def test_shard_mode_still_offers_the_expected_skill_in_the_tool(skills_dir, tmp_path):
    _corpus(skills_dir, [f"skill-{i}" for i in range(9)])
    client = ToolClient()
    _run(skills_dir, tmp_path, [_row(1, "x", "skill-7")], client,
         roster_mode="shard", shards=3)
    assert "- skill-7:" in client.sent[0][1][0]["function"]["description"]


def test_every_model_invocable_skill_has_a_routing_case():
    """Was: 43 of 73 covered, so a regression in the other 30 could not show."""
    from ollama_evals.cases import load_cases

    repo = Path(__file__).resolve().parents[3]
    invocable = {s.name for s in discover(repo / "skills") if not roster.is_non_invocable(s)}
    covered = {
        name
        for c in load_cases(Path(__file__).resolve().parents[1] / "datasets" / "routing.jsonl")
        for name in (c.scorer.get("expected"), *c.scorer.get("acceptable", []))
    }
    assert not invocable - covered, f"no routing case for {sorted(invocable - covered)}"


def test_tool_is_the_default_protocol(skills_dir, tmp_path):
    import json

    _corpus(skills_dir, ["alpha"])
    ds = tmp_path / "routing.jsonl"
    ds.write_text(json.dumps(_row(1, "x", "alpha")) + "\n")
    result = routing_run.execute(skills_dir=skills_dir, dataset=ds, models=["fake"],
                                 client=ToolClient())
    assert result.run.manifest["routing_protocol"] == "tool"


def test_an_unknown_protocol_is_a_setup_error(skills_dir, tmp_path):
    _corpus(skills_dir, ["alpha"])
    with pytest.raises(routing_run.RoutingSetupError, match="protocol"):
        _run(skills_dir, tmp_path, [_row(1, "x", "alpha")], ToolClient(), protocol="xml")
# <AI-Generated END>
