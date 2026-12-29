import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.band_sampling import BandSampler
from phc2d.workflows.inverse.design_diagnostics.online_children import branch_measure


def test_branch_order_and_child_observations_do_not_change_parent():
    axis = np.arange(-8, 8) / 16
    k = np.stack(np.meshgrid(axis, axis), axis=-1).reshape(-1, 2)
    rng = np.random.default_rng(115)
    training = rng.normal(size=(10, len(k), 2))
    cfg = dict(extra=24, batch=8, length=.1, noise=.001, residual_sd=.1, beta=1.5, separation=.05)
    sampler = BandSampler(k, np.arange(0, 256, 4), training, cfg)
    # Construct an inversion-closed base with four fixed points and 40 pairs.
    extra = [r for r in sampler.reps if r != sampler.opposite[r]][:40]
    fixed = np.flatnonzero(sampler.opposite == np.arange(len(k)))
    sampler = BandSampler(k, np.r_[fixed, extra, sampler.opposite[extra]], training, cfg)
    spectra = rng.normal(size=(3, len(k), 10))
    runs = []
    for first in ("parent", "children"):
        clock = [0.]
        def solve(geometries, ids):
            clock[0] += 3. if len(geometries) == 2 else 2.
            return spectra[list(geometries)][:, ids], 2.*len(ids)*len(geometries)
        data, summary = branch_measure(sampler, solve, first, 0., lambda: clock[0])
        assert summary["shared"] == 4. and summary["children"] == 3.
        assert summary["parent"] == 4. and summary["total_ratio"] == 7/8
        assert summary["cpu_ratio"] == 1.
        assert set(data["child_ids"]).issubset(data["parent_ids"][:52])
        runs.append(data)
        spectra[1:] += 10
    for key in ("parent_ids", "parent_bands", "child_ids"):
        np.testing.assert_array_equal(runs[0][key], runs[1][key])
    np.testing.assert_allclose(runs[1]["child_bands"]-runs[0]["child_bands"], 10.)
    with pytest.raises(ValueError, match="invalid first branch"):
        branch_measure(sampler, solve, "other", 0.)


def test_reordering_preserves_network_keep_and_uses_fresh_child_ranking():
    from phc2d.workflows.inverse.design_diagnostics.online_child_scores import decisions

    pred = np.array([[[[3., 0.], [1., 1.], [0., 2.]]]])
    obs = np.array([[[0., 0.], [5., 4.], [1., 3.]]])
    result = decisions({"m/live52": pred, "m/live68": pred, "m/control52": pred}, obs)
    assert len(result) == 4
    np.testing.assert_array_equal(result["m/parent52"], [[[0, 2]]])
    np.testing.assert_array_equal(result["m/reorder8"], [[[0, 1]]])
    np.testing.assert_array_equal(result["direct8"], [[[1, 1]]])
