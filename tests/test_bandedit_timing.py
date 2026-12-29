"""Tiny synthetic checks for the solver-free, two-panel timing archive."""

import numpy as np
import pytest

from phc2d.workflows.inverse.bandedit import build_timing, verify_timing


@pytest.fixture
def tools():
    return build_timing, verify_timing


def test_no_partial_package(tmp_path, tools):
    build, verify = tools
    path = tmp_path / "out.zip"
    with pytest.raises(ValueError, match="incomplete"):
        build.build(tmp_path, path)
    (tmp_path / "STOP.json").touch()
    with pytest.raises(ValueError, match="stopped"):
        build.build(tmp_path, path)
    assert not path.exists()
    assert len(verify.expected_files()) == 13 + 6 * 78
    with pytest.raises(AssertionError, match="missing"):
        verify.verify(tmp_path)


def test_replay_stopping_without_using_unmeasured_values(tmp_path, tools):
    _, v = tools
    parent = np.tile([0.75, 0.85], (52, 1)).astype(np.float32)
    child = np.repeat(np.array([[0.70, 0.87], [0.73, 0.84]], np.float32)[:, None], 8, axis=1)
    trace = [[[1, 2], [0, 1]], [[1], list(range(2, 8))]]
    raw = np.zeros((2, 8, 10))
    raw[:, :, 7:9] = child
    path = tmp_path / "best.npz"
    np.savez(path, bands_1=raw[:, :2], bands_2=raw[:1, 2:])
    a, b = child[0, 0].astype(float)
    st = dict(
        sha=v.digest(path),
        wall=5.0,
        cpu=8.0,
        trace=trace,
        points=62,
        batches=[dict(wall=2.0, cpu=4.0)] * 2,
        max_difference=0.0,
        action=[1, 1],
        value=[min(t - a, b - t) for t in (0.76, 0.8)],
        changed=[],
        trace_changed=False,
    )
    ref = dict(best=dict(both=dict(trace=trace)), all_four=dict(both=dict(action=[1, 1])))
    child[1, 2:] = np.nan

    def check(**changes):
        v.verify_policy("best", dict(st, **changes), path, parent, list(range(8)), child, True, ref)

    check()
    for change in (
        dict(points=61),
        dict(cpu=1.0),
        dict(wall=3.0),
        dict(action=[1, 2]),
        dict(trace=[trace[0], [[2], trace[1][1]]]),
        dict(trace_changed=True),
    ):
        with pytest.raises(AssertionError):
            check(**change)


def test_reference_change_fails_even_with_faster_measurements(tools):
    _, v = tools
    rows = []
    for i, name in enumerate(v.RULES):
        rows.append(
            dict(
                family=i,
                methods=[name],
                parent=dict(wall=2.0, cpu=4.0),
                best=dict(
                    wall=1.0, cpu=2.0, points=62, trace=[1, 2], changed=[0.8], trace_changed=False
                ),
                directed=dict(
                    wall=2.0, cpu=4.0, points=68, trace=[1], changed=[], trace_changed=False
                ),
            )
        )

    def metric(a, b):
        return dict(
            best=2 * a, directed=2 * b, ratio=a / b, mean=a - b, interval=[a - b, a - b], more=[]
        )

    report = dict(
        wall=metric(3.0, 4.0),
        child_wall=metric(1.0, 2.0),
        cpu=metric(6.0, 8.0),
        points=metric(62, 68),
        by_first=dict(best=-1.0, directed=-1.0),
        passed=False,
        rules=dict(
            best=dict(rounds=[2, 2], trace_changed=[], changed=[[0, 0.8], [1, 0.8]]),
            directed=dict(rounds=[1, 1], trace_changed=[], changed=[]),
        ),
    )
    v.stats(rows, report, dict(seed=1, draws=100))
    with pytest.raises(AssertionError):
        v.stats(rows, dict(report, passed=True), dict(seed=1, draws=100))
