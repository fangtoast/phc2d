# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.

import numpy as np
import pytest

from phc2d.data.generative_target_sweep import generate
from phc2d.data.full_cell_spec import FullCellStructureSpec
import json


def test_sweep_reproducible_and_provenance(tmp_path):
    config = dict(grid_size=64, seed=17, families=['circle', 'ellipse', 'T01', 'Q01'],
                  per_family=4, development_per_family=3,
                  air_fraction=[.20, .30], min_clearance=3/64)
    first, second = tmp_path/'first.npz', tmp_path/'second.npz'
    generate(config, first)
    generate(config, second)
    with np.load(first) as a, np.load(second) as b:
        assert np.array_equal(a['binary_mask'], b['binary_mask'])
        assert a['binary_mask'].shape == (16, 64, 64)
        assert np.isin(a['binary_mask'], [0, 1]).all()
        assert len(set(a['sample_id'])) == 16
        assert sum(a['split'] == 'validation') == 4
        for i in range(16):
            spec = FullCellStructureSpec.from_mapping(json.loads(str(a['structure_json'][i])))
            assert np.array_equal(spec.rasterize((64,64)), a['binary_mask'][i])
    with pytest.raises(FileExistsError):
        generate(config, first)


def test_optional_raster_deduplication_and_namespace(tmp_path):
    config = dict(grid_size=64, seed=19, families=['circle'], per_family=12, development_per_family=8,
                  air_fraction=[.20,.40], min_clearance=3/64,
                  deduplicate_raster=True, sample_prefix='high_')
    output=tmp_path/'unique.npz'
    generate(config,output)
    with np.load(output) as data:
        masks=data['binary_mask']
        assert len({m.tobytes() for m in masks}) == len(masks)
        assert all(str(s).startswith('high_') for s in data['sample_id'])
