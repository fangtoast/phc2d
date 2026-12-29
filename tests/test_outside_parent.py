import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.band_sampling import BandSampler
from phc2d.workflows.inverse.design_diagnostics.outside_parent import proposals, scores


def setup_sampler():
    axis = np.arange(-4, 4)/8
    k = np.stack(np.meshgrid(axis, axis), axis=-1).reshape(-1, 2)
    train = np.random.default_rng(15).normal(size=(11, len(k), 2))
    cfg = dict(length=.1, residual_sd=.1, noise=.001, batch=4, extra=8, beta=1.5, separation=.14)
    s = BandSampler(k, np.arange(0, 64, 2), train, cfg)
    return s, s.reps[s.base], train[0, s.reps[s.base]]


def test_no_inverted_or_duplicate_sites_and_unchanged_prior():
    s, sites, y = setup_sampler()
    original = sites.copy()
    a = proposals(s, sites, y, sites[:4])
    assert set(a) == {"ucb", "mean", "far"}
    for result in a.values():
        assert len(set(result)) == 4
        assert not (set(result) & (set(sites) | set(s.opposite[sites])))
    np.testing.assert_array_equal(sites, original)
    assert s.cfg["beta"] == 1.5
    expected = s._batch(s._scores(list(s.base), y), list(s.base))
    np.testing.assert_array_equal(a["ucb"], s.reps[expected])


def test_bad_prefix_and_observations_rejected():
    s, sites, y = setup_sampler()
    with pytest.raises(ValueError):
        proposals(s, sites[::-1], y[::-1], sites[:4])
    with pytest.raises(ValueError):
        proposals(s, sites, y*np.nan, sites[:4])


def test_packed_scores_obey_skip_and_ties():
    p = np.tile([.1, .9], (3, 3, 1))
    enabled = np.array([[True, True], [False, False], [False, True]])
    obs = np.array([[[.1, .9]], [[.1, .9]], [[0., 1.]]])
    s = scores(p, np.full(3, .5), enabled, obs)
    np.testing.assert_array_equal(s.argmax(1), [0, 0, 2])
    assert np.isneginf(s[:, 1:][~enabled]).all()
    with pytest.raises(ValueError):
        scores(p, np.full(3, .5), enabled, obs[:2])