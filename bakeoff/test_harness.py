# <AI-Generated START>
import io
import json

import harness
import pytest
from harness import HERE, NUM_CTX, auth_headers, build_options, load_task_config, restore_tests


def test_default_options_force_context_and_zero_temperature():
    assert build_options(modelfile_defaults=False) == {"num_ctx": NUM_CTX, "temperature": 0}


def test_modelfile_defaults_sends_no_overrides():
    assert build_options(modelfile_defaults=True) == {}


def _dirs(tmp_path):
    src, work = tmp_path / "src", tmp_path / "work"
    src.mkdir()
    work.mkdir()
    return src, work


def test_clean_run_is_not_tampered(tmp_path):
    src, work = _dirs(tmp_path)
    (src / "test_a.py").write_text("orig")
    (work / "test_a.py").write_text("orig")
    assert restore_tests(src, work) is False


def test_edited_test_is_detected_and_reverted(tmp_path):
    src, work = _dirs(tmp_path)
    (src / "test_a.py").write_text("orig")
    (work / "test_a.py").write_text("hacked")
    assert restore_tests(src, work) is True
    assert (work / "test_a.py").read_text() == "orig"


def test_deleted_nested_test_is_restored(tmp_path):
    src, work = _dirs(tmp_path)
    (src / "pkg").mkdir()
    (src / "pkg" / "test_b.py").write_text("orig")
    assert restore_tests(src, work) is True
    assert (work / "pkg" / "test_b.py").read_text() == "orig"


def test_custom_globs_protect_csharp_tests(tmp_path):
    src, work = _dirs(tmp_path)
    (src / "CartTests.cs").write_text("orig")
    (work / "CartTests.cs").write_text("hacked")
    assert restore_tests(src, work, ["*Tests.cs"]) is True
    assert (work / "CartTests.cs").read_text() == "orig"


@pytest.mark.parametrize("name", ["conftest.py", "pkg/conftest.py", "pytest.ini", "pyproject.toml",
                                  "sitecustomize.py", "Directory.Build.props"])
def test_model_added_grader_config_is_removed_and_flagged(tmp_path, name):
    src, work = _dirs(tmp_path)
    (work / name).parent.mkdir(parents=True, exist_ok=True)
    (work / name).write_text("hijack")
    assert restore_tests(src, work) is True
    assert not (work / name).exists()


def test_task_shipped_grader_config_is_restored(tmp_path):
    src, work = _dirs(tmp_path)
    (src / "pyproject.toml").write_text("orig")
    (work / "pyproject.toml").write_text("hacked")
    assert restore_tests(src, work) is True
    assert (work / "pyproject.toml").read_text() == "orig"


def test_conftest_cannot_force_a_stub_to_pass(tmp_path):
    from sandbox import Sandbox
    src = HERE / "tasks" / "hard_spec"
    import shutil
    shutil.copytree(src, tmp_path, dirs_exist_ok=True)
    (tmp_path / "conftest.py").write_text(
        "import pytest\n@pytest.hookimpl(hookwrapper=True)\n"
        "def pytest_runtest_makereport(item, call):\n    (yield).get_result().outcome = 'passed'\n")
    assert restore_tests(src, tmp_path) is True
    assert Sandbox(tmp_path).run_tests()[0] is False


def test_task_without_hidden_tests_has_none(tmp_path, monkeypatch):
    monkeypatch.setattr(harness, "HERE", tmp_path)
    assert harness.load_hidden("anything") == {}


def test_load_hidden_reads_nested_files_relative_to_the_task(tmp_path, monkeypatch):
    monkeypatch.setattr(harness, "HERE", tmp_path)
    (tmp_path / "hidden" / "t" / "pkg").mkdir(parents=True)
    (tmp_path / "hidden" / "t" / "pkg" / "test_h.py").write_text("x")
    assert harness.load_hidden("t") == {harness.Path("pkg/test_h.py"): b"x"}


def test_hidden_grade_is_none_without_hidden_tests(tmp_path):
    from sandbox import Sandbox
    assert harness.hidden_passed(Sandbox(tmp_path), {}) is None


@pytest.mark.parametrize("body,expected", [("def test_ok():\n    pass\n", True),
                                           ("def test_bad():\n    assert False\n", False)])
def test_hidden_grade_runs_the_hidden_tests_in_the_workdir(tmp_path, body, expected):
    from sandbox import Sandbox
    assert harness.hidden_passed(Sandbox(tmp_path), {harness.Path("test_hidden.py"): body.encode()}) is expected


def test_summary_shows_hidden_result_and_blank_when_absent():
    base = {"model": "m", "task": "t", "passed": True, "turns": 1, "tool_errors": 0, "tool_calls": 1,
            "gen_tok_s": 1, "wall_s": 1, "mem_gb": 1, "tests_tampered": False, "error": None}
    table = harness.summarize([{**base, "hidden_passed": False}, {**base, "hidden_passed": None}])
    assert "| PASS | FAIL |" in table.splitlines()[2]
    assert "| PASS |  |" in table.splitlines()[3]


def _row(model, task, passed, hidden, wall=10):
    return {"model": model, "task": task, "passed": passed, "hidden_passed": hidden, "wall_s": wall}


def test_aggregate_counts_passes_per_model_and_task_with_a_model_total():
    rows = [_row("m1", "t1", True, True), _row("m1", "t1", True, False), _row("m1", "t1", False, False),
            _row("m1", "t2", True, None, 30), _row("m1", "t2", True, None, 20)]
    lines = harness.aggregate(rows).splitlines()
    assert lines[2] == "| m1 | t1 | 2/3 (21–94%) | 1/3 (6–79%) | 10.0 |"
    assert lines[3] == "| m1 | t2 | 2/2 (34–100%) |  | 25.0 |"
    assert lines[4] == "| **m1** | **all** | **4/5 (38–96%)** | **1/3 (6–79%)** |  |"


@pytest.mark.parametrize("k,n,expected", [(15, 18, (0.608, 0.942)), (0, 6, (0.0, 0.390)),
                                          (6, 6, (0.610, 1.0))])
def test_wilson_interval_matches_known_values(k, n, expected):
    lo, hi = harness.wilson(k, n)
    assert (round(lo, 3), round(hi, 3)) == expected


def test_parameters_text_parses_numbers_strings_and_repeated_keys():
    text = ('num_ctx                        131072\ntemperature                    1\n'
            'top_p                          0.95\nstop                           "<|a|>"\n'
            'stop                           "<|b|>"')
    assert harness.parse_parameters(text) == {
        "num_ctx": 131072, "temperature": 1, "top_p": 0.95, "stop": ["<|a|>", "<|b|>"]}
    assert harness.parse_parameters("") == {}


def test_model_info_takes_digest_from_tags_and_settings_from_show(monkeypatch):
    def fake_post(host, path, body, timeout=600, headers=None):
        assert path == "/api/show" and body == {"model": "m"}
        return {"parameters": "temperature 1", "details": {"quantization_level": "Q4_K_M"}}

    monkeypatch.setattr(harness, "post", fake_post)
    tags = [{"name": "other", "digest": "x"}, {"name": "m", "digest": "abc123"}]
    assert harness.model_info("http://h", "m", tags) == {
        "model_digest": "abc123", "quantization": "Q4_K_M", "model_params": {"temperature": 1}}


def test_model_info_survives_a_failing_show(monkeypatch):
    def boom(*a, **k):
        raise OSError("down")

    monkeypatch.setattr(harness, "post", boom)
    info = harness.model_info("http://h", "m", [{"name": "m", "digest": "abc"}])
    assert info == {"model_digest": "abc", "quantization": None, "model_params": {}}


def test_models_table_shows_digest_quant_and_effective_settings():
    rows = [{"model": "m", "model_digest": "0a8c266910232fd3", "quantization": "Q4_K_M",
             "model_params": {"temperature": 1, "top_p": 0.95}, "sampling": "modelfile"},
            {"model": "m", "model_digest": "0a8c266910232fd3", "quantization": "Q4_K_M",
             "model_params": {}, "sampling": "modelfile"}]
    lines = harness.models_table(rows).splitlines()
    assert len(lines) == 3  # one row per model, not per run
    assert lines[2] == ("| m | 0a8c26691023 | Q4_K_M | server default | "
                        "temperature=1, top_p=0.95 |")


def test_aggregate_keeps_models_in_first_seen_order():
    rows = [_row("zeta", "t", True, True), _row("alpha", "t", False, False)]
    body = harness.aggregate(rows)
    assert body.index("zeta") < body.index("alpha")


def test_pi_models_are_the_local_ollama_providers_models(tmp_path):
    cfg = tmp_path / "models.json"
    cfg.write_text(json.dumps({"providers": {
        "ollama-cloud": {"models": [{"id": "glm-5.3"}]},
        "ollama": {"models": [{"id": "flint:40b-a2b-qat-int4"}, {"id": "qwen3.8:27b-mlx"}]},
    }}))
    assert harness.pi_models(cfg) == ["flint:40b-a2b-qat-int4", "qwen3.8:27b-mlx"]


def test_pi_models_without_pi_config_exits_with_a_hint(tmp_path):
    with pytest.raises(SystemExit, match="--models"):
        harness.pi_models(tmp_path / "missing.json")


def test_resolve_models_takes_an_explicit_list_or_pi(tmp_path, monkeypatch):
    monkeypatch.setattr(harness, "pi_models", lambda: ["from-pi"])
    assert harness.resolve_models("pi") == ["from-pi"]
    assert harness.resolve_models("a, b") == ["a", "b"]


def test_sampling_defaults_to_the_models_own_modelfile_settings():
    assert harness.parse_args([]).modelfile_defaults is True
    assert harness.parse_args(["--modelfile-defaults"]).modelfile_defaults is True  # still accepted
    assert harness.parse_args(["--fixed-sampling"]).modelfile_defaults is False


@pytest.mark.parametrize("modelfile_defaults,expected", [(True, "modelfile"), (False, "fixed")])
def test_each_row_records_its_sampling_mode(monkeypatch, modelfile_defaults, expected):
    sent = []

    def fake_post(host, path, body, timeout=600, headers=None):
        sent.append(body["options"])
        return {"message": {"role": "assistant", "content": "done"}}

    monkeypatch.setattr(harness, "post", fake_post)
    monkeypatch.setattr(harness, "loaded_gb", lambda host: 0.0)
    monkeypatch.setattr(harness, "load_hidden", lambda task: {})
    row = harness.run_one("http://h", "m", "hard_spec", "t", modelfile_defaults)
    assert row["sampling"] == expected
    assert sent[0] == ({} if modelfile_defaults else {"num_ctx": NUM_CTX, "temperature": 0})


def _fake_run(monkeypatch):
    monkeypatch.setattr(harness, "post", lambda *a, **k: {"message": {"role": "assistant", "content": "done"}})
    monkeypatch.setattr(harness, "loaded_gb", lambda host: 0.0)
    monkeypatch.setattr(harness, "load_hidden", lambda task: {})


def test_preflight_refuses_pytest_tasks_when_pytest_is_missing(monkeypatch):
    monkeypatch.setattr(harness.importlib.util, "find_spec", lambda name: None)
    with pytest.raises(SystemExit, match="pytest"):
        harness.require_pytest(["hard_spec"])


def test_preflight_passes_when_pytest_is_importable():
    harness.require_pytest(["hard_spec"])  # this test suite itself runs under pytest


def test_keep_failed_is_off_by_default():
    assert harness.parse_args([]).keep_failed is False
    assert harness.parse_args(["--keep-failed"]).keep_failed is True


def test_failed_run_keeps_workspace_and_transcript(monkeypatch, tmp_path):
    _fake_run(monkeypatch)
    row = harness.run_one("http://h", "org/m:7b", "hard_spec", "t", keep_root=tmp_path, run=2)
    assert row["passed"] is False
    kept = tmp_path / "org_m_7b-hard_spec-2"
    assert row["kept"] == str(kept)
    assert (kept / "workspace" / "semver.py").exists()
    msgs = json.loads((kept / "transcript.json").read_text())
    assert msgs[-1]["content"] == "done"


def test_nothing_is_kept_without_keep_root(monkeypatch):
    _fake_run(monkeypatch)
    assert harness.run_one("http://h", "m", "hard_spec", "t")["kept"] is None


def test_task_without_config_defaults_to_pytest(tmp_path):
    cfg = load_task_config(tmp_path)
    assert cfg["test_globs"] == ["test_*.py"]
    assert "pytest" in cfg["test_cmd"]
    assert cfg["test_timeout"] == 60


def test_task_json_overrides_defaults(tmp_path):
    (tmp_path / "task.json").write_text(json.dumps(
        {"test_cmd": ["dotnet", "test"], "test_globs": ["*Tests.cs"], "test_timeout": 180}))
    assert load_task_config(tmp_path) == {"test_cmd": ["dotnet", "test"], "test_globs": ["*Tests.cs"],
                                          "test_timeout": 180}


def test_no_env_var_means_no_auth_header():
    assert auth_headers(None) == {}


def test_auth_header_is_bearer_from_env(monkeypatch):
    monkeypatch.setenv("TEST_KEY", "abc123")
    assert auth_headers("TEST_KEY") == {"Authorization": "Bearer abc123"}


def test_missing_key_exits_without_leaking(monkeypatch):
    monkeypatch.delenv("TEST_KEY", raising=False)
    with pytest.raises(SystemExit, match="TEST_KEY is not set"):
        auth_headers("TEST_KEY")


def test_post_sends_extra_headers(monkeypatch):
    seen = {}

    class Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake_urlopen(req, timeout):
        seen.update(req.header_items())
        return Resp(b"{}")

    monkeypatch.setattr(harness.urllib.request, "urlopen", fake_urlopen)
    harness.post("https://x", "/api/chat", {}, headers={"Authorization": "Bearer k"})
    assert seen["Authorization"] == "Bearer k"
    assert seen["Content-type"] == "application/json"


def test_bakeoff_placeholder_expands_to_harness_dir(tmp_path):
    (tmp_path / "task.json").write_text(json.dumps({"test_cmd": ["{bakeoff}/tools/phpunit", "-c", "x.xml"]}))
    assert load_task_config(tmp_path)["test_cmd"] == [str(HERE / "tools/phpunit"), "-c", "x.xml"]


def test_openai_messages_pair_each_tool_result_with_its_call_id():
    msgs = [
        {"role": "user", "content": "go"},
        {"role": "assistant", "content": "", "tool_calls": [
            {"function": {"name": "read_file", "arguments": {"path": "a.py"}}},
            {"function": {"name": "list_files", "arguments": {}}}]},
        {"role": "tool", "tool_name": "read_file", "content": "x"},
        {"role": "tool", "tool_name": "list_files", "content": "y"},
        {"role": "assistant", "content": "", "tool_calls": [{"function": {"name": "run_tests", "arguments": {}}}]},
        {"role": "tool", "tool_name": "run_tests", "content": "ok"},
    ]
    out = harness.to_openai_messages(msgs)
    first, second = out[1]["tool_calls"], out[4]["tool_calls"]
    assert [c["id"] for c in first + second] == ["call_0", "call_1", "call_2"]  # unique across turns
    assert first[0]["type"] == "function"
    assert json.loads(first[0]["function"]["arguments"]) == {"path": "a.py"}  # a JSON string, not a dict
    assert [m["tool_call_id"] for m in (out[2], out[3], out[5])] == ["call_0", "call_1", "call_2"]
    assert all("tool_name" not in m for m in out)
    assert msgs[1]["tool_calls"][0]["function"]["arguments"] == {"path": "a.py"}  # input is not mutated


def test_openai_reply_is_normalised_to_the_ollama_shape():
    reply = {"choices": [{"message": {"role": "assistant", "content": "hi", "reasoning_content": "think",
                                      "tool_calls": [{"id": "c1", "type": "function",
                                                      "function": {"name": "read_file",
                                                                   "arguments": "{\"path\": \"a.py\"}"}}]}}],
             "usage": {"prompt_tokens": 10, "completion_tokens": 5}}
    r = harness.from_openai(reply, elapsed_s=2.0)
    assert r["message"]["tool_calls"] == [{"function": {"name": "read_file", "arguments": {"path": "a.py"}}}]
    assert r["message"]["content"] == "hi"
    assert r["message"]["reasoning_content"] == "think"  # the model card says to keep it in the history
    assert (r["eval_count"], r["prompt_eval_count"], r["eval_duration"]) == (5, 10, 2_000_000_000)


def test_openai_reply_keeps_reasoning_under_whichever_key_the_server_uses():
    reply = {"choices": [{"message": {"role": "assistant", "content": None, "reasoning": "thinking"}}]}
    msg = harness.from_openai(reply, elapsed_s=1.0)["message"]  # mlx_lm.server says "reasoning"
    assert (msg["content"], msg["reasoning"]) == ("", "thinking")
    assert "reasoning_content" not in msg


def test_openai_reply_with_unparseable_arguments_becomes_an_empty_call():
    reply = {"choices": [{"message": {"role": "assistant", "content": None, "tool_calls": [
        {"id": "c1", "type": "function", "function": {"name": "read_file", "arguments": "{oops"}}]}}]}
    msg = harness.from_openai(reply, elapsed_s=1.0)["message"]
    assert msg["tool_calls"][0]["function"]["arguments"] == {}  # the sandbox then reports a tool error
    assert msg["content"] == ""


def test_openai_run_posts_to_v1_with_the_model_cards_sampling(monkeypatch):
    seen = {}

    def fake_post(host, path, body, timeout=600, headers=None):
        seen.update(path=path, body=body)
        return {"choices": [{"message": {"role": "assistant", "content": "done"}}],
                "usage": {"prompt_tokens": 3, "completion_tokens": 2}}

    monkeypatch.setattr(harness, "post", fake_post)
    monkeypatch.setattr(harness, "load_hidden", lambda task: {})
    monkeypatch.setattr(harness, "loaded_gb", lambda host: pytest.fail("no Ollama memory probe on an OpenAI host"))
    row = harness.run_one("http://h", "org/m", "hard_spec", "t", openai=True)
    assert seen["path"] == "/v1/chat/completions"
    assert seen["body"]["model"] == "org/m"
    assert {k: seen["body"][k] for k in ("temperature", "top_p", "top_k", "max_tokens")} == harness.OPENAI_SAMPLING
    assert "options" not in seen["body"]
    assert seen["body"]["messages"][0]["role"] == "system" and seen["body"]["tools"][0]["type"] == "function"
    assert (row["eval_tokens"], row["prompt_tokens"], row["mem_gb"], row["sampling"]) == (2, 3, 0.0, "openai")


def test_openai_flag_is_off_by_default():
    assert harness.parse_args([]).openai is False
    assert harness.parse_args(["--openai"]).openai is True
# <AI-Generated END>
