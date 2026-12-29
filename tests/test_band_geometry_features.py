import numpy as np
import pytest

from phc2d.inverse.generative.geometry_diagnostics import band_geometry_features


def test_torus_geometry_and_harmonics():
    a = np.ones((8, 8), dtype=bool)
    a[0, [0, -1]] = False
    result = band_geometry_features(a)
    assert result["air"] == 2 / 64
    assert result["void_components"] == 1
    assert result["boundary"] == 6 / 8
    assert result["s11"] == pytest.approx(2 * np.cos(np.pi / 8) / 64)
    for grid in (np.rot90(a), a[:, ::-1], np.roll(a, 3, axis=0)):
        assert band_geometry_features(grid) == pytest.approx(result)


def test_geometry_contract():
    assert band_geometry_features(np.ones((9, 9)))["largest_void_share"] == 0
    for invalid in (np.zeros((5, 6)), np.ones((6, 6)) * 2, np.zeros((4, 4))):
        with pytest.raises(ValueError):
            band_geometry_features(invalid)
