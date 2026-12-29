import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.order_outcomes import compare, outcome


def test_regret_classes_and_uncertainty():
    m = np.array([[0, 2, 1], [2, 0, 1], [0, 1, 3], [0, 1, 2]], float)[..., None]
    ok = np.ones((4, 3), bool)
    ok[-1, 2] = False
    error = np.full((4, 3), .5)
    labels = dict(margin=m, converged=ok, noise=np.arange(4), error=error)
    scores = np.eye(3)[[0, 2, 1, 0]][..., None]
    row, _, _, _ = outcome(scores, labels)
    assert row["valid"] == 3 and row["wrong"] == 3
    assert row["regret"] == pytest.approx(5/3)
    assert row["comparable"] == 1 and row["correct_order"] == 0
    assert all(d["count"] == 1 for d in row["parts"].values())
    assert sum(d["contribution"] for d in row["parts"].values()) == pytest.approx(5/3)


def test_selected_frequency_and_all_parent_repair():
    labels = dict(margin=np.array([[0, 1, 2], [1, 2, 0]]), noise=np.array([0, 0]),
                  status=np.array([["miss", "unresolved", "hit"], ["hit", "hit", "miss"]]),
                  target=np.array([1, 0]), converged=np.array([[1, 0, 1], [1, 1, 1]], bool))
    pred = np.array([[[0, 0], [1, 0], [0, 1]], [[0, 1], [1, 0], [0, 0]]])
    row, act, _, _ = outcome(pred, labels)
    assert act.tolist() == [[2], [1]] and row["valid"] == 1
    assert row["repaired"] == row["retained"] == 1
    assert row["regret"] == 0


def test_paired_direction_and_ties():
    m = np.array([[[0, 0], [1, 1], [1, 1]]], float)
    scores = {f"idw/{arm}": np.array([m if arm == "ranked" else -m])
              for arm in ("paired", "forward", "siamese", "response", "ranked")}
    stats, _ = compare(scores, dict(margin=m, noise=[0]), dict(draws=100, seed=7))
    assert stats["methods"]["idw/ranked"]["comparable"] == 0
    row = stats["contrasts"]["idw/ranked_minus_paired"]
    assert row["delta"] == -1 and row["better"] == 2 and row["changed"] == 2
    assert row["interval"] == [-1., -1.]
