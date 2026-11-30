"""DDPM pilot training and sampling contract tests.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import numpy as np
import pytest
import yaml

from phc2d.inverse.generative.diffusion import NoiseScheduler
from phc2d.inverse.generative.diffusion_prior import sample, train

torch = pytest.importorskip("torch")


def test_cosine_schedule_and_training_checkpoint_roundtrip(tmp_path):
    scheduler = NoiseScheduler(num_train_timesteps=4, schedule="cosine", torch=torch)
    assert bool(torch.all(scheduler.betas > 0))
    assert bool(torch.all(scheduler.betas < 1))
    data_path = tmp_path / "geometry.npz"
    rng = np.random.default_rng(4)
    np.savez(data_path, binary_mask=rng.integers(0, 2, (6, 8, 8), dtype=np.uint8), idx_train=np.arange(4), idx_val=np.arange(4, 6))
    config = {"model": {"input_shape": [1, 8, 8], "condition_dim": 1, "base_channels": 4, "depth": 1, "time_embedding_dim": 16}, "diffusion": {"num_train_timesteps": 2, "schedule": "cosine"}, "training": {"seed": 17, "epochs": 1, "batch_size": 2, "learning_rate": 0.0002, "device": "cpu"}}
    config_path = tmp_path / "config.yaml"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    checkpoint = train(config_path, data_path, tmp_path / "run")
    assert train(config_path, data_path, tmp_path / "run", resume=True) == checkpoint
    sample(checkpoint, tmp_path / "a.npz", 2, 19, "cpu", batch_size=1)
    sample(checkpoint, tmp_path / "b.npz", 2, 19, "cpu", batch_size=1)
    with np.load(tmp_path / "a.npz") as first, np.load(tmp_path / "b.npz") as second:
        assert first["binary_mask"].shape == (2, 8, 8)
        assert first["batch_seed"].tolist() == [19, 20]
        assert np.array_equal(first["raw"], second["raw"])
        raw = first["raw"].copy()
    first_part = tmp_path / "a.npz.parts" / "batch_00000.npy"
    written = first_part.stat().st_mtime_ns
    (tmp_path / "a.npz").unlink()
    sample(checkpoint, tmp_path / "a.npz", 2, 19, "cpu", batch_size=1)
    assert first_part.stat().st_mtime_ns == written
    with np.load(tmp_path / "a.npz") as restored:
        assert np.array_equal(raw, restored["raw"])


def test_cosine_posterior_clips_x0_and_recovers_exact_x0_at_final_step():
    scheduler = NoiseScheduler(num_train_timesteps=1000, schedule="cosine", torch=torch)
    timestep = torch.tensor([0, 0], dtype=torch.long)
    sample = torch.tensor([[[[3.0]]], [[[-3.0]]]])
    prediction = torch.zeros_like(sample)
    result = scheduler.step(prediction, timestep, sample, clip_x0=True, variance_type="posterior")
    assert torch.allclose(result, torch.tensor([[[[1.0]]], [[[-1.0]]]]), atol=2e-4)
    x0 = torch.tensor([[[[0.5]]], [[[-0.5]]]])
    noise = torch.tensor([[[[0.25]]], [[[0.75]]]])
    noised, _ = scheduler.q_sample(x0, timestep, noise)
    recovered = scheduler.step(noise, timestep, noised, clip_x0=True, variance_type="posterior")
    assert torch.allclose(recovered, x0, atol=2e-4)


def test_clipped_posterior_matches_closed_form_at_intermediate_step():
    scheduler = NoiseScheduler(num_train_timesteps=20, schedule="cosine", torch=torch)
    timestep = torch.tensor([10])
    sample = torch.tensor([[[[0.7]]]])
    predicted_noise = torch.tensor([[[[0.2]]]])
    alpha = scheduler.alphas[10]
    alpha_bar = scheduler.alpha_bars[10]
    previous = scheduler.alpha_bars[9]
    beta = scheduler.betas[10]
    x0 = ((sample - torch.sqrt(1 - alpha_bar) * predicted_noise) / torch.sqrt(alpha_bar)).clamp(-1, 1)
    mean = (torch.sqrt(previous) * beta * x0 + torch.sqrt(alpha) * (1 - previous) * sample) / (1 - alpha_bar)
    variance = beta * (1 - previous) / (1 - alpha_bar)
    expected_noise = torch.randn(sample.shape, generator=torch.Generator().manual_seed(31))
    actual = scheduler.step(predicted_noise, timestep, sample, generator=torch.Generator().manual_seed(31),
                            clip_x0=True, variance_type="posterior")
    assert torch.allclose(actual, mean + torch.sqrt(variance) * expected_noise, atol=1e-6)
