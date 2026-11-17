"""Traceable hard-pixel relabeling without test-set selection.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import hashlib
import json

import numpy as np

from phc2d.data.multiband_rescan import apply_rescan, prepare_rescan
from phc2d.solvers.mpb_parallel import hash_array


def test_rescan_selects_development_only_and_verifies_solver_hashes(tmp_path):
    dataset = tmp_path / "data"
    dataset.mkdir()
    masks = np.zeros((3, 8, 8), dtype=np.uint8)
    masks[:, 2:6, 2:6] = 1
    bands = np.tile(np.array([[[.1, .4], [.2, .41]]], dtype=np.float32), (3, 1, 1))
    np.savez(dataset / "geometry.npz", binary_mask=masks, bands=bands,
             split=np.array(["train", "val", "test"]), original_index=np.arange(3),
             k_points=[[0, 0], [.1, .1]])
    (dataset / "manifest.json").write_text(json.dumps({"rows": [
        {"label_origin": "analytic geometry MPB", "sample_id": str(i)} for i in range(3)]}))
    targets = tmp_path / "targets.json"
    targets.write_text(json.dumps({"target_frequencies": [.3]}))
    selection = tmp_path / "selection"
    assert prepare_rescan(dataset, targets, selection)["count"] == 2
    with np.load(selection / "candidates.npz") as data:
        assert set(data["split"]) == {"train", "val"}
        selected_masks = data["binary_mask"]
    solver = tmp_path / "solver"
    (solver / "shards").mkdir(parents=True)
    (solver / "identity.json").write_text(json.dumps({
        "source_sha256": hashlib.sha256((selection / "candidates.npz").read_bytes()).hexdigest(),
        "k_points": [[0, 0], [.1, .1]]}))
    scores = []
    for i in range(2):
        new_bands = bands[i].copy()
        np.save(solver / "shards" / f"candidate_{i:04d}.npy", new_bands)
        scores.append({"sample_index": i, "status": "computed", "sample_id": f"candidate_{i:04d}",
                       "solve_metadata": {"solver_backend": "meep.mpb.ModeSolver", "polarization": "TE",
                                          "geometry_convention": "periodic_binary_pixel_cells_v1"},
                       "rho_hash": hash_array(selected_masks[i]), "Wh_hash": hash_array(new_bands)})
    (solver / "scores.json").write_text(json.dumps(scores))
    result = apply_rescan(dataset, selection, solver, tmp_path / "output", fixed_targets={})
    assert result["replaced"] == 2 and result["failures"] == []
    assert result["targets"]["status"] == "support_gate_not_met"
