"""Separate three-action and available-action tests without touching any new labels."""
import json

import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.fresh_comparisons import evaluate


@pytest.fixture
def panel():
    base = dict(targets={8: [.76, .8]}, fits=["original", "refit"],
                methods=["forward", "siamese", "response"],
                arms=["adaptive", "kernel", "blind", "fixed"], prefixes=[52, 68],
                primary=["original", "original/siamese/adaptive68"], secondary=["broad", "original"])
    pred = {}
    for fit in base["fits"]:
        for model in base["methods"]:
            for arm in base["arms"]:
                for size in base["prefixes"]:
                    name = f"{fit}/{model}/{arm}{size}"
                    pred["score/" + name] = np.zeros((32, 3, 2))
                    pred["action/" + name] = np.zeros((32, 2), int)
    counts = np.full(32, 5)
    counts[[16, 22]] = 3
    available = np.arange(5) < counts[:, None]
    edges = np.tile([.81, .88], (32, 5, 1))
    edges[:, 2] = [.74, .84]
    edges[:, 4] = [.70, .90]
    edges[~available] = np.nan
    names = "original opposite broad thin directed reverse add remove shared all_four".split()
    decisions = {"action/" + name: np.full((32, 2), 2, int) for name in names}
    decisions["action/broad"][counts == 5] = 4
    costs = {name: dict(separate=4352, shared=2176) for name in names}
    costs["all_four"] = dict(separate=5312, shared=2656)
    return dict(base=base, bootstrap=dict(seed=154, draws=500), counts=counts,
                edges=edges, converged=available.copy(), error=np.full_like(available, .001, dtype=float),
                clean=available.copy(), predictions=pred, decisions=decisions, costs=costs)


def test_matching_oracles_and_multiple_denominators(panel):
    panel["converged"][0, 3] = False
    panel["converged"][1, 2] = False
    panel["clean"][2, 2] = False
    metrics, rows = evaluate(**panel)
    json.dumps([metrics, rows], allow_nan=False)
    assert len(rows) == (49 + 10) * 64
    a, b = metrics["primary"], metrics["secondary"]
    assert a["excluded"] == [1] and b["excluded"] == [0, 1]
    assert a["confirmed_repairable"] == 62 and b["confirmed_repairable"] == 64
    direct = a["methods"]["original"]
    assert direct["regret"] == 0 and b["methods"]["original"]["regret"] > 0
    assert direct["repaired"] == 62 and direct["clean_hits"] == 60 and direct["unresolved"] == 2
    assert a["comparison"]["nominal"]["interval"][1] < 0 and not a["comparison"]["passed"]
    assert not a["comparison"]["gates"]["unresolved"]
    assert b["comparison"]["changed"] == 60 and b["comparison"]["changed_valid"] == 56
    assert a["methods"]["refit/forward/kernel52"]["cost"] == dict(separate=3328, shared=1664)
    assert a["methods"][a["pair"][1]]["cost"] == direct["cost"]
    assert b["methods"]["all_four"]["cost"]["shared"] == 2656
    assert all(r["regret"] == "" for r in rows if r["complete"] == 0)


def test_same_action_cancels_error_and_joint_pass(panel):
    metrics, _ = evaluate(**panel)
    for name in ("primary", "secondary"):
        item = metrics[name]["comparison"]
        assert item["passed"] and item["passed_adverse"]
        delta = item["adverse"]["mean"] - item["nominal"]["mean"]
        assert delta == pytest.approx(.002 * item["changed"] / 64)
    panel["error"][:] = .04
    comparison = evaluate(**panel)[0]["secondary"]["comparison"]
    assert comparison["adverse"]["interval"][1] > 0 and not comparison["passed_adverse"]


def test_paired_resampling_keeps_two_targets_together(panel):
    panel["edges"][:, 0] = [.78, .85]
    panel["edges"][:, 2] = [.71, .78]
    # Swap target-specific advantages between families, keeping the same family means.
    panel["edges"][::2, [0, 2]] = panel["edges"][::2, [2, 0]]
    summary = evaluate(**panel)[0]["primary"]["comparison"]["nominal"]
    np.testing.assert_allclose(summary["interval"], [0, 0], atol=1e-14)


def test_no_complete_families_preserves_all_counts(panel):
    panel["converged"][:, 1] = False
    metrics, rows = evaluate(**panel)
    assert len(rows) == 3776
    for result in (metrics["primary"], metrics["secondary"]):
        assert result["complete"] == 0 and result["requests"] == 64
        assert result["methods"]["original"]["regret"] is None
        assert result["methods"]["original"]["repaired"] == 64
        assert not result["comparison"]["passed"]
    json.dumps(metrics, allow_nan=False)


def test_changed_fallback_budget_score_or_action_fails(panel):
    panel["decisions"]["action/broad"][16, 0] = 1
    with pytest.raises(ValueError, match="fallback"):
        evaluate(**panel)
    panel["decisions"]["action/broad"][16, 0] = 2
    panel["costs"]["original"]["shared"] += 8
    with pytest.raises(ValueError, match="budget"):
        evaluate(**panel)
    panel["costs"]["original"]["shared"] -= 8
    panel["predictions"]["score/original/siamese/adaptive68"][4, 2, 0] = 1
    with pytest.raises(AssertionError):
        evaluate(**panel)
    panel["predictions"]["score/original/siamese/adaptive68"][4, 2, 0] = 0
    panel["decisions"]["action/original"][0, 0] = 4
    with pytest.raises(ValueError, match="unavailable"):
        evaluate(**panel)
