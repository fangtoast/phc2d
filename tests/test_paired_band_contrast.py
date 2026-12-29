import numpy as np
import pytest

from phc2d.workflows.inverse.generator_comparison.statistics import paired_band_contrast
from phc2d.workflows.inverse.generator_comparison.aggregate import paired_replay_contrasts


def test_replay_contrasts_pair_shared_draws_even_when_solver_ids_repeat():
    design = dict(targets={4: [.59]}, priors=[8], draws=2, arms=("pwe", "cnn"),
                  seed=7, iterations=100)
    rows = [
        dict(arm=arm, band="4", prior="8", index=str(i), uid="0", target=".59",
             q="0", hit="1", valid=str(i), margin=".01")
        for arm in design["arms"] for i in range(2)
    ]
    rows[2], rows[3] = rows[3], rows[2]
    assert paired_replay_contrasts(rows, **design)["valid"]["ci95"] == [0, 0]
    with pytest.raises(ValueError, match="Missing"):
        paired_replay_contrasts(rows[:-1], **design)
    with pytest.raises(ValueError, match="Duplicate"):
        paired_replay_contrasts(rows[:-1] + [rows[2]], **design)
    for change in (dict(q="-1"), dict(target=".591"), dict(index="2"),
                   dict(arm="other"), dict(margin="0"), dict(margin="nan")):
        with pytest.raises(ValueError):
            paired_replay_contrasts([dict(rows[0], **change), *rows[1:]], **design)


def test_shared_noise_and_prior_cancel_across_bands():
    x = np.arange(30).reshape(1, 2, 3, 5)
    x = np.concatenate([x, -x], axis=0)
    y = np.full_like(x, 2)
    r = paired_band_contrast(x[:, :1], y[:, :1], seed=2, iterations=141)
    assert r["mean"] == -2
    assert r["ci95"] == [-2, -2]
    assert r["leave_one_band_out"] == r["bands"][::-1]
    assert paired_band_contrast(x, x, seed=1, iterations=9)["ci95"] == [0, 0]


def test_queries_resample_within_each_band():
    a = np.arange(4).reshape(2, 2, 1, 1)
    result = paired_band_contrast(a, a*0, seed=41, iterations=2000)
    assert result["ci95"] == [1, 2]
    assert result["bands"] == [.5, 2.5]
    with pytest.raises(ValueError):
        paired_band_contrast(a, a[0], seed=1)
    with pytest.raises(ValueError):
        paired_band_contrast(a, np.full_like(a, np.nan, dtype=float), seed=1)
