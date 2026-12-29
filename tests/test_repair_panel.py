import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.repair_panel import select


def test_select_includes_all_repairs_and_breaks_ties_by_id():
    ids = np.array([4,1,2,8,6,3])
    matched = np.array([True,True,False,True,True,True])
    status = np.array(["miss","miss","miss","hit","hit","unresolved"])
    skip = np.array([False,False,False,False,False,True])
    scores = np.array([[-1,1,-2],[-1,-2,1],[0,1,1],[1,6,3],[1,3,6],[0,-2,-1]],float)
    direct = np.array([1,2,0,1,2,0])
    ctrl = np.array([2,1,0,2,1,0])
    assert select(ids,matched,status,skip,scores,direct,ctrl)==[
        (4,"repair"),(1,"repair"),(3,"skip"),(6,"ranking")]
    with pytest.raises(ValueError, match="empty"):
        select(ids,matched,status,skip,scores,direct,direct)
    scores[-1,1]=1
    with pytest.raises(ValueError, match="skip"):
        select(ids,matched,status,skip,scores,direct,ctrl)
