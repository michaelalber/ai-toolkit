# <AI-Generated START>
"""Compare two runs: per-category deltas, pairwise win/loss/tie, and a regression gate.

The core "is the new model as good as the old one?" answer. A run may hold several models,
so ``compare_runs`` selects one model from each side (inferred when a run has exactly one).
Pairwise is computed from per-case scores — deterministic and judge-free.
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field


@dataclass
class RegressionReport:
    model_baseline: str
    model_candidate: str
    categories: dict  # category -> {"baseline", "candidate", "delta"}
    overall: dict  # {"baseline", "candidate", "delta"}
    pairwise: dict  # candidate's view: {"wins", "losses", "ties"}
    threshold: float
    regressed: bool
    worst_category: str | None
    compared: int = 0  # cases scored in both runs; the only ones the means are computed over
    only_baseline: int = 0
    only_candidate: int = 0
    # Scopes ("overall" or a category) whose drop exceeded the threshold but was not
    # significant at `alpha`, so did not gate. Always empty when alpha is None.
    unconfirmed: list = field(default_factory=list)


def _models_in(run) -> list[str]:
    return sorted({r.model for r in run.results})


def _select_model(run, model: str | None) -> str:
    if model is not None:
        return model
    models = _models_in(run)
    if len(models) == 1:
        return models[0]
    raise ValueError(f"run holds multiple models {models}; pass the model name explicitly")


def _category_means(run, model: str, ids: set[str]) -> dict[str, float]:
    by_cat: dict[str, list[float]] = {}
    for r in run.results:
        if r.model == model and r.case_id in ids:
            by_cat.setdefault(r.category, []).append(r.score)
    return {c: statistics.mean(v) for c, v in by_cat.items()}


def _overall(run, model: str, ids: set[str]) -> float:
    return statistics.mean(r.score for r in run.results if r.model == model and r.case_id in ids)


def _scores_by_case(run, model: str) -> dict[str, float]:
    return {r.case_id: r.score for r in run.results if r.model == model and not r.errored}


def _sign_test_p(losses: int, wins: int) -> float:
    """One-sided exact sign test: P(>= `losses` of the non-tied cases go against the
    candidate by chance, if it were no worse). Magnitude is ignored; ties carry no signal."""
    n = losses + wins
    if n == 0:
        return 1.0
    return sum(math.comb(n, k) for k in range(losses, n + 1)) / 2**n


def compare_runs(
    baseline,
    candidate,
    *,
    model_baseline: str | None = None,
    model_candidate: str | None = None,
    threshold: float = 0.05,
    alpha: float | None = None,
) -> RegressionReport:
    """alpha: when set, a drop beyond `threshold` only gates if a sign test over the paired
    cases is significant at alpha. A suite of 4-7 cases cannot tell one flipped case from
    noise, so without alpha (the default, for backward compatibility) it trips the gate."""
    mb = _select_model(baseline, model_baseline)
    mc = _select_model(candidate, model_candidate)

    bs, cs = _scores_by_case(baseline, mb), _scores_by_case(candidate, mc)
    # Means over different case sets are not comparable, so compare only what both scored
    # (errored cases are already absent from _scores_by_case).
    common = set(bs) & set(cs)
    if not common:
        raise ValueError(
            f"no cases in common between baseline ({len(bs)} scored) and candidate "
            f"({len(cs)} scored); were they run on the same suite?"
        )

    base_cat = _category_means(baseline, mb, common)
    cand_cat = _category_means(candidate, mc, common)
    categories: dict[str, dict] = {}
    for cat in sorted(set(base_cat) | set(cand_cat)):
        b = base_cat.get(cat)
        c = cand_cat.get(cat)
        delta = c - b if (b is not None and c is not None) else None
        categories[cat] = {"baseline": b, "candidate": c, "delta": delta}

    ob, oc = _overall(baseline, mb, common), _overall(candidate, mc, common)
    overall = {"baseline": ob, "candidate": oc, "delta": oc - ob}

    case_cat = {r.case_id: r.category for r in candidate.results if r.model == mc}
    tally: dict[str, list[int]] = {}  # scope -> [wins, losses, ties]
    for cid in common:
        i = 0 if cs[cid] > bs[cid] else 1 if cs[cid] < bs[cid] else 2
        for scope in ("overall", case_cat[cid]):
            tally.setdefault(scope, [0, 0, 0])[i] += 1
    wins, losses, ties = tally["overall"]
    pairwise = {"wins": wins, "losses": losses, "ties": ties}

    unconfirmed: list[str] = []

    def gates(scope: str, delta: float) -> bool:
        if delta >= -threshold:
            return False
        if alpha is None:
            return True
        w, l_, _ = tally[scope]
        if _sign_test_p(l_, w) <= alpha:
            return True
        unconfirmed.append(scope)
        return False

    cat_deltas = [(c, v["delta"]) for c, v in categories.items() if v["delta"] is not None]
    regressed = gates("overall", overall["delta"])
    gated = [(c, d) for c, d in cat_deltas if gates(c, d)]
    worst_category = None
    if gated:
        regressed = True
        worst_category = min(gated, key=lambda x: x[1])[0]
    elif regressed and cat_deltas:  # overall regressed even if no single category tripped
        worst_category = min(cat_deltas, key=lambda x: x[1])[0]

    return RegressionReport(
        mb, mc, categories, overall, pairwise, threshold, regressed, worst_category,
        compared=len(common), only_baseline=len(bs) - len(common),
        only_candidate=len(cs) - len(common), unconfirmed=unconfirmed,
    )
# <AI-Generated END>
