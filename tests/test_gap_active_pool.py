"""Check that active-pool preparation preserves labels and held-out source rows.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

import json

import h5py
import numpy as np

from phc2d.data import gap_active_pool
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.workflows.data.gap_acquisition.pools import prepare_active_pool


def test_active_pool_keeps_source_labels_and_holds_out_validation(tmp_path):
    assert gap_active_pool.prepare is prepare_active_pool
    source = tmp_path / "source.h5"
    masks = np.random.default_rng(7).integers(0, 2, (6, 8, 8), dtype=np.uint8)
    points = [[0.0, 0.0], [0.5, 0.5]]
    solver = {"backend": "mpb", "polarization": "TE", "epsilon_air": 1.0, "epsilon_material": 8.9}
    with h5py.File(source, "w") as data:
        data.attrs["metadata_json"] = json.dumps({"solver": solver})
        data["idx_train"] = [0, 1, 2, 3]
        data["idx_val"] = [4]
        data["idx_test"] = [5]
        data["material_weight_grid_64"] = masks
        data["sample_id"] = [f"cell-{index}".encode() for index in range(len(masks))]
        data["Wh"] = np.tile([[0.1, 0.4], [0.2, 0.5]], (len(masks), 1, 1))
        data["k_points"] = points

    output = tmp_path / "active"
    result = prepare_active_pool(source, output, seed=41, initial_size=1, pool_size=2, validation_size=1)
    assert result["source_sha256"] == file_sha256(source)
    assert result["pool_sha256"] == file_sha256(output / "pool.npz")
    with np.load(output / "pool.npz") as pool:
        assert pool["split"].tolist() == ["initial", "pool", "pool", "validation"]
        rows = pool["source_row"]
        assert rows[-1] == 4 and set(rows[:-1]) <= {0, 1, 2, 3}
        np.testing.assert_array_equal(pool["binary_mask"], masks[rows])
        np.testing.assert_array_equal(pool["k_points"], points)
        np.testing.assert_array_equal(pool["lower"], np.full((4, 1), 0.2))
        np.testing.assert_array_equal(pool["upper"], np.full((4, 1), 0.4))
