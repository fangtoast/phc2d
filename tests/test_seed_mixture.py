import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.seed_mixture import (
    analyze, contrast, decisions, measure,
)


def test_rotating_singleton_uses_the_matching_seed_exactly_once():
    rng = np.random.default_rng(19)
    a, b = rng.normal(size=(2, 9, 8, 3, 2))
    arms = decisions(a, b)
    for i in range(9):
        indices = range(i//3*3, i//3*3+3)
        for rule, x, y in (("mix21", a, b), ("mix12", b, a)):
            total = sum(y[j] if j == i else x[j] for j in indices)
            np.testing.assert_array_equal(arms[rule][i], total.argmax(1))
        np.testing.assert_array_equal(arms["paired"][i], a[list(indices)].mean(0).argmax(1))


def test_keep_action_wins_ties_and_staging_respects_veto():
    a = np.zeros((9, 1, 3, 2))
    b = np.zeros_like(a)
    a[:, :, 1, 1] = 1
    b[:, :, 2] = 4
    arms = decisions(a, b)
    assert (arms["staged"][:, 0] == [0, 2]).all()
    assert (arms["mix21"] == 2).all()
    assert (arms["paired"][:, 0] == [0, 1]).all()


def test_strict_error_bounds_and_per_assignment_losses():
    margin = np.array([[[2., -2.], [1., 2.], [3., 1.]]])
    actions = np.array([[[0, 1]], [[1, 2]]])
    row, loss = measure(actions, margin, np.ones((1, 3)))
    assert row["repairable"] == row["initial"] == 1
    assert row["retained"] == row["repaired"] == [1, 0]
    np.testing.assert_array_equal(loss[:, 0], [[1, 0], [2, 1]])
    assert row["regret"] == 1


def test_bootstrap_resamples_families_once_across_seeds_and_targets():
    loss = np.ones((9, 2, 2))
    loss[:6, 0] = 0.
    loss[6:, 0] = 1.5
    ctrl = np.ones_like(loss)
    folds = np.array([0, 1])
    row = contrast(loss, ctrl, folds, np.array([[0, 0], [0, 1], [1, 0]]))
    assert row["interval"][1] < 0 and not row["priority"]
    assert row["by_group"] == [-.5, -.5, .25]
    assert row["difference"] == pytest.approx(-.25)
    assert contrast(loss*0, ctrl, folds, np.array([[0, 1]]))["priority"]


def test_scoring_does_not_pool_nine_assignments():
    a = np.zeros((9, 3, 3, 2))
    b = a.copy()
    b[::3, :, 1] = 20
    scores = {f"{s}/30/{arm}": data for s in ("idw", "known")
              for arm, data in (("paired", a), ("ranked", b))}
    m = np.zeros((3, 3, 2))
    m[:, 1] = 1
    rows, _ = analyze(scores, dict(margin=m, error=np.zeros((3, 3))), np.arange(3),
                      dict(primary="idw/mix21_minus_paired", bootstrap=dict(seed=42, draws=10)))
    assert rows["primary"]["difference"] == pytest.approx(-1/3)
    assert len(rows["methods"]) == 10 and len(rows["contrasts"]) == 10


def test_missing_seeds_and_nonfinite_score_rejected():
    x = np.ones((9, 1, 3, 2))
    with pytest.raises(ValueError, match="nine"):
        decisions(x[:3], x[:3])
    x[1, 0, 2, 1] = np.nan
    with pytest.raises(ValueError, match="nonfinite"):
        decisions(x, x)


def test_shared_margin_errors_cancel_across_assignments():
    from phc2d.workflows.inverse.design_diagnostics.seed_mixture import sensitivity

    margin = np.array([[[3.], [1.], [2.]]])
    err = np.array([[.2, .1, .4]])
    a = np.array([[[1]], [[0]]])
    b = a[::-1]
    assert sensitivity(a, b, margin, err)["radius"] == 0
    result = sensitivity(a[:1], b[:1], margin, err)
    assert result["lower"] == pytest.approx(1.7)
    assert result["upper"] == pytest.approx(2.3)
