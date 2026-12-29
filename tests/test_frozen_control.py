import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.frozen_control import contrast


def test_target_mismatch_is_not_counted_as_a_new_assigned_row():
    gpu = np.zeros((3,2,3,2))
    cpu = gpu.copy()
    cpu[:,0,1,1] = 1e-10
    out = contrast(cpu,gpu,np.array([0,1]),1e-7)
    assert not out["passed"] and out["changed"] == [[0,1]]
    assert out["assigned_changes"] == [] and out["ties"] == 2
    assert out["smallest_positive"] is None


def test_numerical_discrepancy_without_decision_flip():
    z = np.zeros((3,2,3,2))
    target = np.array([0,1])
    assert contrast(z,z,target,1e-7)["passed"]
    out = contrast(z+2e-7,z,target,1e-7)
    assert out["above"] == z.size and not out["passed"] and not out["changed"]
    with pytest.raises(ValueError):
        contrast(z,z,np.array([-1,0]),1e-7)
