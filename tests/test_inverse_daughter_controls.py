"""Contracts for lineage-preserving data and band-loss interventions."""
import hashlib

import numpy as np
import pytest
import torch

from phc2d.inverse.generative.verified_diffusion import daughter_replacements, weighted_diffusion_loss


def test_daughters_keep_parent_band_and_certified_frequency(tmp_path):
    archive = tmp_path / 'daughters.npz'
    np.savez_compressed(archive, binary_mask=np.ones((1, 2, 2), dtype=np.uint8),
                        parent_index=np.array([0]), lower=np.array([.51]), upper=np.array([.56]))
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    indices = np.array([0, 0, 1, 0])
    condition = np.zeros((4, 13), dtype=np.float32)
    condition[:, 3] = [1, 1, 1, 0]
    condition[:, 9] = [.54, .59, .54, .54]
    records = [{'split': 'development', 'valid_pairs': [4]}, {'split': 'development', 'valid_pairs': [4]}]
    daughters, choices = daughter_replacements(archive, digest, indices, condition,
                                               np.zeros((2, 2, 2), dtype=np.uint8), records)
    assert daughters.shape == (1, 2, 2)
    assert choices.tolist() == [0, -1, -1, -1]
    with pytest.raises(ValueError, match='hash'):
        daughter_replacements(archive, 'wrong', indices, condition, np.zeros((2, 2, 2)), records)


def test_weighting_changes_only_selected_band_and_identity_at_one():
    prediction = torch.tensor([[[[1.]]], [[[2.]]]])
    noise = torch.zeros_like(prediction)
    condition = torch.tensor([[0., 1.], [1., 0.]])
    assert weighted_diffusion_loss(prediction, noise, condition, pair=2, weight=1, num_pairs=2).item() == 2.5
    assert weighted_diffusion_loss(prediction, noise, condition, pair=2, weight=3, num_pairs=2).item() == 1.75
