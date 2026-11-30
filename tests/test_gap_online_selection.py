from collections import Counter
import json

import numpy as np
import pytest

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.workflows.inverse.active_learning.ensemble_selection import run, select


def test_selection_disjoint_within_arms_and_capped_by_mother():
    rows = [{"proposal": "periodic_warp", "source": "F50", "source_row": i // 8}
            if i < 128 else {"proposal": "independent_periodic_field", "seed": i}
            for i in range(256)]
    predictions = np.random.default_rng(2).normal(size=(3, len(rows), 9, 2))
    result = select(predictions, rows)
    for arm in ("random", "target"):
        assert len(result[arm]) == len(set(result[arm])) == 64
        counts = Counter((rows[i].get("source"), rows[i].get("source_row")) for i in result[arm]
                         if rows[i]["proposal"] == "periodic_warp")
        assert max(counts.values(), default=0) <= 4
    assert result == select(predictions, rows)


def test_predict_and_freeze_selected_union(tmp_path):
    torch = pytest.importorskip("torch")
    from phc2d.models.full_cell_convnext import build_convnext_band_v1

    pool = tmp_path / "pool"
    pool.mkdir()
    masks = np.random.default_rng(3).integers(0, 2, (64, 16, 16), dtype=np.uint8)
    np.savez(pool / "candidates.npz", binary_mask=masks)
    rows = [{"proposal": "independent_periodic_field", "seed": i} for i in range(64)]
    (pool / "manifest.json").write_text(json.dumps({"candidate_sha256": file_sha256(pool / "candidates.npz"),
                                                   "validation_pool_sha256": "poolhash", "candidates": rows}))
    model_dir = tmp_path / "model"
    model_dir.mkdir()
    (model_dir / "results.json").write_text(json.dumps({"model_kind": "convnext", "strategy": "target",
                                                       "pool_sha256": "poolhash"}))
    for i in range(3):
        model = build_convnext_band_v1(input_shape=(1, 8, 8), output_shape=(9, 2),
            stage_dims=(24, 48, 96), stage_depths=(1, 1, 2), stem_stride=2, drop_path=0., dropout=0.)
        torch.save(model.state_dict(), model_dir / f"round_03_member_{i}.pt")
    result = run(pool, model_dir, tmp_path / "out", device="cpu")
    assert len(result["union_pool_indices"]) == 64
    with np.load(tmp_path / "out/selected.npz") as data:
        np.testing.assert_array_equal(data["binary_mask"], masks)
