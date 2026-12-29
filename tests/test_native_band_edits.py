import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.native_band_edits import balanced_offsets, tasks


def test_balanced_selection_is_reproducible_and_uses_both_edit_signs():
    ids = balanced_offsets(64,126,4)
    assert len(set(ids)) == 8 and ids == balanced_offsets(64,126,4)
    assert [i%2 for i in ids] == [0,1]*4
    with pytest.raises(ValueError):
        balanced_offsets(5,126,3)


def test_reuse_requires_same_cell_and_position_and_unmatched_is_kept():
    rows = [dict(band=2,matched=True,sha256=["p","a","b"]),
            dict(band=3,matched=True,sha256=["q","b","c"]),
            dict(band=3,matched=False,sha256=["s","s","s"])]
    plans = {2:dict(ids=[0],matched=[True]),3:dict(ids=[1,2],matched=[True,False])}
    plans[2]["points/spread"] = np.array([[1,5]])
    plans[3]["points/spread"] = np.array([[5,4],[3,1]])
    jobs = tasks(rows,plans)
    assert set(jobs) == {"a","b","c"}
    assert jobs["b"]["ids"] == [1,5,4]
    assert jobs["a"]["ids"] == [1,5]
    plans[2]["points/spread"][0,0]=5
    with pytest.raises(ValueError):
        tasks(rows,plans)
