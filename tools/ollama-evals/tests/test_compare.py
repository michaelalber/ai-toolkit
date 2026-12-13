import pytest

from ollama_evals.compare import compare_runs
from ollama_evals.runner import CaseResult, RunResult


def _run(run_id, rows):
    """rows: list of (model, case_id, category, score)."""
    results = [CaseResult(m, cid, cat, s, s == 1.0) for (m, cid, cat, s) in rows]
    manifest = {"run_id": run_id, "models": sorted({r[0] for r in rows})}
    return RunResult(manifest=manifest, results=results)


def test_compare_computes_category_and_overall_deltas():
    base = _run("b", [("old", "c1", "coding", 0.5), ("old", "c2", "chat", 0.8)])
    cand = _run("c", [("new", "c1", "coding", 1.0), ("new", "c2", "chat", 0.8)])
    reg = compare_runs(base, cand, model_baseline="old", model_candidate="new", threshold=0.05)

    assert reg.categories["coding"]["delta"] == pytest.approx(0.5)
    assert reg.categories["chat"]["delta"] == pytest.approx(0.0)
    assert reg.overall["delta"] == pytest.approx(0.25)  # (0.9 - 0.65)
    assert not reg.regressed  # candidate improved overall


def test_means_use_only_cases_both_runs_scored():
    # baseline ran coding+chat; candidate ran only coding. chat must not skew the means.
    base = _run("b", [("old", "c1", "coding", 1.0), ("old", "c2", "chat", 0.0)])
    cand = _run("c", [("new", "c1", "coding", 1.0)])
    reg = compare_runs(base, cand, model_baseline="old", model_candidate="new")
    assert reg.overall["baseline"] == pytest.approx(1.0)
    assert reg.overall["delta"] == pytest.approx(0.0)
    assert "chat" not in reg.categories
    assert (reg.compared, reg.only_baseline, reg.only_candidate) == (1, 1, 0)
    assert not reg.regressed


def test_errored_case_on_one_side_drops_out_of_both():
    base = _run("b", [("old", "c1", "chat", 1.0), ("old", "c2", "chat", 0.0)])
    cand = _run("c", [("new", "c1", "chat", 1.0), ("new", "c2", "chat", 0.0)])
    cand.results[1].metadata = {"error": True}
    reg = compare_runs(base, cand, model_baseline="old", model_candidate="new")
    assert reg.overall["baseline"] == pytest.approx(1.0)  # c2 excluded on both sides


def test_no_common_cases_raises():
    base = _run("b", [("old", "c1", "coding", 1.0)])
    cand = _run("c", [("new", "c2", "chat", 1.0)])
    with pytest.raises(ValueError, match="no cases in common"):
        compare_runs(base, cand, model_baseline="old", model_candidate="new")


def test_markdown_warns_about_mismatch():
    from ollama_evals.report import comparison_to_markdown

    base = _run("b", [("old", "c1", "coding", 1.0), ("old", "c2", "chat", 0.0)])
    cand = _run("c", [("new", "c1", "coding", 1.0)])
    md = comparison_to_markdown(compare_runs(base, cand, model_baseline="old",
                                             model_candidate="new"))
    assert "1 common" in md and "1 only in baseline" in md


def _cases(n_lost, n_same, cat="coding"):
    """Baseline all-pass; candidate fails n_lost of them."""
    ids = [f"{cat}{i}" for i in range(n_lost + n_same)]
    base = _run("b", [("old", i, cat, 1.0) for i in ids])
    cand = _run("c", [("new", i, cat, 0.0 if k < n_lost else 1.0) for k, i in enumerate(ids)])
    return base, cand


def test_single_flip_in_small_category_is_not_a_confirmed_regression():
    base, cand = _cases(n_lost=1, n_same=5)  # 6 cases, one flipped: -0.17 > threshold
    legacy = compare_runs(base, cand, model_baseline="old", model_candidate="new")
    assert legacy.regressed  # default behaviour unchanged
    gated = compare_runs(base, cand, model_baseline="old", model_candidate="new", alpha=0.05)
    assert not gated.regressed
    assert set(gated.unconfirmed) == {"coding", "overall"}


def test_many_consistent_losses_are_a_confirmed_regression():
    base, cand = _cases(n_lost=8, n_same=2)  # 8 losses, 0 wins: p = 0.0039
    reg = compare_runs(base, cand, model_baseline="old", model_candidate="new", alpha=0.05)
    assert reg.regressed and reg.worst_category == "coding"
    assert reg.unconfirmed == []


def test_drop_within_threshold_never_gates_even_if_significant():
    base, cand = _cases(n_lost=0, n_same=1)
    reg = compare_runs(base, cand, model_baseline="old", model_candidate="new", alpha=1.0)
    assert not reg.regressed


def test_markdown_explains_unconfirmed_drop():
    from ollama_evals.report import comparison_to_markdown

    base, cand = _cases(n_lost=1, n_same=5)
    md = comparison_to_markdown(
        compare_runs(base, cand, model_baseline="old", model_candidate="new", alpha=0.05)
    )
    assert "not statistically significant" in md and "PASS" in md


def test_regression_flagged_when_category_drops_beyond_threshold():
    base = _run("b", [("old", "c1", "coding", 1.0), ("old", "c2", "chat", 0.5)])
    cand = _run("c", [("new", "c1", "coding", 0.6), ("new", "c2", "chat", 0.9)])
    reg = compare_runs(base, cand, model_baseline="old", model_candidate="new", threshold=0.1)

    assert reg.regressed  # coding fell 0.4, beyond the 0.1 threshold
    assert reg.worst_category == "coding"


def test_no_regression_within_threshold():
    base = _run("b", [("old", "c1", "coding", 1.0)])
    cand = _run("c", [("new", "c1", "coding", 0.97)])
    reg = compare_runs(base, cand, model_baseline="old", model_candidate="new", threshold=0.05)
    assert not reg.regressed


def test_pairwise_win_loss_tie_from_scores():
    base = _run("b", [("old", "c1", "a", 0.0), ("old", "c2", "b", 1.0), ("old", "c3", "c", 0.5)])
    cand = _run("c", [("new", "c1", "a", 1.0), ("new", "c2", "b", 0.0), ("new", "c3", "c", 0.5)])
    reg = compare_runs(base, cand, model_baseline="old", model_candidate="new")
    assert reg.pairwise == {"wins": 1, "losses": 1, "ties": 1}


def test_single_model_runs_infer_model_names():
    base = _run("b", [("old", "c1", "coding", 0.5)])
    cand = _run("c", [("new", "c1", "coding", 1.0)])
    reg = compare_runs(base, cand)  # one model each -> inferred
    assert reg.model_baseline == "old" and reg.model_candidate == "new"


def test_ambiguous_model_selection_raises():
    multi = _run("b", [("a", "c1", "x", 1.0), ("z", "c1", "x", 1.0)])
    with pytest.raises(ValueError):
        compare_runs(multi, multi)
