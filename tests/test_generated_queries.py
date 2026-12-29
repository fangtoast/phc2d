from pathlib import Path

import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.generated_grid import recover
from phc2d.workflows.inverse.design_diagnostics.generated_queries import actions, assess, evaluate


def test_unresolved_alternative_keeps_repair_but_excludes_regret():
    z = dict(status=np.array([["miss", "unresolved", "hit"], ["hit", "miss", "hit"]]),
             converged=np.array([[True, False, True], [True]*3]), matched=np.ones(2, bool),
             noise=np.array([0, 1]), margin=np.array([[-1., 1., 2.], [1., -1., 3.]]))
    selected = {"direct/spread":np.array([2, 0]), "control":np.array([0, 2])}
    cfg = dict(bootstrap=dict(draws=500, seed=42))
    result = assess(z, np.ones((2, 3), bool), selected, cfg)
    assert result["covered"] == [False, True] and result["complete"] == 1
    row = result["metrics"]["direct/spread"]
    assert row["repaired"] == row["retained"] == 1 and row["regret"] == 2
    assert result["vs"]["control"]["delta"] == 2


def test_unresolved_original_hit_is_not_confirmed_loss():
    status = np.array([["hit", "unresolved", "miss"]])
    row, _ = evaluate(status, np.array([[1., 0., -1.]]), np.ones((1, 3), bool),
                      np.array([True]), np.array([1]))
    assert row["unresolved"] == 1 and row["loss"] == row["retained"] == 0


def test_matched_dual_targets_and_unmatched_noop():
    children = np.tile(np.array([[[.2, .4]], [[.6, .8]]]), (3, 1, 1, 1))
    plan = dict(parent=np.tile([[[.5, .51]]], (3, 1, 1)), targets=np.array([.3, .7]),
                target=np.array([0, 1, 1]), matched=np.array([True, True, False]))
    plan["points/spread"] = np.zeros((3, 1), int)
    result = actions(plan, children, ["spread"])
    np.testing.assert_array_equal(result["direct/spread"], [1, 2, 0])


def test_identity_checked_before_spectrum(tmp_path: Path):
    (tmp_path/"identity.json").write_text('{"mask_sha256":"wrong","lower_band":8}')
    with pytest.raises(ValueError, match="different cell"):
        recover(tmp_path, "correct", np.zeros((1, 2)), 8, {})
