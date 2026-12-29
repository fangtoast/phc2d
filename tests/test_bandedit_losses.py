"""Known alternatives, equal bounds and missing outcomes in the generated panel replay."""

import numpy as np
import pytest

from phc2d.workflows.inverse.bandedit import replay_losses


def test_all_alternatives_and_ties_retain_original_action():
    m = np.array([[0., 2., 3.], [0., 2., 3.], [0., 2., 3.], [3., 3., 0.]])
    r = np.array([[1., 1., 1.], [0., 0., 5.], [.1, .1, .1], [0., 0., 0.]])
    loss, better = replay_losses.losses(m, r, np.array([0, 0, 0, 1]))
    np.testing.assert_array_equal(loss, [3., 3., 3., 0.])
    np.testing.assert_array_equal(better, [[0, 0, 1], [0, 1, 0], [0, 1, 1], [0, 0, 0]])
    with pytest.raises(ValueError, match="invalid"):
        replay_losses.losses(m, r, np.array([3, 0, 0, 1]))
    with pytest.raises(ValueError, match="invalid"):
        replay_losses.losses(m, -r, np.array([0, 0, 0, 1]))


def test_incomplete_requests_still_count_toward_status():
    item = dict(complete=True, seed=1, row=0, regret=1., ranking_error=True, separated=True,
                better_actions=[2], enabled=2, selected="miss", parent="miss", thin="miss", broad="miss")
    second = dict(item, complete=False, row=1, regret=None, better_actions=None, ranking_error=None,
                  selected="hit", broad="hit")
    report = replay_losses.summary([item, second])
    assert report["requests"] == 2 and report["complete"] == 1
    assert report["hits"] == report["repaired"] == report["confirmed_repairable"] == 1
    assert report["same_cases"] and report["all_actions_miss"] == 1
    assert report["regret"] == 1. and report["order_errors"] == 1
    assert not replay_losses.summary([dict(item, ranking_error=False), second])["same_cases"]


def test_reject_unknown_archive_before_creating_outputs(tmp_path):
    src = tmp_path / "unknown.zip"
    src.write_bytes(b"invalid")
    with pytest.raises(ValueError, match="changed input"):
        replay_losses.replay(src, tmp_path / "out")
    assert not (tmp_path / "out").exists()
