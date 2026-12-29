import numpy as np
import pytest

from phc2d.data.periodic_geometry import homometric_tile_pair, periodic_d4_equivalent


def test_strict_homometry_without_rigid_equivalence():
    rng = np.random.default_rng(11)
    x, y = homometric_tile_pair(rng.integers(2, size=(5, 5)), rng.integers(2, size=(4, 4)))
    assert not periodic_d4_equivalent(x, y)
    np.testing.assert_allclose(abs(np.fft.fft2(x)), abs(np.fft.fft2(y)), atol=1e-10)
    for i, j in np.ndindex(x.shape):
        assert (x * np.roll(x, (i, j), (0, 1))).sum() == (y * np.roll(y, (i, j), (0, 1))).sum()
    with pytest.raises(ValueError):
        homometric_tile_pair(x, np.array([[2]]))
