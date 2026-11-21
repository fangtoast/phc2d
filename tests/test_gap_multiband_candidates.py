import json

import h5py
import numpy as np
from scipy.ndimage import gaussian_filter

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_multiband_candidates import build


def test_sparse_pair_candidates_are_distinct_and_validation_is_excluded(tmp_path):
    rng = np.random.default_rng(1)
    targets = [(2, .40), (2, .42), (5, .64), (5, .66), (6, .67), (6, .70)]
    source = tmp_path / "source.h5"
    with h5py.File(source, "w") as h:
        group = h.create_group("sources/F50")
        masks = [(gaussian_filter(rng.normal(size=(32, 32)), 2, mode="wrap") > 0).astype(np.uint8)
                 for _ in targets]
        low, high = np.zeros((len(targets), 9)), np.zeros((len(targets), 9))
        for i, (band, frequency) in enumerate(targets):
            low[i, band - 1], high[i, band - 1] = frequency - .002, frequency + .002
        group["material_grid"] = masks
        group["lower"], group["upper"] = low, high
        group["source_row"] = np.arange(len(targets))
    validation = tmp_path / "validation"
    validation.mkdir()
    np.savez(validation / "pool.npz", source=["F10"], source_row=[99], split=["validation"])
    (validation / "manifest.json").write_text(json.dumps({"pool_sha256": file_sha256(validation / "pool.npz")}))
    result = build(source, validation, tmp_path / "out", per_target=1)
    assert len(result["candidates"]) == len(targets)
    assert len({row["mask_key"] for row in result["candidates"]}) == len(targets)
    assert len({row["source_row"] for row in result["candidates"]}) == len(targets)
