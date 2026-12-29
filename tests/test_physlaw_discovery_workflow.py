"""Unit tests for PhysLaw-Diff P0/P1 discovery workflow helpers."""
from __future__ import annotations

import numpy as np
import pytest

from phc2d.workflows.inverse.physlaw_discovery import (
    MODEL_TIERS,
    assert_no_sealed_frequency_leakage,
    assign_group_kfold,
    bh_fdr_adjust,
    evaluate_hierarchical_tiers,
    fit_analytic_law_spec,
    phase_shuffle_null_test,
)


def test_sealed_frequency_guard_blocks_leakage():
    clean = [
        {"lower_band": 3, "target_frequency": 0.44},
        {"lower_band": 3, "target_frequency": 0.49},
        {"lower_band": 1, "target_frequency": None},
    ]
    assert assert_no_sealed_frequency_leakage(clean)["violations"] == 0

    leaked = [{"lower_band": 3, "target_frequency": 0.46}]
    with pytest.raises(ValueError, match="sealed frequency leakage"):
        assert_no_sealed_frequency_leakage(leaked)


def test_group_kfold_has_no_group_overlap():
    groups = [f"g{i // 3}" for i in range(60)]
    folds = assign_group_kfold(groups, n_splits=5, seed=1)
    for f in range(5):
        tr = {g for g, k in zip(groups, folds) if k != f}
        te = {g for g, k in zip(groups, folds) if k == f}
        assert not (tr & te)


def test_bh_fdr_monotonic_and_bounded():
    raw = [0.001, 0.01, 0.04, 0.2, 0.8]
    adj = bh_fdr_adjust(raw)
    assert len(adj) == len(raw)
    assert all(0.0 <= p <= 1.0 for p in adj)
    assert adj[0] <= adj[1] <= adj[2] <= adj[3] <= adj[4]


def test_hierarchical_tiers_and_phase_shuffle_detect_signal():
    rng = np.random.default_rng(123)
    n = 150
    groups = [f"grp_{i // 3}" for i in range(n)]
    feats: dict[str, np.ndarray] = {}
    for col in MODEL_TIERS["M5"]:
        feats[col] = rng.normal(size=n)
    y_center = 0.4 + 0.08 * feats["air"] + rng.normal(scale=0.005, size=n)
    y_width = (
        0.04
        + 0.01 * feats["s11"]
        + 0.025 * feats["bphase_t1"]
        + rng.normal(scale=0.005, size=n)
    )
    res = evaluate_hierarchical_tiers(feats, y_width, y_center, groups, n_splits=5, seed=7)
    assert res["tiers"]["M2"]["width_mae"] < res["tiers"]["M1"]["width_mae"]
    assert res["m2_vs_m5_r2_share"] is not None and res["m2_vs_m5_r2_share"] > 0.85

    null = phase_shuffle_null_test(feats, y_width, groups, n_perm=19, n_splits=5, seed=7)
    assert null["p_value"] <= 0.1

    law = fit_analytic_law_spec(3, feats, y_width, y_center, metadata={"source": "synthetic"})
    assert law.lower_band == 3
    assert len(law.feature_names) == len(MODEL_TIERS["M2"])


def test_batch_quality_metrics_and_tiered_refinement_and_sparse_law():
    from phc2d.workflows.inverse.physlaw_discovery import (
        compute_batch_quality_metrics,
        evaluate_decoupled_band_edges,
        extract_sparse_symbolic_law,
        select_tiered_refinement_candidates,
    )

    rng = np.random.default_rng(7)
    masks = (rng.random((6, 16, 16)) > 0.5).astype(np.uint8)
    masks[1] = np.roll(masks[0], 3, axis=0)  # D4/translation duplicate
    q = compute_batch_quality_metrics(masks, development_masks=masks[:1])
    assert q["d4_unique_count"] == 5
    assert 0.0 <= q["mean_pairwise_jaccard_dist"] <= 1.0
    assert 0.0 <= q["novel_vs_dev_rate"] <= 1.0

    rows = [
        {"tag": "a", "margin": 0.015},
        {"tag": "a", "margin": 0.0008},
        {"tag": "a", "margin": -0.020},
        {"tag": "a", "margin": 0.012},
    ]
    sel = select_tiered_refinement_candidates(rows, margin_threshold=0.002, anchor_per_group=1)
    assert 1 in sel["selected_indices"]
    assert sel["borderline_count"] == 1
    assert sel["anchor_count"] == 1

    n = 120
    groups = [f"g{i // 2}" for i in range(n)]
    feats = {k: rng.normal(size=n) for k in ("air", "s11", "bphase_t1", "noise1")}
    yl = 0.4 + 0.05 * feats["air"] - 0.02 * feats["bphase_t1"]
    yu = 0.45 + 0.05 * feats["air"] + 0.03 * feats["s11"]
    dec = evaluate_decoupled_band_edges(feats, yl, yu, groups, feature_cols=list(feats))
    assert dec["lower_r2"] > 0.99 and dec["upper_r2"] > 0.99
    sp = extract_sparse_symbolic_law(feats, yu - yl, groups, feature_cols=list(feats), max_terms=2)
    assert set(sp["terms"]) == {"s11", "bphase_t1"}
