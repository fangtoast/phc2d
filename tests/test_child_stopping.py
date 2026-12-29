import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.child_stopping import stop_queries
from phc2d.workflows.inverse.design_diagnostics.screen_decisions import decide, observations


def run(parent, children, stages, clean, matched):
    seen = set()
    def measure(rows, arms, ix):
        for i, a, group in zip(rows, arms, ix, strict=True):
            for j in group:
                assert (i, a, j) not in seen
                seen.add((i, a, j))
        return children[rows[:, None], arms[:, None], ix]
    plan = np.tile(np.arange(children.shape[2]), (len(parent), 1))
    out = stop_queries(parent, np.zeros((len(parent), 1)), clean, matched, plan, stages, measure)
    assert len(seen) == out[1].sum()
    return out


def test_ties_reject_without_reading_suffix_or_forbidden_edits():
    p = np.array([[[-1., 1.]]]*3)
    raw = np.full((3, 2, 2, 2), np.nan)
    raw[0, 0, 0] = [-2., 1.]
    raw[1, 0] = [[-2., 3.], [-2., 2.]]
    raw[1, 1] = [[-3., 3.], [-3., 2.]]
    clean = np.ones((3, 3), bool)
    clean[0, 2] = False
    a, n = run(p, raw, [1, 2], clean, np.array([True, True, False]))
    np.testing.assert_array_equal(a, [0, 1, 0])
    np.testing.assert_array_equal(n, [[1, 0], [2, 2], [0, 0]])


@pytest.mark.parametrize("stages", [[8], [4, 8], [2, 4, 8], list(range(1, 9))])
def test_randomized_prefix_equivalence_including_ties(stages):
    rng = np.random.default_rng(27)
    p = rng.integers(-3, 4, (500, 5, 2)).astype(float)
    c = rng.integers(-3, 4, (500, 2, 8, 2)).astype(float)
    clean, matched = rng.random((500, 3)) > .3, rng.random(500) > .1
    scores = observations(p, c, np.zeros((500, 1)))
    actual, counts = run(p, c, stages, clean, matched)
    np.testing.assert_array_equal(actual, decide(scores, clean, matched, "screen_positive", 0))
    assert np.isin(counts, [0, *stages]).all()


def test_refuse_missing_queries_and_invalid_stages():
    args = np.ones((1, 1, 2)), np.full((1, 2, 2, 2), np.nan)
    for stages in ([2], [1, 1], [0, 1], [], [3]):
        with pytest.raises(ValueError):
            run(*args, stages, np.ones((1, 3), bool), np.ones(1, bool))
