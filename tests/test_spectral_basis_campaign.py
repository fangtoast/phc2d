"""Synthetic admission and pairing contracts for the basis comparison."""

from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from phc2d.workflows.forward.training_studies import band_pair_campaign as campaign
from phc2d.workflows.forward.training_studies.band_pair_training import _resolve


def config():
    root = Path(__file__).resolve().parents[1]
    cfg = yaml.safe_load((root / "configs/research/exp_fwd_047_extrema_sites.yaml").read_text())
    cfg["experiment_id"] = "EXP-FWD-048"
    cfg["spectral_basis"] = dict(path="frozen.npz", sha256="a" * 64, rank=63)
    cfg["arms"] = {
        "A": {"loss": "normalized_full_matrix_mse"},
        **{arm: {"loss": "normalized_full_matrix_mse", "spectral_basis_mode": mode}
           for arm, mode in zip("BCD", ("fixed", "residual", "trainable"), strict=True)},
    }
    cfg["campaign"].pop("site_controls")
    cfg["campaign"]["basis_controls"] = dict(fixed="B", residual="C", trainable="D")
    return cfg


def test_resolve_basis_variants_and_original_control():
    cfg = config()
    assert campaign.campaign_arms(cfg) == ("ABCD", "ABCD")
    assert campaign.candidate_arms(cfg["campaign"]) == ("B", "C", "D")
    a = _resolve(cfg, "A", 0)
    assert "spectral_basis" not in a and "spectral_basis_rank" not in a["model"]["params"]
    for arm, mode in zip("BCD", ("fixed", "residual", "trainable"), strict=True):
        r = _resolve(cfg, arm, 0)
        assert r["spectral_basis"] == dict(path="frozen.npz", sha256="a" * 64)
        assert r["model"]["name"] == "global_local_spectral_basis_v1"
        assert r["model"]["params"]["spectral_basis_rank"] == 63
        assert r["model"]["params"]["spectral_basis_mode"] == mode


def test_wrong_basis_control_mapping_is_rejected():
    cfg = config()
    cfg["campaign"]["basis_controls"]["fixed"] = "C"
    with pytest.raises(ValueError, match="basis_controls"):
        campaign.campaign_arms(cfg)


def test_049_uses_the_same_frozen_training_basis_as_048():
    root = Path(__file__).resolve().parents[1] / "configs/research"
    first = yaml.safe_load((root / "exp_fwd_048_spectral_basis.yaml").read_text())
    combined = yaml.safe_load((root / "exp_fwd_049_basis_edges.yaml").read_text())
    assert combined["spectral_basis"] == first["spectral_basis"]


def test_frozen_metrics_are_compared_with_correct_basis_contrasts():
    cfg = config()
    report = dict(
        micro=dict(fn=10, fp=10, recall=.8, precision=.8, fn_at_true=4, fn_after_search=6),
        spectrum=dict(mre_b2_last_pct=.55),
        width_bins={"(0,0.005]": {"recall": .7}},
        per_pair={pair: dict(fn=0, fp=0) for pair in cfg["campaign"]["protected_pairs"]},
    )
    arms = {arm: deepcopy(report) for arm in "ABCD"}
    arms["B"]["micro"]["fn"] = arms["B"]["micro"]["fp"] = 9
    result = campaign.contrast(arms, report, cfg["campaign"])
    assert result["eligible"] == ["B"]
    assert set(result["effects"]["fn"]) == {"B-A", "C-A", "D-A", "C-B", "D-B"}


def test_combined_study_pairs_only_matching_readouts():
    cfg = config()
    cfg["experiment_id"] = "EXP-FWD-049"
    cfg["campaign"].pop("basis_controls")
    cfg["campaign"]["basis_edge_controls"] = dict(linear_edge="B", basis_mse="C")
    cfg["arms"] = {
        "A": {"loss": "normalized_full_matrix_mse"},
        "B": {"loss": "normalized_full_matrix_mse"},
        "C": {"loss": "normalized_full_matrix_mse", "spectral_basis_mode": "residual"},
        "D": {"loss": "normalized_full_matrix_mse", "spectral_basis_mode": "residual"},
    }
    tr = cfg["training"]
    steps = tr["train_size"] // tr["effective_batch_size"] * tr["max_epochs"]
    identity = dict(
        seed=0, epochs=tr["max_epochs"], optimizer_steps=steps,
        samples_seen=tr["train_size"] * tr["max_epochs"], test_executed=False,
        selection_split="validation", initial_backbone_sha256="backbone",
        train_subset_hash="train", idx_val_hash="val", idx_test_hash="test",
        k_points_sha256="grid", dataset_sha256="data", rng_history_sha256="rng",
        initial_head_sha256="linear", architecture_fingerprint="linear",
    )
    a = dict(identity, arm="A")
    c = dict(identity, arm="C", initial_head_sha256="basis", architecture_fingerprint="basis")
    d = dict(c, arm="D")
    campaign.check_arm(cfg, "C", 0, c, {"A": a})
    campaign.check_arm(cfg, "D", 0, d, {"A": a, "C": c})
    d["initial_head_sha256"] = "different"
    with pytest.raises(ValueError, match="unpaired initial_head"):
        campaign.check_arm(cfg, "D", 0, d, {"C": c})


def test_dose_candidates_must_improve_over_linear_baseline():
    root = Path(__file__).resolve().parents[1] / "configs/research"
    cfg = yaml.safe_load((root / "exp_fwd_050_edge_strength.yaml").read_text())
    assert campaign.campaign_arms(cfg) == ("ABCDE", "ABCDE")
    assert campaign.candidate_arms(cfg["campaign"]) == ("C", "D")
    report = dict(
        micro=dict(fn=10, fp=10, recall=.8, precision=.8, fn_at_true=4, fn_after_search=6),
        spectrum=dict(mre_b2_last_pct=.55),
        width_bins={"(0,0.005]": {"recall": .7}},
        per_pair={pair: dict(fn=0, fp=0) for pair in cfg["campaign"]["protected_pairs"]},
    )
    arms = {arm: deepcopy(report) for arm in "ABCDE"}
    arms["B"]["micro"]["fn"] = arms["B"]["micro"]["fp"] = 20
    arms["C"]["micro"]["fn"] = arms["C"]["micro"]["fp"] = 11
    arms["D"]["micro"]["fn"] = arms["D"]["micro"]["fp"] = 9
    result = campaign.contrast(arms, report, cfg["campaign"])
    assert result["eligible"] == ["D"]
    assert result["effects"]["fn"]["C-B"] == -9
    assert set(result["effects"]["fn"]) == {
        "C-A", "D-A", "C-B", "D-B", "E-B", "D-C", "E-D"
    }


def test_gap_cell_candidates_must_improve_over_linear_baseline():
    root = Path(__file__).resolve().parents[1] / "configs/research"
    cfg = yaml.safe_load((root / "exp_fwd_051_gap_cell_weights.yaml").read_text())
    assert campaign.campaign_arms(cfg) == ("ABCD", "ABCD")
    assert campaign.candidate_arms(cfg["campaign"]) == ("C", "D")
    report = dict(
        micro=dict(fn=10, fp=10, recall=.8, precision=.8, fn_at_true=4, fn_after_search=6),
        spectrum=dict(mre_b2_last_pct=.55),
        width_bins={"(0,0.005]": {"recall": .7}},
        per_pair={pair: dict(fn=0, fp=0) for pair in cfg["campaign"]["protected_pairs"]},
    )
    arms = {arm: deepcopy(report) for arm in "ABCD"}
    arms["B"]["micro"]["fn"] = arms["B"]["micro"]["fp"] = 20
    arms["C"]["micro"]["fn"] = arms["C"]["micro"]["fp"] = 11
    arms["D"]["micro"]["fn"] = arms["D"]["micro"]["fp"] = 9
    result = campaign.contrast(arms, report, cfg["campaign"])
    assert result["eligible"] == ["D"]
    assert result["effects"]["fn"]["C-B"] == -9
