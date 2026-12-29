import numpy as np
import pytest

from phc2d.inverse.local_edits import matched_boundaries
from phc2d.workflows.inverse.design_diagnostics.edit_direction import cross


@pytest.mark.parametrize("add", [True, False])
def test_same_area_crossed_directions(add):
    x = np.zeros((64, 64), dtype=np.uint8)
    x[:4, :7] = 1
    x[21:52, 20:45] = 1
    original = np.stack([c[0] for c in matched_boundaries(x, 8, add=add)])
    cells = cross(x, original, add, 8)
    diff = cells[1:].astype(int)-x
    np.testing.assert_array_equal(np.abs(diff).sum((1, 2)), [8]*4)
    np.testing.assert_array_equal(diff.sum((1, 2)), np.array([8, 8, -8, -8])*(1 if add else -1))
    with pytest.raises(ValueError, match="source pair"):
        cross(x, original[::-1], add, 8)


def test_unavailable_pair_does_not_drop_family():
    with pytest.raises(ValueError, match="incomplete"):
        cross(np.zeros((64, 64), np.uint8), [], True, 8)
