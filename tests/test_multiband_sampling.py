"""Check frozen multi-band sampling identity and per-target artifacts.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import json

import numpy as np
import pytest


def test_generates_each_frozen_target_with_trajectory(monkeypatch, tmp_path):
    torch = pytest.importorskip("torch")
    from phc2d.inverse.generative import band_sampling as sampling

    class FakeModule:
        def load_state_dict(self, state):
            pass
        def eval(self):
            pass

    class FakeModel:
        def __init__(self, config):
            self.module = FakeModule()
        def to(self, device):
            return self

    class FakeSampler:
        def __init__(self, scheduler):
            pass
        def sample(self, *, condition, num_samples, trajectory_callback, **kwargs):
            result = torch.ones((num_samples, 1, 8, 8))
            if trajectory_callback:
                trajectory_callback(300, result)
                trajectory_callback(0, result)
            return result

    monkeypatch.setattr(sampling, "DiffusionModel", FakeModel)
    monkeypatch.setattr(sampling, "DiffusionSampler", FakeSampler)
    checkpoint = tmp_path / "model.pt"
    torch.save({"config": {"model": {"condition_dim": 13}, "num_train_timesteps": 300,
                           "dataset_sha256": "test-dataset"},
                "state_dict": {}}, checkpoint)
    targets = tmp_path / "targets.json"
    targets.write_text(json.dumps({"status": "frozen", "dataset_sha256": "test-dataset",
                                   "target_frequencies": [.2, .3, .4, .57, .6, .7, .8, .9, 1.0]}))
    output = tmp_path / "samples"
    result = sampling.sample_candidates(checkpoint, targets, output, device="cpu",
                                        gpu_seconds=60, count=4, batch_size=2)
    assert result["status"] == "sampling_complete"
    assert result["completed_lower_bands"] == list(range(1, 10))
    with np.load(output / "b4_b5" / "samples.npz") as data:
        assert data["target_frequency"] == .57
        assert data["binary_mask"].shape == (4, 8, 8)
        assert np.allclose(data["epsilon_grid"], 8.9)
    assert (output / "b4_b5" / "trajectory.png").exists()


def test_sampling_accepts_pair_without_frequency(monkeypatch):
    torch = pytest.importorskip("torch")
    from phc2d.data.target_specs import InverseTargetSpec
    from phc2d.inverse.generative import band_sampling as sampling
    seen = []
    class FakeSampler:
        def __init__(self, scheduler):
            pass
        def sample(self, *, condition, **kwargs):
            seen.append(condition)
            return condition
    monkeypatch.setattr(sampling, "DiffusionSampler", FakeSampler)
    target = InverseTargetSpec(target_id="pair", objective_type="maximize_complete_gap",
                               band_indices=(2, 3))
    result = sampling.sample_conditioned_batch(None, None, target, num_bands=10,
                                                num_samples=3, seed=1, device="cpu")
    assert torch.all(result[:, 1] == 1)
    assert torch.all(result[:, 9:] == 0)
