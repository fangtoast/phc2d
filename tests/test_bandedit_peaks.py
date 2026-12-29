"""Independent archive checks with synthetic extrema and repeated coordinates."""

import numpy as np
import pytest

from phc2d.workflows.inverse.bandedit import verify_peaks


def test_last_repeat_and_refined_points_are_separate():
    grid = np.column_stack((np.arange(52) / 200., np.zeros(52)))
    k = np.vstack((grid, grid[0], [-.1, .1]))
    y = np.tile([.7, .9], (len(k), 1))
    y[0, 0], y[52, 0], y[-1, 0] = .76, .72, .77
    result = verify_peaks.replay(k, y, grid, np.arange(52), np.arange(8), .76)
    assert result["common"] == result["parent52"] == result["eight"] == pytest.approx(.04)
    assert result["all_common"] == 0
    assert result["refined"] == pytest.approx(-.01)
    assert result["band"] == 8 and result["dist_common"] == pytest.approx(.1)


def test_inversion_ties_and_invalid_subsets():
    grid = np.column_stack((np.arange(53) / 200., np.zeros(53)))
    k = np.vstack((grid, [-.01, 0.], [.4, .1]))
    y = np.tile([.7, .9], (len(k), 1))
    y[-2:, 1] = .77
    result = verify_peaks.replay(k, y, grid, np.arange(52), np.arange(8), .76)
    assert result["band"] == 9 and result["ties"] == 2 and result["dist_eight"] == 0
    with pytest.raises(ValueError, match="observations"):
        verify_peaks.replay(k, y, grid, np.arange(52), np.arange(45, 53), .76)
    with pytest.raises(ValueError, match="missing common"):
        verify_peaks.replay(k[:-3], y[:-3], grid, np.arange(52), np.arange(8), .76)


def test_corrupt_values_and_missing_file_manifest_fail(tmp_path):
    with pytest.raises(ValueError, match="changed"):
        verify_peaks.compare({"dist_eight": "nan"}, {"dist_eight": .001})
    (tmp_path / "hashes.json").write_text("{}")
    with pytest.raises(ValueError, match="manifest"):
        verify_peaks.verify(tmp_path)
