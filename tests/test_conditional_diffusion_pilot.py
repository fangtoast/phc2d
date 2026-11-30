"""Contracts for neighborhood data and conditional pilot training.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import numpy as np
import pytest
from phc2d.data.conditional_geometry_pilot import make_dataset
from phc2d.inverse.generative.conditional_diffusion import condition_examples


def test_neighborhood_dataset_reproducible_and_disjoint(tmp_path):
    c={'seed':22,'grid_size':64,'min_clearance':3/64,'cross_split_hamming_min':.005,'counts':{'q01_focus':[3,2,2],'circle':[3,2,2]},'neighborhoods':{'q01_focus_fraction':[.42,.45],'q01_shape_s':[[.55,.76],[.8,.85],[.9,.95]],'q01_delta':[0,.03],'circle_fraction':[[.43,.475],[.485,.495],[.505,.525]]}}
    one,two=tmp_path/'a.npz',tmp_path/'b.npz';make_dataset(c,one);make_dataset(c,two)
    with np.load(one) as x,np.load(two) as y:
        assert np.array_equal(x['binary_mask'],y['binary_mask'])
        masks=x['binary_mask'];splits=x['split']
        assert all(np.mean(masks[i]!=masks[j])>=.005 for i in range(len(masks)) for j in range(i) if splits[i]!=splits[j])
        assert len(set(x['sample_id']))==len(masks)
    with pytest.raises(FileExistsError):make_dataset(c,one)


def test_only_positive_gap_conditions_and_training_split():
    masks=np.zeros((3,8,8),dtype=np.uint8)
    rows=[{'split':'train','sample_index':0,'sample_id':'positive','gap':{'lower_edge_frequency':.55,'upper_edge_frequency':.60}},
          {'split':'train','sample_index':1,'sample_id':'negative','gap':{'lower_edge_frequency':.60,'upper_edge_frequency':.55}},
          {'split':'test','sample_index':2,'sample_id':'test','gap':{'lower_edge_frequency':.50,'upper_edge_frequency':.60}}]
    cfg={'views_per_geometry':20,'condition_center':.57,'condition_scale':.1,'target_oversampling':.5}
    x,c,ids=condition_examples(masks,rows,'train',cfg,1)
    assert set(ids)=={'positive'} and len(x)==20
    assert np.all((c[:,0]*.1+.57>.55)&(c[:,0]*.1+.57<.60))
    assert np.any(c[:,0]==0)


def test_sampling_trajectory_preserves_random_stream():
    torch=pytest.importorskip('torch')
    from phc2d.inverse.generative.diffusion import NoiseScheduler,DiffusionSampler
    scheduler=NoiseScheduler(num_train_timesteps=4,torch=torch)
    class Net:
        input_shape=(1,4,4)
        def __call__(self,x,t,c):return torch.zeros_like(x)
    condition=torch.zeros((1,1));seen=[]
    a=DiffusionSampler(scheduler).sample(model=Net(),condition=condition,seed=3,clip_x0=True,trajectory_callback=lambda t,x:seen.append((t,x.clone())))
    b=DiffusionSampler(scheduler).sample(model=Net(),condition=condition,seed=3,clip_x0=True)
    assert torch.equal(a,b) and [t for t,_ in seen]==[4,3,2,1,0]
    assert torch.equal(a,seen[-1][1])
