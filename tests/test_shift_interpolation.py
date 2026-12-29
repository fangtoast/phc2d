import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.shift_interpolation import decide, estimate


def test_idw_preserves_observations_and_exact_constant_shift():
    k = np.random.default_rng(1).uniform(.01, .49, size=(52, 2))
    p = k + [0., 1.]
    slots = np.arange(0, 48, 6)
    y = p[slots]+[.25, -.125]
    prediction = estimate(p, k, slots, y)
    for v in prediction.values():
        np.testing.assert_array_equal(v[slots], y)
    for key in ("shift", "constant"):
        np.testing.assert_allclose(prediction[key], p+[.25, -.125], atol=1e-14)
    np.testing.assert_array_equal(prediction["ordinary"].max(0), y.max(0))
    k[51] = -k[0]
    with pytest.raises(ValueError):
        estimate(p, k, slots, y)


def test_no_access_to_hidden_arms_and_reject_invalid_masks():
    k = np.random.default_rng(3).uniform(.01, .49, size=(52, 2))
    observed = np.full((3, 2, 8, 2), np.nan)
    observed[0, 0] = [.125, .875]
    x = dict(targets=np.full((3, 1), .5), plan=np.tile(np.arange(52), (3, 1)),
             points=np.tile(np.arange(8), (3, 1)), parent=np.tile([.25, .75], (3, 52, 1)),
             values=observed, matched=np.array([True, False, True]), skip=np.array([False, False, True]),
             clean=np.ones((3, 3), bool))
    x["clean"][0, 2] = False
    enabled = np.array([[True, False], [False, False], [False, False]])
    choices, _ = decide(x, enabled, k)
    for v in choices.values():
        np.testing.assert_array_equal(v, [1, 0, 0])
    with pytest.raises(ValueError, match='ineligible measurement'):
        decide(x, ~enabled, k)
    x["points"][0, 2] = 60
    with pytest.raises(ValueError):
        decide(x, enabled, k)
