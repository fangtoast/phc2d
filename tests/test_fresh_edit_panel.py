"""No physical labels needed to check the new-family selection protocol."""
from hashlib import sha256

import numpy as np
import pytest

from phc2d.data.periodic_geometry import independent_periodic_field
from phc2d.workflows.inverse.design_diagnostics.fresh_edit_panel import audit, candidates, ordered


@pytest.mark.parametrize("label, expected", [
    ("hit", [1, 2]), ("near", [3, 4, 1, 2, 0]), ("outside", [0]), ("closed", [4]),
])
def test_strata_and_ties(label, expected):
    edges = np.array([[1.0, 1.5], [.25, .75], [.25, .75], [.5, .75], [.625, .375]])
    np.testing.assert_array_equal(ordered(edges, .5, label), expected)


def test_missing_stratum_never_falls_back():
    assert not len(ordered(np.array([[.6, .7], [.7, .5]]), .5, "hit"))
    with pytest.raises(ValueError, match="nonfinite"):
        ordered(np.array([[.6, np.nan]]), .5, "near")


def test_audit_reconstructs_geometry_and_rejects_shifted_rotated_child():
    seed = 2026121410928
    parent = independent_periodic_field(seed, 64)[0].astype(np.uint8)
    cells = candidates(parent, 8, False)
    assert len(cells) in (3, 5)
    np.testing.assert_array_equal((cells[1:] != cells[0]).sum((1, 2)), 8)
    roster = [dict(seed=seed, add=False, pixels=8, first=0, count=len(cells),
                   sha256=[sha256(x.tobytes()).hexdigest() for x in cells])]
    cfg = dict(sample_count=1, exclusion_fraction=.01)
    result = audit(cells, roster, cfg, np.zeros_like(cells[:1]))
    assert result["cross_group_matches"] == 0 and result["max_pixels"] == 40
    near = np.roll(np.rot90(cells[-1]), 8, axis=1)
    near[0, 0] ^= 1
    with pytest.raises(ValueError, match="cross-group"):
        audit(cells, roster, cfg, near[None])
    with pytest.raises(ValueError, match="unassigned"):
        audit(np.concatenate([cells, np.zeros_like(cells[:1])]), roster, cfg, np.zeros_like(cells[:1]))
