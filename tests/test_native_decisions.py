import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.native_decisions import partial_decisions


def test_native_targets_and_unmatched_fallback_do_not_use_truth():
    plan = {"target":np.array([0,1,0]),"targets":np.array([.4,.5]),"matched":np.array([True,True,False]),
            "parent":np.tile([.35,.45],(3,2,1)), "points/spread":np.tile([1,2],(3,1)),
            "initial/test/adaptive52":np.array([[2,0],[0,1],[1,1]])}
    obs = np.broadcast_to(np.array([[[.25,.52]],[[.44,.61]]]),(3,2,2,2)).copy()
    a,z = partial_decisions(plan,obs)
    np.testing.assert_array_equal(a["direct/spread"],[1,2,0])
    np.testing.assert_array_equal(a["test/spread"],[1,2,0])
    np.testing.assert_array_equal(a["test/adaptive52"],[2,1,0])
    np.testing.assert_allclose(z["scores"][:2],[[.05,.12,-.04],[-.05,.02,.06]])
    obs[0,1,1,0] = np.nan
    with pytest.raises(ValueError):
        partial_decisions(plan,obs)
