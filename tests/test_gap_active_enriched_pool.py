import json

import h5py
import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data import gap_active_enriched_pool
from phc2d.workflows.data.gap_acquisition.pools import enrich_active_pool as enrich


def test_enrichment_adds_known_positives_without_duplicate_masks(tmp_path):
    assert gap_active_enriched_pool.enrich is enrich
    rng = np.random.default_rng(7)
    base = tmp_path / "base"
    base.mkdir()
    initial_mask = rng.integers(0, 2, (3, 16, 16), dtype=np.uint8)
    np.savez(base / "pool.npz", binary_mask=initial_mask, lower=np.zeros((3, 9)),
             upper=np.zeros((3, 9)), split=["initial", "pool", "validation"],
             source_row=[90, 91, 92], sample_id=["a", "b", "c"], k_points=[[0., 0.]])
    (base / "manifest.json").write_text(json.dumps({"pool_sha256": file_sha256(base / "pool.npz"),
        "geometry": "test", "deduplication": "test"}))
    inventory = tmp_path / "inventory.h5"
    with h5py.File(inventory, "w") as h:
        h["k_points"] = [[0., 0.]]
        for source, cases in {
            "F10": [(3, .46, "train", 1), (3, .49, "val", 1)],
            "F50": [(3, .46, "train", 2), (3, .46, "val", 1), (3, .49, "train", 1),
                    (3, .49, "val", 1), (4, .57, "train", 24)],
        }.items():
            samples = [(band, f, split) for band, f, split, count in cases for _ in range(count)]
            group = h.create_group("sources/" + source)
            masks = rng.integers(0, 2, (len(samples), 16, 16), dtype=np.uint8)
            low, high = np.zeros((len(samples), 9)), np.zeros((len(samples), 9))
            for i, (band, frequency, _) in enumerate(samples):
                low[i, band - 1], high[i, band - 1] = frequency - .01, frequency + .01
            group["lower"], group["upper"] = low, high
            group["source_split"] = [item[2].encode() for item in samples]
            group["material_grid"] = masks
            group["source_row"] = np.arange(len(samples))
            group["sample_id"] = [f"{source}-{i}".encode() for i in range(len(samples))]
    result = enrich(base, inventory, tmp_path / "new")
    assert len(result["added"]) == 31
    with np.load(tmp_path / "new/pool.npz") as data:
        assert len(data["binary_mask"]) == 34
        assert set(data["source"]) == {"F10", "F50"}
