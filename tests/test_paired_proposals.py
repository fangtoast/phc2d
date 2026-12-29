"""Geometry and two-target proposal contract for the open development pilot."""
from itertools import product

import numpy as np
import pytest

from phc2d.inverse.local_edits import matched_boundaries
from phc2d.workflows.inverse.design_diagnostics.paired_proposals import choose, distance, patches, pool


@pytest.mark.parametrize("add", [True, False])
def test_periodic_candidates_keep_the_same_dose_and_anchors(add):
    cell = np.zeros((64, 64), np.uint8)
    cell[:, :3] = 1
    cell[:, 23:42] = 1
    bank, centers = patches(cell, 16, add, 16)
    anchors = matched_boundaries(cell, 16, add=add)
    np.testing.assert_array_equal(bank[:2], [anchors[1][0], anchors[0][0]])
    assert len(np.unique(bank, axis=0)) == len(centers) == 18
    for child, p in zip(bank, centers, strict=True):
        pixels = np.argwhere(child != cell)
        assert len(pixels) == 16 and distance(pixels, p, cell.shape).max() < 64
        assert np.all(child[child != cell] == int(add))
    assert distance(np.array([[0, 0]]), [63, 63], cell.shape)[0] == 2


def test_reject_incorrect_original_and_missing_direction():
    cell = np.zeros((64, 64), np.uint8)
    with pytest.raises(ValueError, match="anchors"):
        patches(cell, 16, True, 16)
    cell[:, :3] = 1
    cell[:, 23:42] = 1
    with pytest.raises(AssertionError):
        pool(np.stack([cell]*5), 16, False, 2)


def test_shared_pair_objective_matches_enumeration():
    scores = np.random.default_rng(155).normal(size=(3, 37, 2))
    worst, mean, gain = choose(scores)
    direct = np.zeros_like(gain)
    for seed, i, j in product(range(3), range(18), range(18)):
        direct[seed, i, j] = np.mean([
            max(scores[seed, [0, 1+i, 19+j], t]) - scores[seed, 0, t] for t in range(2)])
    np.testing.assert_allclose(gain, direct, rtol=0, atol=1e-15)
    assert direct.min(0)[tuple(worst)] == direct.min(0).max()
    assert direct.mean(0)[tuple(mean)] == direct.mean(0).max()


def test_parent_option_seed_disagreement_and_ties():
    scores = np.zeros((3, 5, 2))
    scores[:, 1, 0] = [10, 10, -1]
    scores[:, 2, 0] = 1
    scores[:, 4, 1] = 2
    worst, mean, gain = choose(scores)
    assert list(worst) == [1, 1] and list(mean) == [0, 1]
    assert gain[2, 0, 1] == 1
    assert list(choose(scores*0)[0]) == [0, 0]
    scores[0, 0, 0] = np.nan
    with pytest.raises(ValueError):
        choose(scores)
