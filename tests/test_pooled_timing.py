from concurrent.futures import Future
import json

import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics import pooled_timing as pt


def test_two_panels_balanced_and_reproducible():
    panels = {"143": list(range(46)), "145": list(range(32))}
    entries = pt.order(panels, 42)
    assert entries == pt.order(panels, 42)
    for key, ids in panels.items():
        use = [e for e in entries if e["panel"] == key]
        assert sorted(e["family"] for e in use) == ids
        assert sum(e["methods"][0] == "best" for e in use) == len(ids) // 2
    for bad in ([1], [2, 2], []):
        with pytest.raises(ValueError):
            pt.order({"x": bad}, 42)


@pytest.mark.parametrize(
    "arms,count,sizes",
    [
        ([0], 52, [13] * 4),
        ([1, 2, 3, 4], 2, [2] * 4),
        ([1, 2], 8, [4] * 4),
        ([2, 4], 6, [3] * 4),
        ([3], 6, [2, 2, 1, 1]),
    ],
)
def test_dispatch_reassembles_cells_in_order(arms, count, sizes):
    lengths = []

    class Pool:
        def submit(self, fn, cell, k, resolution):
            assert fn == pt.solve_part and resolution == 128
            lengths.append(len(k))
            future = Future()
            future.set_result((np.tile((k[:, 0] + cell * 100)[:, None], (1, 10)), 0.5, {}))
            return future

    grid = np.arange(52)[:, None]
    out, cpu = pt.dispatch(
        Pool(), np.arange(5), grid, arms, np.arange(count)[::-1], dict(workers=4, resolution=128)
    )
    assert lengths == sizes and cpu == 2
    for j, a in enumerate(arms):
        np.testing.assert_array_equal(out[j, :, 0], a * 100 + np.arange(count)[::-1])


def test_live_policy_replays_only_requested_values_and_flags_changed_trace():
    parent = np.tile([-1.0, 1.0], (52, 1))
    reference = np.zeros((4, 8, 2))
    reference[0] = [-4.0, 4.0]
    reference[1:] = [-3.0, 3.0]
    reference[1:, 2:] = np.nan

    def solve(arms, points):
        data = np.zeros((len(arms), len(points), 10))
        data[..., 7:9] = reference[np.ix_(arms - 1, points)]
        return data, 0.5

    stats, raw = pt.timed(parent, np.arange(8), [-1.0, 1.0], True, 4, "best", solve)
    assert stats["action"] == [1, 1] and stats["points"] == 66 and stats["cpu"] == 1.0
    expected = json.loads(json.dumps(stats))
    pt.validate(stats, raw, reference, expected, 0.000005)
    assert not stats["trace_changed"] and stats["max_difference"] == 0.0
    pt.validate(stats, raw, reference, {"trace": []}, 0.000005)
    assert stats["trace_changed"]
    raw["bands_1"][0, 0, 7] += 1e-5
    with pytest.raises(ValueError, match="frequency"):
        pt.validate(stats, raw, reference, expected, 0.000005)


def test_shared_parent_charged_once_and_one_disagreement_blocks_gate():
    rows = pt.order({"p": [0, 1]}, 3)
    for row in rows:
        row["parent"] = dict(points=52, cpu=20.0, wall=5.0)
        for name in pt.RULES:
            row[name] = dict(
                points=66 if name == "best" else 68,
                wall=2.0 if name == "best" else 3.0,
                cpu=8.0,
                changed=[],
                trace_changed=False,
                trace=[[]],
            )
    boot = dict(seed=33, draws=100)
    result = pt.summarize(rows, boot)
    assert result["passed"] and result["wall"]["interval"] == [-1.0, -1.0]
    assert result["wall"]["best"] == 14 and result["points"]["directed"] == 136
    assert result["cpu"]["best"] == 56 and result["child_wall"]["best"] == 4
    rows[0]["directed"]["changed"] = [0.8]
    assert not pt.summarize(rows, boot)["passed"]
    with pytest.raises(ValueError):
        pt.summarize(rows[:1], boot)
    with pytest.raises(ValueError):
        pt.summarize(rows * 2, boot)


def test_refuse_wrong_lock_before_solving(tmp_path):
    pt.write(tmp_path / "lock.json", {})
    with pytest.raises(ValueError, match="lock"):
        pt.run(tmp_path, {}, "not-locked")
    assert not (tmp_path / "start.json").exists()
