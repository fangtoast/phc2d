import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.parent_skip import diagnostics, gate, simulate


def panel():
    masks = np.zeros((6, 3, 2, 2), dtype=np.uint8)
    masks[:, 0, 0, 0] = 1
    masks[:, 1:, 0, :] = 1
    masks[1, 1:] = 0
    masks[2, 1, 0, 0] = 0
    masks[3, 2] = 0
    masks[4, 1:] = masks[4, :1]
    parent = np.zeros((6, 52, 2))
    parent[:, :, 1] = 1.
    parent[:, 0, 0] = .25
    parent[:, 1, 1] = .625
    parent[1, 0, 0] = .45
    plan = np.tile(np.arange(52), (6, 1))
    data = dict(parent=parent, plan=plan, points=plan[:, :8].copy(), matched=np.arange(6) != 4,
                targets=np.full((6, 1), .5))
    return masks, data


def test_ambiguous_edits_and_missing_extremum_fall_back():
    masks, data = panel()
    data["points"][5, 1] = 10
    decision = gate(masks, **data)
    np.testing.assert_array_equal(decision["skip"], [True, True, False, False, False, False])
    with pytest.raises(ValueError):
        gate(masks.astype(float)+.2, **data)


def test_tie_and_opposite_direction():
    masks, data = panel()
    data["parent"][0, 0, 0] = .375
    data["parent"][5, 0, 0] = .45
    decision = gate(masks, **data)
    assert decision["skip"][0] and not decision["skip"][5] and decision["reverse"][5]


def test_conditional_shortcut_can_fail_but_measured_bound_does_not():
    masks, x = panel()
    x.update(gate(masks, **x))
    x["clean"] = np.ones((6, 3), bool)
    x["first"] = np.tile(np.arange(8), (6, 1))
    x["first"][:, :2] = [1, 0]
    values = np.broadcast_to([.25, .75], (6, 2, 8, 2))
    def read(i, j, k):
        return values[i[:, None], j[:, None], k]
    def restricted(i, j, k):
        assert not x["skip"][i].any()
        return read(i, j, k)
    a, _, _ = simulate(x, x["first"], np.zeros(6, bool), [1, 8], read)
    b, n, t = simulate(x, x["first"], x["skip"], [1, 8], restricted)
    assert a[0] == 1 and b[0] == 0 and not n[0].any() and t[0] == 0


def test_strict_perturbation_threshold():
    d = dict(first=np.arange(8)[None], lower=np.array([.25]), upper=np.array([.125]),
             targets=np.array([[.5]]))
    y = np.broadcast_to([.2, .5], (1, 2, 8, 2))
    info = diagnostics(d, np.array([True]), np.array([[True, True]]), y, [.125, .126])
    assert info["first"]["flips"] == [0, 1] == info["full"]["flips"]
