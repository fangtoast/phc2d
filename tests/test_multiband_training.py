"""Smoke checks for multiband prior geometry gates.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import numpy as np
import pytest

from phc2d.inverse.generative.band_training import geometry_metrics


def test_geometry_metrics_counts_toroidal_equivalence():
    masks = np.zeros((3, 8, 8), dtype=np.uint8)
    masks[0, 2:6, 2:6] = 1
    masks[1] = np.roll(np.rot90(masks[0]), (1, 3), axis=(0, 1))
    masks[2, 1:5, 1:6] = 1
    result = geometry_metrics(masks)
    assert result["unique_fraction"] == 2 / 3
    assert result["valid_fraction"] == 1


def test_target_support_requires_train_and_val():
    from phc2d.data.multiband_targets import target_support
    bands = np.tile(np.array([[[.1, .4], [.2, .41]]]), (26, 1, 1))
    split = np.array(["train"] * 20 + ["val"] * 5 + ["test"])
    assert target_support(bands, split, [.3])[0]["support_gate"]
    assert not target_support(bands, split, [.2])[0]["support_gate"]


def test_development_targets_do_not_read_test_labels():
    from phc2d.data.multiband_targets import choose_development_targets
    bands = np.tile(np.array([[[.1, .4], [.2, .41]]]), (2, 1, 1))
    split = np.array(["train", "test"])
    first = choose_development_targets(bands, split)
    bands[1] *= 3
    assert choose_development_targets(bands, split) == first
    assert .2 < first[0] < .4


def test_target_support_uses_dense_edge_override():
    from phc2d.data.multiband_targets import target_support
    bands = np.tile(np.array([[[.1, .4], [.2, .41]]]), (25, 1, 1))
    split = np.array(["train"] * 20 + ["val"] * 5)
    lower = np.full((25, 1), .2)
    upper = np.full((25, 1), .4)
    upper[0, 0] = .25
    assert not target_support(bands, split, [.3], edge_bounds=(lower, upper))[0]["support_gate"]


def test_prior_runs_one_epoch_and_records_no_false_gate(tmp_path):
    pytest.importorskip("torch")
    import json
    from phc2d.inverse.generative.band_training import pretrain
    data = tmp_path / "data"
    data.mkdir()
    masks = np.zeros((3, 64, 64), dtype=np.uint8)
    masks[:, 20:44, 20:44] = 1
    np.savez(data / "geometry.npz", binary_mask=masks, split=np.array(["train", "train", "val"]),
             original_index=np.arange(3), bands=np.zeros((3, 2, 10)))
    (data / "manifest.json").write_text(json.dumps({"rows": [{"family": "circle"}] * 3}))
    out = tmp_path / "training"
    result = pretrain(data, out, device="cpu", max_epochs=1, batch_size=2, gpu_seconds=120)
    assert result["status"] == "geometry_gate_not_met"
    assert result["epochs_completed"] == 1
    assert (out / "checkpoint_last.pt").exists()
    assert not (out / "checkpoint_best.pt").exists()


def test_conditional_inherits_prior_and_respects_minimum_epoch(tmp_path):
    torch = pytest.importorskip("torch")
    import hashlib
    import json
    from phc2d.inverse.generative.diffusion import DiffusionModel
    from phc2d.inverse.generative.band_training import finetune
    data = tmp_path / "data"
    data.mkdir()
    frequencies = np.array([.1, .2, .3, .5, .65, .75, .85, .95, 1.05, 1.15])
    bands = np.tile(frequencies[None, None, :], (25, 2, 1))
    masks = np.zeros((25, 8, 8), dtype=np.uint8)
    masks[:, 2:6, 2:6] = 1
    np.savez(data / "geometry.npz", binary_mask=masks, bands=bands,
             split=np.array(["train"] * 20 + ["val"] * 5))
    digest = hashlib.sha256((data / "geometry.npz").read_bytes()).hexdigest()
    (data / "manifest.json").write_text(json.dumps({"solver_identity_sha256": "hard-pixel",
        "rows": [{"sample_id": str(i)} for i in range(25)]}))
    (data / "isolation_audit.json").write_text(json.dumps({"passed": True, "dataset_sha256": digest}))
    targets = tmp_path / "targets.json"
    target_values = ((frequencies[:-1] + frequencies[1:]) / 2).tolist()
    target_values[3] = .57
    targets.write_text(json.dumps({"status": "frozen", "dataset_sha256": digest,
                                   "target_frequencies": target_values, "edge_margin": .0005,
                                   "minimum_train_structures": 20, "minimum_validation_structures": 5}))
    model_config = {"input_shape": [1, 8, 8], "condition_dim": 13, "base_channels": 8,
                    "depth": 1, "time_embedding_dim": 16, "use_attention": False}
    model = DiffusionModel({"model_params": model_config})
    prior = tmp_path / "prior"
    prior.mkdir()
    checkpoint = prior / "checkpoint_best.pt"
    torch.save({"state_dict": model.module.state_dict(), "config": {
        "model": model_config, "num_train_timesteps": 4}}, checkpoint)
    (prior / "metrics.json").write_text(json.dumps({"status": "geometry_gate_pass"}))
    result = finetune(data, checkpoint, targets, tmp_path / "training", device="cpu",
                      gpu_seconds=1800, max_epochs=1, batch_size=2)
    assert result["status"] == "conditional_minimum_not_met"
    assert not (tmp_path / "training" / "checkpoint_best.pt").exists()
