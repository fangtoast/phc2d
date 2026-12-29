import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.pooled_bounds import acquire, replay


def case(count=4):
    p = np.tile([-1.0, 1.0], (52, 1))
    child = np.tile([0.0, 0.0], (count, 8, 1))
    return p, p[:8], child


@pytest.mark.parametrize("count", [2, 4])
def test_bounds_reproduce_exhaustive_or_directional_decisions_even_on_discrete_ties(count):
    rng = np.random.default_rng(220)
    for _ in range(70):
        p, a, c = case(count)
        c[:] = rng.integers(-4, 5, c.shape)
        t = [-2.0, 2.0]
        for rule, control in [
            ("best", "all_four"),
            ("parent_stop", "all_four"),
            ("directed_best", "directed"),
        ]:
            r = replay(p, a, t, True, c, rule)
            full = replay(p, a, t, True, c, control)
            assert r["action"] == full["action"]
            assert r["value"] == full["value"]
            assert r["points"] <= full["points"]


def test_tied_challenger_with_lower_index_must_be_completed():
    p, a, c = case(2)
    c[0] = [-2.0, 2.0]
    c[1] = [-3.0, 3.0]
    c[1, -1] = [-2.0, 2.0]
    r = replay(p, a, [0.0], True, c, "best")
    assert r["action"] == [1]
    assert r["trace"][1][0] == [2] and r["trace"][2][0] == [1]


def test_shared_probes_only_issue_each_point_once_and_prune_unread_tail():
    p, a, c = case()
    c[0] = [-4.0, 4.0]
    c[1:] = [-3.0, 3.0]
    c[1:, 2:] = np.nan
    r = replay(p, a, [-1.0, 1.0], True, c, "best")
    assert r["action"] == [1, 1] and r["points"] == 66
    with pytest.raises(ValueError, match="missing measurement"):
        replay(p, a, [-1.0, 1.0], True, c, "parent_stop")


def test_conflicting_goals_finish_two_different_arms_in_one_round():
    p, a, c = case()
    c[0] = [-5.0, 0.0]
    c[2] = [0.0, 5.0]
    r = replay(p, a, [-2.0, 2.0], True, c, "best")
    assert r["action"] == [1, 3] and r["trace"][1][0] == [1, 3]
    assert r["points"] == 72 and len(r["trace"]) == 2


def test_incomplete_reverse_pair_uses_original_arms_for_both_targets():
    p, a, c = case(2)
    c[0] = [-5.0, 0.0]
    c[1] = [0.0, 5.0]
    r = replay(p, a, [-2.0, 2.0], True, c, "directed")
    assert r["action"] == [1, 2] and r["points"] == 68


def test_directional_assumption_is_not_an_exact_pruning_condition():
    p, a, c = case()
    c[3] = [-5.0, 5.0]
    assert replay(p, a, [-1.0], True, c, "best")["action"] == [4]
    assert replay(p, a, [-1.0], True, c, "directed_best")["action"] == [0]


def test_noninitial_edge_indices_and_missing_anchor():
    p, a, c = case()
    p[4, 0] = -0.5
    p[7, 1] = 0.5
    r = replay(p, a, [0.0], True, c, "best")
    assert r["trace"][0][1] == [4, 7]
    p[19, 1] = 0.3
    with pytest.raises(ValueError, match="anchor"):
        acquire(p, a, [0.0], True, 4, "best", None)
