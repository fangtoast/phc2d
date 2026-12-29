import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.single_edit import measured, evaluate


def test_measures_only_allowed_arms_and_favors_parent_on_tie():
    parent = np.tile([.25,.75],(6,52,1))
    parent[5,:,0] = .6
    clean = np.ones((6,3),bool)
    clean[[3,5],1] = False
    matched = np.array([True,False,True,True,True,True])
    skip = np.array([False,False,True,False,False,False])
    def fetch(i,j):
        np.testing.assert_array_equal(i,[0,4,5])
        np.testing.assert_array_equal(j,[0,0,0])
        y = np.tile([.2,.8],(3,8,1))
        y[1,2]=[.25,.75]
        return y
    args = (parent,np.full((6,1),.5),clean,matched,skip,[1])
    act,counts = measured(*args,fetch)
    np.testing.assert_array_equal(act,[1,0,0,0,0,1])
    np.testing.assert_array_equal(counts.sum(1),[8,0,0,0,8,8])
    with pytest.raises(ValueError):
        measured(*args, lambda i,j: np.full((3,8,2),np.nan))


def test_ambiguous_and_incomplete_rows_keep_their_denominators():
    ref = dict(margin=np.array([[-.1,.2,.21],[.1,.1,-.1],[-.1,.1,.3]]),
               error=np.full((3,3),.01), matched=np.ones(3,bool), noise=np.arange(3),
               status=np.array([["miss","hit","hit"],["hit","hit","unresolved"],["miss","hit","hit"]]),
               converged=np.array([[True]*3,[True,True,False],[True]*3]))
    a = dict(both=np.array([2,2,2]),thin=np.ones(3,int))
    costs = dict(both=np.full(3,68),thin=np.full(3,60))
    cfg = dict(primary="both",bootstrap=dict(draws=100,seed=3))
    out = evaluate(ref,np.ones((3,3),bool),a,costs,cfg)
    assert out["complete"]==2 and out["methods"]["both"]["lost"]==[1]
    assert out["methods"]["both"]["repaired"]==[0,2]
    stats = out["comparisons"]["thin"]
    assert stats["negative"]==stats["ambiguous"]==stats["excluded_active"]==1
    assert stats["cost"]["delta"]==8
