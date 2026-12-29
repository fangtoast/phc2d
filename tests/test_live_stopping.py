import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.live_stopping import sample, summarize


def test_sampling_does_not_depend_on_stops_or_labels():
    entries = {s:[dict(noise_offset=i, frequency=t, arm="one", stopped=i%2)
                  for i in range(8) for t in (.76,.8)] for s in (1,2)}
    def draw():
        return sample(entries, ["full","split","two"],seed=1,each=2,order_seed=9)
    rows = draw()
    for panel in entries.values():
        for r in panel:
            del r["stopped"]
    assert draw() == rows and len({r["noise"] for r in rows}) == 8
    np.testing.assert_array_equal(np.bincount([r["group"] for r in rows]), [2]*4)
    entries[1].pop()
    with pytest.raises(ValueError):
        draw()


def test_shared_prefix_is_counted_once_and_changes_fail_gate():
    def stats(v):
        return dict(wall=v,cpu=v,points=v,action=0)
    rows = [dict(noise=j,group=j//2,shared=stats(52),full=stats(16),two=stats(4)) for j in range(6)]
    r = summarize(rows,"two",0,50)
    assert r["passed"] and r["total_wall"]["interval"] == [-12.,-12.]
    assert r["total_points"]["ratio"] == pytest.approx(56/68)
    rows[1]["two"]["action"] = 1
    assert not summarize(rows,"two",0,50)["passed"]
    rows[2]["noise"] = 1
    with pytest.raises(ValueError):
        summarize(rows,"two",0,50)
