import numpy as np
import pytest

from phc2d.workflows.inverse.design_diagnostics.prospective_skip import exclude_overlap, freeze_panel, signatures


def test_translation_and_dihedral_exclusion():
    masks = np.random.default_rng(135).integers(2,size=(2,3,64,64),dtype=np.uint8)
    matched = np.array([True,False])
    other = signatures(masks[1,1])
    assert exclude_overlap(masks,matched,{"bank":other})["checked"]==4
    for k in range(4):
        v = np.roll(np.rot90(masks[0,2],k)[:,::-1],(5,-3),axis=(0,1))
        with pytest.raises(ValueError,match="symmetry"):
            exclude_overlap(masks,matched,{"bank":signatures(v)})
    masks[0,2]=masks[1,0]
    with pytest.raises(ValueError,match="repeated"):
        exclude_overlap(masks,matched,{})


def test_locked_eligibility_and_unmatched():
    q = dict(plan=np.tile(np.arange(52),(3,1)), parent=np.tile([.2,.8],(3,52,1)),
             targets=np.array([.5,.6]), target=np.array([0,1,1]), matched=np.array([True,True,False]),
             noise=np.arange(3))
    q["points/spread"] = np.tile(np.arange(8),(3,1))
    q["parent"][:,1,1]=.65
    masks = np.zeros((3,3,64,64),dtype=np.uint8)
    masks[0,1:,:8,0]=1
    masks[1,0,:8,0]=1
    d=freeze_panel(q,masks)
    np.testing.assert_array_equal(d["skip"],[True,False,False])
    np.testing.assert_array_equal(d["reverse"],[False,True,False])
    np.testing.assert_array_equal(d["first"][:,0],[1,0,0])
    masks[0,1,0,0]=0
    with pytest.raises(AssertionError):
        freeze_panel(q,masks)
