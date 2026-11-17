# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.

import numpy as np
import pytest
from phc2d.data.generative_target_sampling import sample_positive_gap_targets


def test_conditions_use_only_actual_positive_gap_and_reproduce():
    bands = np.array([[[.4, .6],[.45,.58]], [[.5,.48],[.51,.49]]])
    # Separate second sample into valid ordered bands with an overlapping BZ gap.
    bands[1] = [[.48,.5],[.51,.52]]
    kwargs = dict(lower_band=1, bin_edges=[.40,.50,.55,.60,.70], samples_per_bin=5, seed=8)
    rows, empty = sample_positive_gap_targets(bands, ['positive','overlap'], **kwargs)
    assert (rows, empty) == sample_positive_gap_targets(bands, ['positive','overlap'], **kwargs)
    assert empty == [3]
    assert all(row['sample_id'] == 'positive' and row['lower_edge'] < row['target_frequency'] < row['upper_edge'] for row in rows)


def test_unsorted_bands_rejected():
    with pytest.raises(ValueError):
        sample_positive_gap_targets(np.array([[[.7,.3]]]), ['bad'], lower_band=1,
                                    bin_edges=[.3,.7], samples_per_bin=1, seed=0)



def test_export_does_not_read_validation_or_test_targets(tmp_path):
    import h5py, json
    from phc2d.data.generative_target_sampling import export_training_targets
    source, out = tmp_path/'input.h5', tmp_path/'targets.json'
    with h5py.File(source, 'w') as f:
        f['idx_train'] = [0]
        f['idx_val'] = [1]
        f['idx_test'] = [2]
        f['Wh'] = np.array([[[.4,.6],[.45,.58]], [[.4,.6],[.45,.58]], [[.4,.6],[.45,.58]]])
        f['sample_id'] = [b'train', b'val', b'test']
        f['family_id'] = [b'a', b'a', b'a']
    export_training_targets(source,out,bin_edges=[.5,.55], samples_per_bin=4,
                            seed=3,lower_band=1,fixed_frequency=.53)
    data=json.loads(out.read_text(encoding='utf-8'))
    assert data['fixed_eligible_indices'] == [0]
    assert all(row['sample_id'] == 'train' and row['source_index'] == 0 for row in data['records'])
