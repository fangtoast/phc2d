"""Selection of near-closure targets without any model-derived ranking."""
import numpy as np
import pytest

from phc2d.workflows.physics.query_reference import select_band


def test_reference_selects_closest_nonfirst_band_pair():
    coarse = np.array([[0.0, 1.0, 1.8, 2.1], [0.1, 1.1, 1.9, 2.1]])
    assert select_band(coarse) == 3


def test_reference_rejects_nonfinite_or_insufficient_bands():
    with pytest.raises(ValueError):
        select_band([[0, 1]])
    with pytest.raises(ValueError):
        select_band([[0, 1, float('nan')]])
