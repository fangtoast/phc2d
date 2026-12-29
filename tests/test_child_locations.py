import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.child_locations import choose, observe
from phc2d.workflows.inverse.design_diagnostics.location_models import scores


def test_mixed_preserves_anchors_and_can_cover_child_specific_extrema():
    k = np.zeros((1, 52, 2))
    k[0, :, 0] = np.arange(52)/120
    parent = np.zeros_like(k)
    d = np.zeros((1, 1, 2, 52, 2))
    d[0, 0, 0, 38, 0] = 1.
    d[0, 0, 1, 44, 1] = -1.
    budget = dict(parent=52, children=8, anchors=4)
    plans = {r:choose(parent, k, d, r, budget) for r in ("parent", "spread", "predicted", "mixed")}
    np.testing.assert_array_equal(plans["parent"][0, 0, 0], np.arange(8))
    np.testing.assert_array_equal(plans["mixed"][0, 0, 0, :5], [0, 1, 2, 3, 38])
    assert plans["mixed"][0, 0, 1, 5] == 44
    assert plans["spread"][0, 0, 0, 4] == 51
    assert plans["predicted"][0, 0, 0, 0] == 38
    for a in plans.values():
        assert all(len(set(row)) == 8 for row in a.reshape(-1, 8))


def test_observe_respects_child_and_group_and_rejects_duplicates():
    truth = np.arange(2*2*10*2).reshape(2, 2, 10, 2)
    plan = np.tile(np.arange(8), (3, 2, 2, 1))
    plan[1, 1, 0] += 2
    v = observe(truth, plan)
    np.testing.assert_array_equal(v[1, 1, 0], truth[1, 0, 2:])
    np.testing.assert_array_equal(v[2, 1, 0], truth[1, 0, :8])
    plan[0, 0, 0, 3] = 4
    with pytest.raises(ValueError):
        observe(truth, plan)


def test_model_check_reduces_each_child_independently():
    torch = pytest.importorskip("torch")
    parent = torch.tensor([[[1., 4.], [2., 3.]]])
    changes = torch.tensor([[[[2., 0.], [0., 0.]], [[0., -2.], [0., 0.]]]])
    result = scores(parent, changes, torch.tensor([2.25, 2.75]))
    torch.testing.assert_close(result, torch.tensor([[[.25, .25], [-.75, -.25], [-.25, -.75]]]))
