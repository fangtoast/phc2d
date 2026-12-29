"""Unit tests for EXP-INV-895 PhysLaw campaign services (cleanup, reranking, dedup, cross-backbone)."""
from __future__ import annotations

import numpy as np
import pytest

from phc2d.inverse.generative.spectral_laws import AnalyticLawSpec
from phc2d.workflows.inverse.physlaw_campaign import (
    clean_isolated_pixels_periodic,
    clean_thin_necks_periodic,
    is_no_isolated_pixel_periodic,
    next_topology_batch,
    pack_deduplicated_mpb_manifest,
    rank_analytic_best_of_n,
    sample_guided_checkpoint_batch,
    select_topology_candidates,
    topology_delivery,
    unpack_and_summarize_mpb_batches,
)
from phc2d.workflows.inverse.physlaw_discovery import (
    compute_te_polarization_bragg_triads_numpy,
    extract_extended_differentiable_features,
    fit_asymmetric_decoupled_law_spec,
    fit_extended_analytic_law_spec,
    mask_sha256,
)


def test_topology_selection_respects_orbits_budget_and_stable_ties():
    args = ([8, 7, 10, 7, 4, 3], [0, 1, 0, 2, 3, 4], [(1,)] * 4 + [(2,)] * 2)
    assert select_topology_candidates(*args, limit=4) == [0, 4, 1, 5]
    assert select_topology_candidates(*args, limit=4, policy="cover") == [0, 4, 1, 3]
    assert select_topology_candidates(*args, limit=8, policy="rank") == [0, 1, 3, 4, 5]
    assert select_topology_candidates(*args, limit=0) == []
    assert select_topology_candidates([], [], [], limit=2) == []
    with pytest.raises(ValueError):
        select_topology_candidates([np.nan], [0], [(1,)], limit=1)
    with pytest.raises(ValueError):
        select_topology_candidates([1], [], [], limit=1)
    with pytest.raises(ValueError):
        select_topology_candidates(*args, limit=2, policy="other")


def test_next_topology_batch_retries_missed_classes_and_fills_by_score():
    args = ([9, 8, 7, 6, 5, 4, 10], [10, 11, 12, 13, 14, 15, 10],
            [(1,), (1,), (2,), (1,), (3,), (2,), (1,)])
    def choose(done, goal=2, size=3):
        return next_topology_batch(*args, verified=done, target_classes=goal, limit=size)
    assert choose({}) == [0, 2, 1]
    assert choose({10: True, 12: False, 11: True}) == [4, 3, 5]
    assert choose({10: True, 12: True, 11: True}) == [3, 4, 5]
    assert choose({10: True, 12: False, 14: False}, size=1) == [5]
    assert choose({}, goal=0, size=2) == [0, 1]
    assert choose({}, size=0) == []
    assert choose(dict.fromkeys(range(10, 16), False)) == []
    for invalid in ({0: True}, {10: None}):
        with pytest.raises(ValueError):
            choose(invalid)
    with pytest.raises(ValueError):
        choose({}, goal=-1)


def test_topology_delivery_matches_exhaustive_subsets_with_duplicates_and_failures():
    from itertools import combinations

    strip = np.zeros((8, 8), dtype=np.uint8)
    strip[:, :2] = 1
    wide = strip.copy()
    wide[:, 2] = 1
    island = np.zeros_like(strip)
    island[2:6, 2:6] = 1
    cells = np.stack([strip, np.roll(strip.T, 3, 0), wide, island, island, strip])
    labels = [1, 1, 1, 2, 0, 0]
    sizes = range(1, 7)
    result = topology_delivery(cells, np.array(labels) > 0, draws=sizes, equal_count=2)
    assert result["unique_valid"] == 3 and result["classes"] == 2
    assert result["expected_classes"] == pytest.approx(5 / 3)
    for k in sizes:
        truth = [len(set(group) - {0}) >= 2 for group in combinations(labels, k)]
        assert result["probability_two_or_more"][k] == pytest.approx(np.mean(truth))
    empty = topology_delivery(cells, [False] * 6, draws=sizes, equal_count=2)
    assert empty["expected_classes"] is None
    assert not any(empty["probability_two_or_more"].values())
    with pytest.raises(ValueError):
        topology_delivery(cells, [True] * 6, draws=[7], equal_count=2)


def test_two_tier_periodic_morphological_cleanup_is_idempotent_and_clears_defects():
    mask = np.zeros((16, 16), dtype=np.uint8)
    mask[:, 4:12] = 1
    # Inject periodic boundary isolated dielectric island at (0, 0) and air pinhole at (8, 8)
    mask[0, 0] = 1
    mask[8, 8] = 0
    assert not is_no_isolated_pixel_periodic(mask)

    tier_a, flips_a = clean_isolated_pixels_periodic(mask)
    assert flips_a == 2
    assert is_no_isolated_pixel_periodic(tier_a)
    tier_a2, flips_a2 = clean_isolated_pixels_periodic(tier_a)
    assert flips_a2 == 0 and np.array_equal(tier_a, tier_a2)

    # Inject a 1-pixel spur on the wall; Tier B opening+closing removes it cleanly.
    spurred = tier_a.copy()
    spurred[5, 3] = 1
    tier_b, flips_b = clean_thin_necks_periodic(spurred)
    assert flips_b >= 1
    assert tier_b[5, 3] == 0
    assert is_no_isolated_pixel_periodic(tier_b)


def test_zero_mpb_best_of_n_reranker_prioritizes_legal_high_margin():
    law = AnalyticLawSpec(
        lower_band=3,
        feature_names=("air", "air_sq"),
        width_intercept=0.10,
        width_coef=(0.0, 0.0),
        center_intercept=0.20,
        center_coef=(0.50, 0.0),
        feature_mean=(0.5, 0.25),
        feature_std=(0.15, 0.15),
        trust_radius=4.0,
    )
    # Target freq 0.45 -> optimal air fraction = 0.50 (material fraction = 0.50)
    good_connected = np.zeros((16, 16), dtype=np.uint8)
    good_connected[:, :8] = 1  # air=0.50, connected=True, no_iso=True

    bad_isolated = good_connected.copy()
    bad_isolated[2, 12] = 1  # isolated pixel defect!

    off_freq = np.zeros((16, 16), dtype=np.uint8)
    off_freq[:, :2] = 1  # air=0.875 -> center far from 0.45

    pool = np.stack([off_freq, bad_isolated, good_connected], axis=0)
    ranked = rank_analytic_best_of_n(pool, law, target_freq=0.45, top_k=2)
    assert ranked["selected_indices"][0] == 2
    assert ranked["strict_legal_count"] == 2


def test_deduplicated_mpb_manifest_packing_and_lossless_unpacking():
    m0 = np.zeros((16, 16), dtype=np.uint8)
    m0[:, :8] = 1
    m1 = np.ones((16, 16), dtype=np.uint8)
    m1[4:12, 4:12] = 0

    batches = {
        "batch_a": {"masks": np.stack([m0, m1, m0]), "lower_band": 3, "target_freq": 0.44},
        "batch_b": {"masks": np.stack([m1, m0]), "lower_band": 3, "target_freq": 0.49},
    }
    cache = {(mask_sha256(m0), 3): {"lower_edge": 0.42, "upper_edge": 0.47}}
    manifest, ledger = pack_deduplicated_mpb_manifest(batches, known_cache=cache)
    # m0 is served from cache; m1 appears twice across batches (0.44 and 0.49) on band 3 -> only 1 unique solve!
    assert len(manifest["masks"]) == 1
    assert len(ledger) == 5

    solved = [{"index": 0, "lower_edge": 0.46, "upper_edge": 0.51}]
    unpacked = unpack_and_summarize_mpb_batches(
        batches, ledger, solved, compute_patch8_seams=True
    )
    sum_a = unpacked["summaries"]["batch_a"]
    sum_b = unpacked["summaries"]["batch_b"]
    assert sum_a["n"] == 3 and sum_a["hit_count"] == 2  # two m0 copies hit 0.44, m1 misses 0.44
    assert sum_b["n"] == 2 and sum_b["hit_count"] == 1  # m1 hits 0.49, m0 misses 0.49
    assert "patch8_seam_ratio" in sum_a


def test_extended_discovery_and_cross_backbone_sampler_contracts():
    torch = pytest.importorskip("torch")
    from phc2d.inverse.generative.verified_diffusion import _model

    rng = np.random.default_rng(99)
    masks = (rng.random((24, 16, 16)) > 0.45).astype(np.uint8)
    feats = extract_extended_differentiable_features(masks)
    te_feats = compute_te_polarization_bragg_triads_numpy(masks)
    assert "te_m_t1_phase" in te_feats
    groups = [f"g{i // 2}" for i in range(24)]
    yl = 0.40 + 0.04 * feats["air"] + rng.normal(scale=0.002, size=24)
    yu = yl + 0.03 + 0.02 * feats["soft_euler"] + rng.normal(scale=0.002, size=24)

    spec_topo = fit_extended_analytic_law_spec(3, feats, yu - yl, 0.5 * (yu + yl), variant="M2_TOPODIFF")
    assert spec_topo.include_soft_topology
    spec_asym, rep_asym = fit_asymmetric_decoupled_law_spec(3, feats, yl, yu, groups, variant="M2")
    assert spec_asym.lower_band == 3 and "asym_alpha_width_mae" in rep_asym

    # Smoke test sample_guided_checkpoint_batch for Flow Matching DiT and cVAE
    dit_flow_cfg = {
        "model_name": "conditional_patch_dit",
        "flow_steps": 4,
        "diffusion": {"num_train_timesteps": 20, "schedule": "cosine"},
        "model": {"input_shape": [1, 16, 16], "condition_dim": 13, "patch_size": 8, "width": 16, "depth": 1, "heads": 4},
        "training": {"num_pairs": 9, "objective": "flow_matching"},
    }
    dit_model = _model(dit_flow_cfg, "cpu")
    out_flow = sample_guided_checkpoint_batch(
        model=dit_model, model_config=dit_flow_cfg, lower_band=3, target_freq=0.44,
        use_freq_condition=True, count=4, batch_size=2, device="cpu",
    )
    assert out_flow.shape == (4, 16, 16) and out_flow.dtype == np.uint8
