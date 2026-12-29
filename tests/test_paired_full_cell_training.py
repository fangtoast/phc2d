import numpy as np
import pytest

from phc2d.query.paired_full_cell_training import backbone_fingerprint, target_statistics, weighted_microbatches


def test_statistics_share_values_across_wavevectors():
    labels = np.array([[[1, 3], [3, 7]], [[5, 11], [7, 15]]], dtype=np.float32)
    mean, std = target_statistics(labels)
    np.testing.assert_allclose(mean, [4, 9])
    np.testing.assert_allclose(std, labels.std(axis=(0, 1)))


def test_microbatch_weights_cover_partial_final_batch():
    batches = list(weighted_microbatches(10, 6, 4))
    assert [(p.start, p.stop) for group in batches for p, _ in group] == [(0, 4), (4, 6), (6, 10)]
    np.testing.assert_allclose([sum(w for _, w in group) for group in batches], [1, 1])
    with pytest.raises(ValueError):
        list(weighted_microbatches(10, 4, 5))


def test_fingerprint_ignores_heads_but_tracks_backbone():
    torch = pytest.importorskip('torch')
    a = {'lift.weight': torch.tensor([1.0]), 'head.weight': torch.tensor([2.0])}
    b = {'lift.weight': torch.tensor([1.0]), 'head.weight': torch.tensor([7.0])}
    assert backbone_fingerprint(a) == backbone_fingerprint(b)
    b['lift.weight'] = torch.tensor([2.0])
    assert backbone_fingerprint(a) != backbone_fingerprint(b)
