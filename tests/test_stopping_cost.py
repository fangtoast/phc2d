import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.stopping_cost import acquire, validate, summarize


def test_measurements_preserve_variable_child_stops_and_identity():
    case = dict(parent=np.array([[[-1., 1.]]]), targets=np.zeros((1,1)), matched=np.array([True]),
                clean=np.ones((1,3),bool), points=np.arange(8)[None], band=1, action=2)
    ref = case["reference"] = np.tile([-2., 2.], (2, 8, 1))
    ref[0, 2, 0] = 1.
    def solve(arms, ix):
        return ref[arms[:,None], ix], 1.
    stats, arrays = acquire(case, [2,4,8], solve)
    assert stats["cpu"] == 3 and [r["queries"] for r in stats["batches"]] == [4, 4, 4]
    assert validate(case, stats, arrays, [4,8], 0.) == 0.
    arrays["0_spectrum"][0,0,0] += 1.
    with pytest.raises(ValueError, match="discrepancy"):
        validate(case, stats, arrays, [4,8], .1)


def test_median_of_matched_ratios_is_not_ratio_of_sums():
    def row(group,a,b):
        return dict(group=group,full=dict(wall=a,cpu=a),split=dict(wall=b,cpu=b),staged=dict(wall=b,cpu=b))
    data = summarize([row("early",4.,2.),row("continue",2.,4.)])
    assert data["all"]["split_wall"] == dict(median=1.25, faster=1, total=1.)
