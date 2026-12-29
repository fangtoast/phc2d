from concurrent.futures import Future
from pathlib import Path

import numpy as np
import yaml

from phc2d.workflows.inverse.design_diagnostics.skip_timing import balanced, branch, dispatch

CFG = yaml.safe_load(Path("configs/research/exp_inv_134_timing.yaml").read_text())


def test_position_and_noise_balance():
    panels = {s:[dict(arm=a, frequency=f, noise_offset=i)
                 for a in range(2) for f in range(2) for i in range(64)] for s in range(3)}
    rows = balanced(panels, CFG["methods"], **CFG["sample"])
    assert len({r["noise"] for r in rows}) == len(rows) == 24
    order = np.array([r["order"] for r in rows])
    for key in CFG["methods"]:
        assert set((order == key).sum(0)) == {4, 5}


def test_dispatch_blocks():
    class Pool:
        def submit(self, fn, mask, points, resolution):
            assert len(points)
            f = Future()
            f.set_result((np.repeat((points+mask), 10, axis=1), 1., None))
            return f
    solve = dispatch(Pool(), dict(cells=[0,20], grid=np.arange(18)[:,None]), 128)
    for n in (1, 2, 6, 7, 8):
        ids = np.arange(2*n).reshape(2,n)
        bands, cpu = solve([1,0], ids)
        np.testing.assert_array_equal(bands[...,0], ids+[[20],[0]])
        assert cpu == 2*min(n,2)


def test_order_and_skip_with_fake_solver():
    masks = np.zeros((3, 8, 8), int)
    masks[1:,0] = 1
    case = dict(points=np.arange(8)[None], parent=np.tile([0.2, 0.8], (1,52,1)),
                targets=np.array([[0.5]]), matched=np.array([True]), clean=np.ones((1,3),bool), band=8)
    case["parent"][0,1,1] = .6
    seen = []
    def solve(arms, ix):
        seen.append(ix)
        freq = np.zeros((*ix.shape,10))
        freq[...,7:9] = [.1,.55]
        return freq, 0.
    for k, stages in CFG["methods"].items():
        seen.clear()
        rec, _ = branch(k, stages, case, masks, np.arange(52), solve)
        assert rec["action"] == 0
        assert rec["skip"] == k.startswith("skip_")
        if k.startswith("skip_"):
            assert not seen and not rec["points"]
        elif k == "direction":
            np.testing.assert_array_equal(seen[0], [[1],[1]])
        else:
            assert rec["points"] == stages[0]*2
    assert case["matched"][0] and case["points"][0,0] == 0
