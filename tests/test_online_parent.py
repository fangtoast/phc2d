from time import perf_counter

import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.band_sampling import BandSampler
from phc2d.workflows.inverse.design_diagnostics.online_parent import measure, summary


def test_measure_only_passes_live_band_pair():
    x = np.arange(-4, 4) / 8
    k = np.stack(np.meshgrid(x, x), axis=-1).reshape(-1, 2)
    cfg = dict(length=.1, residual_sd=.1, noise=.001, batch=4, extra=8, beta=1.5, separation=.14)
    rng = np.random.default_rng(25)
    train = rng.normal(size=(10, 64, 2))
    sampler = BandSampler(k, np.arange(0, 64, 2), train, cfg)
    bands = rng.normal(size=(64, 10)).astype(np.float32)
    for arm in ("original", "adaptive"):
        order = []
        def solve(idx):
            order.extend(idx)
            return bands[idx], 2.
        plan, values, log = measure(sampler, arm, solve, perf_counter())
        expected = sampler.query(arm, lambda ids: bands[ids, 7:9])[0]
        np.testing.assert_array_equal(plan, expected)
        np.testing.assert_array_equal(order, expected)
        np.testing.assert_array_equal(values, bands[plan])
        assert log[-1]["cpu"] == (6 if arm == "adaptive" else 2)
    with pytest.raises(ValueError, match="incomplete"):
        measure(sampler, "adaptive", lambda ids: (np.full((len(ids), 10), np.nan), 1), perf_counter())


def test_wall_is_a_ratio_within_each_parent():
    rows = {}
    for i, t in enumerate([1., 3., 10.]):
        rows[f"{i}_original"] = dict(batches=[dict(points=84, wall=t, cpu=3*t)])
        rows[f"{i}_adaptive"] = dict(batches=[dict(points=68, wall=1., cpu=2.),
                                             dict(points=84, wall=2., cpu=5.)])
    data = summary(rows, [0, 1, 2], [68, 84])
    assert data[68]["median_wall"] == 1/3
    assert data[84]["median_cpu"] == 5/9


def test_feedback_trace_rejects_reordered_measurements():
    from phc2d.workflows.inverse.design_diagnostics.online_comparison import verify_trace

    class Recorded:
        opposite = np.arange(100)
        def query(self, arm, observe):
            points = np.arange(84)
            np.testing.assert_array_equal(observe(points), np.ones((84, 2)))
            return (points,)

    bands = np.ones((84, 10))
    masked = verify_trace(Recorded(), "adaptive", np.arange(84), bands)
    assert np.isnan(masked[84:]).all()
    with pytest.raises(AssertionError):
        verify_trace(Recorded(), "adaptive", np.arange(84)[::-1], bands)


def test_six_models_share_denominator_but_retain_disagreement():
    from phc2d.workflows.inverse.design_diagnostics.online_comparison import compare

    archive, scores = {}, {}
    for i in range(6):
        ref = np.zeros((3, 1, 3, 2))
        ref[:, :, 0] = 1
        key = str(i)+"/adaptive68"
        scores[key+"_control"] = ref
        scores[key] = ref.copy()
        scores[key][:, 0, 1, 0] = 2
        archive["scores/"+key] = ref[:1]
        archive["scores/"+str(i)+"/known"] = ref[:1]
    result = compare(scores, {}, archive, np.array([0]), "adaptive68")
    assert sum(v["count"] for v in result.values()) == 12
    assert sum(v["vs_archive"] for v in result.values()) == 6
    assert sum(v["vs_full"] for v in result.values()) == 6
