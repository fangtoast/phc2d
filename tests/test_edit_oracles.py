"""Single-stage counterfactuals on archived, fixed B8 decisions."""
from itertools import product

import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.edit_oracles import corrections


def test_single_repairs_can_overlap_or_require_both():
    m = np.array([[3, 1, 4], [2, 1, 4], [1, 2, 3], [3, 2, 1]], float)
    scores = np.array([[1, 3, 2], [2, 2, 2], [3, 1, 2], [1, 2, 2]])
    out = corrections(m, np.zeros_like(m), scores, np.ones(len(m), bool))
    np.testing.assert_array_equal(out["action"], [1, 0, 0, 1])
    np.testing.assert_array_equal(out["preferred"], [1, 1, 2, 1])
    np.testing.assert_array_equal(out["regret"], [3, 2, 2, 1])
    np.testing.assert_array_equal(out["rank_gain"], [3, 0, 0, 0])
    np.testing.assert_array_equal(out["gate_gain"], [2, 0, 2, 1])
    for name in ("lower", "delta", "upper"):
        np.testing.assert_array_equal(out[name], [1, 0, -2, -1])


def test_error_envelope_includes_interior_and_is_attainable():
    rng = np.random.default_rng(4876)
    m, e, s = rng.normal(size=(90, 3)), rng.random((90, 3)), rng.normal(size=(90, 3))
    out = corrections(m, e, s, np.ones(len(m), bool))
    for i, (mean, err, score) in enumerate(zip(m, e, s)):
        choice = max(range(3), key=score.__getitem__)
        preferred = max((1, 2), key=score.__getitem__)
        differences = []
        for step in product((-1, -.5, 0, .5, 1), repeat=3):
            x = mean + err * step
            differences.append((max(x[1:]) if choice else x[0]) - max(x[0], x[preferred]))
        assert out["lower"][i] == min(differences)
        assert out["upper"][i] == max(differences)


def test_unmatched_is_one_parent_even_with_uncertainty():
    only = np.ones((1, 3))
    matched = np.array([False])
    out = corrections(only, only, only, matched)
    assert out["lower"][0] == out["upper"][0] == 0
    with pytest.raises(ValueError, match="duplicate"):
        corrections(np.array([[1., 1., 2.]]), only, only, matched)
    with pytest.raises(ValueError, match="invalid"):
        corrections(only, -only, only, matched)
