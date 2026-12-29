import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.band_sampling import BandSampler
from phc2d.workflows.inverse.design_diagnostics.query_budget import (
    expand, paired, select, summarize,
)


def test_replay_is_independent_of_future_measurements_and_batch_count():
    axis = np.arange(-4, 4) / 8
    k = np.stack(np.meshgrid(axis, axis), axis=-1).reshape(-1, 2)
    cfg = dict(length=.1, residual_sd=.1, noise=.001, batch=4, extra=8, beta=1.5, separation=.14)
    rng = np.random.default_rng(41)
    rows = rng.normal(size=(4, 64, 2))
    train = rng.normal(size=(10, 64, 2))
    long = BandSampler(k, np.arange(0, 64, 2), train, cfg)
    short = BandSampler(k, long.support, train, dict(cfg, extra=4))
    for arm in ("adaptive", "farthest"):
        trace = select(long, rows, arm)
        prefix = trace[:, :-4]
        censored = np.full_like(rows, np.nan)
        for i, plan in enumerate(prefix):
            censored[i, plan] = rows[i, plan]
            full, cols = expand(short, plan)
            assert len(full) == 2*len(plan)-4
            assert np.isfinite(censored[i, plan][cols]).all()
            assert set(full) == set(plan) | set(long.opposite[plan])
        np.testing.assert_array_equal(select(short, censored, arm), prefix)
        with pytest.raises(ValueError, match="duplicate"):
            expand(long, np.append(prefix[0], prefix[0, -1]))
        with pytest.raises(ValueError, match="starting"):
            expand(long, prefix[0][::-1])


def test_sign_and_interval_gate_use_intact_seed_groups():
    x = -np.ones((3, 2, 2))
    samples = np.array([[0, 0], [1, 1], [1, 0]])
    assert paired(x, samples)["passes"]
    x[0] = 0
    row = paired(x, samples)
    assert row["interval"] == pytest.approx([-2/3, -2/3])
    assert row["groups"] == [0, -1, -1]
    assert not row["passes"]


def test_budget_report_excludes_incomplete_triples_and_retains_all_actions():
    cfg = dict(primary=["kernel52", "farthest52"], prefixes=[52], bootstrap=dict(seed=12, draws=32))
    policies = ["known","kernel52","adaptive52","farthest52","kernel60","farthest60",
                "kernel68","farthest68","kernel60x16","kernel84x20","kernel84x40","kernel84"]
    scores = {"model/"+k: np.zeros((1, 3, 3, 2)) for k in policies}
    labels = dict(edges=np.array([[[1.1, 2.3], [.9, 2.3], [1.5, 2.5]]]*3),
                  targets=np.array([1., 2.]), error=np.zeros((3, 3)))
    scores["model/kernel52"][0, :2, 1, 0] = 1
    scores["model/known"][0, 1, 1, 0] = 1
    stats, actions = summarize(scores, labels, np.array([True, False, True]), cfg)
    row = stats["methods"]["model/kernel52"]
    assert row["mismatches"] == row["families"] == 1
    assert row["decisions"] == 4 and row["repaired"] == [1]
    assert actions["model/kernel52"].shape == (1, 3, 2)
    assert stats["comparisons"]["model/kernel52_minus_farthest52"]["difference"] == pytest.approx(-.05)
    del labels["error"]
    stats, _ = summarize(scores, labels, np.ones(3, bool), cfg)
    assert "repaired" not in stats["methods"]["model/kernel52"]


def test_zero_innovation_keeps_variance_updates_without_target_values():
    from phc2d.workflows.inverse.design_diagnostics.fixed_history import no_feedback

    axis = np.arange(-4, 4) / 8
    k = np.stack(np.meshgrid(axis, axis), axis=-1).reshape(-1, 2)
    cfg = dict(length=.1, residual_sd=.1, noise=.001, batch=4, extra=8, beta=1.5, separation=.14)
    train = np.random.default_rng(41).normal(size=(10, 64, 2))
    sampler = BandSampler(k, np.arange(0, 64, 2), train, cfg)
    used = list(sampler.base)
    for _ in range(2):
        c = sampler.cov[:, :, used]
        sub = c[:, used, :] + cfg["noise"]**2 * np.eye(len(used))
        var = np.diagonal(sampler.cov - c @ np.linalg.solve(sub, c.transpose(0, 2, 1)),
                          axis1=1, axis2=2)
        score = sampler.mean + cfg["beta"] * np.sqrt(np.maximum(0., var.T))
        used.extend(sampler._batch(score, used))
    np.testing.assert_array_equal(no_feedback(sampler), sampler.reps[used])
