import numpy as np

from phc2d.workflows.inverse.design_diagnostics.child_transfer import contrast, decide, evaluate


def test_grid_ties_and_wrong_keep_edit_and_ranking():
    # Best keeps, missed edits, wrong child, tie.
    truth = np.array([[[3., -2.], [1., 1.], [2., 2.]], [[-1., 1.], [0., 1.], [2., 0.]]])
    row, loss = evaluate(truth, np.array([[1, 0], [1, 1]]))
    np.testing.assert_array_equal(loss, [[2., 4.], [2., 0.]])
    assert row == dict(regret=2., retained=2, repaired=0, wrong_keep=1, wrong_edit=1, wrong_rank=1)


def test_strictly_lower_regret_does_not_override_lost_hit():
    samples = np.array([[0, 1], [1, 0], [0, 0], [1, 1]])
    a = np.zeros((2, 2), int)
    test = (dict(retained=1, repaired=0), np.zeros_like(a), a)
    ref = (dict(retained=2, repaired=0), np.ones_like(a), 1-a)
    row = contrast(test, ref, samples)
    assert row["passes"] and not row["eligible"]
    assert row["better"] == row["changed"] == 4 and row["worse"] == 0


def test_direct_and_reorder_share_only_the_observed_children():
    plan = dict(parent=np.array([[[.2, .6]]]), targets=np.array([.4, .5]))
    plan["initial/original/siamese/adaptive52"] = np.array([[0, 1]])
    values = dict(parent=np.array([[[[.35, .41]], [[.1, .9]]]]))
    result = decide(plan, values, ["parent"])
    np.testing.assert_array_equal(result["direct/parent"], [[2, 2]])
    np.testing.assert_array_equal(result["original/siamese/parent"], [[0, 2]])
