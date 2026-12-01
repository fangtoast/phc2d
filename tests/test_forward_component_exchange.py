"""Paired state transfers must cover all tensors and preserve intervention direction."""

import numpy as np
import pytest

from phc2d.forward.evaluation.component_exchange import exchanged_state, factorial_effects, partition_state
from phc2d.workflows.forward.branch_ablation.component_exchange import score_pool


def test_bidirectional_exchange_without_mutating_endpoints():
    base = {"stem.w": np.zeros(2), "head.w": np.array([1.0])}
    donor = {"stem.w": np.ones(2), "head.w": np.array([-1.0])}
    groups = partition_state(base, donor, {"stem": ["stem.*"], "head": ["head.*"]})
    hybrid = exchanged_state(base, donor, groups, ["head"])
    assert hybrid["stem.w"] is base["stem.w"] and hybrid["head.w"] is donor["head.w"]
    assert base["head.w"][0] == 1 and donor["head.w"][0] == -1
    with pytest.raises(ValueError, match="unknown donor"):
        exchanged_state(base, donor, groups, ["other"])
    for invalid in ({"stem": ["stem.*"]}, {"all": ["*"], "head": ["head.*"]}):
        with pytest.raises(ValueError, match="owners"):
            partition_state(base, donor, invalid)
    with pytest.raises(ValueError, match="incompatible checkpoint tensor"):
        partition_state(base, {**donor, "stem.w": np.ones(4)}, {"both": ["*"]})


def test_exact_all_order_effects_split_interactions():
    scores = {0: 8.0, 1: 5.0, 2: 9.0, 3: 4.0}
    effect = factorial_effects(scores, ["stem", "head"])
    assert effect["groups"]["stem"] == {"install": -3.0, "remove_cost": -5.0, "shapley": -4.0}
    assert effect["groups"]["head"]["shapley"] == 0.0
    assert effect["donor_minus_base"] == sum(v["shapley"] for v in effect["groups"].values())
    assert effect["pair_interaction_on_base"] == {"stem+head": -2.0}
    with pytest.raises(ValueError, match="complete finite"):
        factorial_effects({0: 1.0, 1: 2.0}, ["stem", "head"])


def test_upper_edge_bias_decomposes_at_true_extremum():
    true = np.array([[[0.35, 0.70], [0.40, 0.60]]])
    pred = np.array([[[0.30, 0.51], [0.45, 0.58]]])
    no_dense = np.array([False])
    pool = (np.array([13]), None, true, no_dense, no_dense)
    cfg = {"lower_band": 1, "frequency": 0.55, "ranking_budget": 1}
    metrics, details = score_pool(pred, pool, cfg)
    assert metrics["positive_upper_bias"] == pytest.approx(-0.09)
    assert metrics["positive_upper_at_true_k_bias"] == pytest.approx(-0.02)
    assert metrics["positive_upper_k_selection_shift"] == pytest.approx(-0.07)
    assert metrics["fn"] == metrics["top_hits"] == metrics["dense_unknown"] == 1
    assert details["rank"].tolist() == [1]
