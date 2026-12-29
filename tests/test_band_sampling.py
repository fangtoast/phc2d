import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.band_sampling import BandSampler, partners


def grid():
    axis = np.arange(-4, 4)/8.
    return np.stack(np.meshgrid(axis, axis), axis=-1).reshape(-1, 2)


def sampler():
    k = grid()
    train = np.random.default_rng(904).normal(size=(10, len(k), 2))
    cfg = dict(length=.1, residual_sd=.1, noise=.001, batch=4, extra=8, beta=1.5, separation=.14)
    return BandSampler(k, np.arange(0, 64, 2), train, cfg)


def test_closed_grid_and_self_mapped_anchors():
    k = grid()
    opp = partners(k)
    assert (opp == np.arange(len(k))).sum() == 4
    with pytest.raises(ValueError):
        partners(k[2:])
    with pytest.raises(ValueError):
        partners(np.vstack([k, k[:1]+1]))


@pytest.mark.parametrize("arm", ["adaptive", "farthest", "historical", "mirror", "original"])
def test_observer_cost_and_independence_of_unqueried_data(arm):
    s = sampler()
    values = np.random.default_rng(445).uniform(size=(64, 2))
    seen = []
    def read(idx):
        seen.append(idx.copy())
        return values[idx]
    first = s.query(arm, read)
    ids, full, expanded = first
    np.testing.assert_array_equal(ids, np.concatenate(seen))
    assert len(ids) == len(set(ids)) == dict(original=32, mirror=18).get(arm, 26)
    if arm == "adaptive":
        assert list(map(len, seen)) == [18, 4, 4]
    np.testing.assert_array_equal(full[:32], s.support)
    assert len(full) == len(set(full))
    for i in ids:
        np.testing.assert_array_equal(expanded[list(full).index(i)], values[i])
        if arm != "original":
            np.testing.assert_array_equal(expanded[list(full).index(s.opposite[i])], values[i])
    values[np.setdiff1d(np.arange(64), ids)] = np.nan
    for a, b in zip(first, s.query(arm, read), strict=True):
        np.testing.assert_array_equal(a, b)


def test_fixed_policies_are_data_independent():
    s = sampler()
    for arm in ("farthest", "historical"):
        ids = [s.query(arm, lambda ix: np.full((len(ix), 2), value))[0] for value in (2., 100.)]
        np.testing.assert_array_equal(*ids)
    rng = np.random.default_rng(43)
    plans = {tuple(s.query("adaptive", lambda ix: rng.normal(size=(len(ix), 2)))[0]) for _ in range(4)}
    assert len(plans) > 1


def test_orbit_distance_and_budget_failure():
    s = sampler()
    assert np.allclose(s.distance, s.distance.T)
    assert np.allclose(np.diag(s.distance), 0.)
    with pytest.raises(ValueError, match="budget"):
        BandSampler(grid(), s.support, None, dict(s.cfg, extra=21))


def test_diagnostic_uses_confirmed_labels_and_preserves_uncertainty():
    from phc2d.workflows.inverse.design_diagnostics.sampling_replay import diagnostic

    labels = dict(targets=np.array([1., 2.]), margin=np.array([[[-.4, .4]], [[-.1, .1]]]),
                  error=np.array([[.1], [.1]]), edges=np.array([[[1.4, 2.4]], [[1.1, 2.1]]]))
    report = diagnostic(np.array([[.7, 1.4], [.7, 1.4]]), labels)
    assert report["positive_on_miss"] == report["negative_on_hit"] == 1


def test_equal_triplets_score_individual_votes_before_averaging_loss():
    from phc2d.workflows.inverse.design_diagnostics.sampling_replay import summarize

    m = np.array([[[1., -2.], [-1., 1.], [-2., -1.]]]*3)
    labels = dict(margin=m, error=np.zeros((3, 3)))
    scores = {"siamese/"+a: np.repeat(m[None], 9, axis=0)
              for a in ("original", "adaptive", "historical", "mirror", "farthest")}
    scores["siamese/adaptive"][:3, :, 0] += 5
    cfg = dict(methods=["siamese"], primary="siamese/adaptive_minus_farthest",
               bootstrap=dict(draws=100, seed=17))
    report, acts = summarize(scores, labels, np.arange(3), cfg)
    assert report["primary"]["by_group"] == [1.5, 0., 0.]
    assert report["primary"]["difference"] == pytest.approx(.5)
    assert report["methods"]["siamese/adaptive"]["missed_repair_keep"] == [3, 0, 0]
    assert np.array(acts["siamese/adaptive"]).shape == (3, 3, 2)


def test_transfer_keeps_unresolved_out_of_denominator_and_grid_separate():
    from phc2d.workflows.inverse.design_diagnostics.sampling_transfer import panel_stats

    e = np.array([[[1.1, 2.2], [.8, 2.2], [1.3, 2.4]]]*2)
    scores = {f"a/net/{arm}": np.zeros((3, 2, 3, 2))
              for arm in ("adaptive", "original", "farthest", "historical")}
    scores["a/net/adaptive"][:, 0, 1, 0] = 3.
    kw = dict(targets=np.array([1., 2.]), bootstrap=dict(draws=20, seed=81))
    ok = np.array([[True, True, True], [True, True, False]])
    report, _ = panel_stats(scores, (e, np.zeros((2, 3)), ok), **kw)
    row = report["methods"]["a/net/adaptive"]
    assert report["valid"] == 1 and report["excluded"] == [1]
    assert row["repaired"] == row["repairable"] == row["retained"] == 1
    np.testing.assert_allclose(row["vs_farthest"]["interval"], [-.15, -.15])
    grid, _ = panel_stats(scores, (e, None, None), **kw)
    assert grid["valid"] == 2 and "repaired" not in grid["methods"]["a/net/adaptive"]
