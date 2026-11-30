import json
import subprocess
import sys

import numpy as np

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data import gap_online_batch
from phc2d.solvers.mpb_parallel import hash_array
from phc2d.workflows.data.gap_acquisition.online_batch import collect, prepare


def test_legacy_online_batch_entry_delegates_to_the_workflow():
    assert gap_online_batch.prepare is prepare
    assert gap_online_batch.collect is collect
    for command in ["prepare", "collect"]:
        legacy_help = subprocess.check_output(
            [sys.executable, "-m", gap_online_batch.__name__, command, "--help"], text=True,
        )
        canonical_help = subprocess.check_output(
            [sys.executable, "-m", prepare.__module__, command, "--help"], text=True,
        )
        # Argparse derives the displayed program name from the module file.
        assert legacy_help.replace("gap_online_batch.py", "online_batch.py").split() == canonical_help.split()


def test_shards_preserve_shared_candidates_and_arm_counts(tmp_path):
    selection, pool = tmp_path / "selection", tmp_path / "pool"
    selection.mkdir()
    pool.mkdir()
    masks = np.array([[[0, 1], [1, 0]], [[0, 0], [1, 0]], [[0, 1], [1, 1]]], dtype=np.uint8)
    np.savez(selection / "selected.npz", binary_mask=masks, pool_index=[0, 1, 2])
    np.savez(pool / "candidates.npz", binary_mask=masks)
    poolhash = file_sha256(pool / "candidates.npz")
    config = {"selected_sha256": file_sha256(selection / "selected.npz"), "pool_sha256": poolhash,
              "union_pool_indices": [0, 1, 2], "random": [0, 2], "target": [1, 2]}
    (selection / "selection.json").write_text(json.dumps(config))
    (pool / "manifest.json").write_text(json.dumps({"candidate_sha256": poolhash,
        "candidates": [{"proposal": "independent_periodic_field", "seed": i} for i in range(3)]}))
    inputs = tmp_path / "inputs"
    manifest = prepare(selection, inputs, shards=2)
    points, _ = build_full_bz_grid(9)
    for shard in manifest["shards"]:
        folder = tmp_path / "results" / f"shard_{shard['index']:02d}"
        (folder / "shards").mkdir(parents=True)
        with np.load(inputs / shard["file"]) as data:
            cells = data["binary_mask"]
        (folder / "identity.json").write_text(json.dumps({"source_sha256": shard["sha256"],
            "k_points": points.tolist(), "solver": {"resolution": 64}}))
        scores = []
        for i, cell in enumerate(cells):
            bands = np.tile(np.arange(10) * .1, (81, 1))
            np.save(folder / "shards" / f"candidate_{i:04d}.npy", bands)
            scores.append({"sample_index": i, "rho_hash": hash_array(cell), "Wh_hash": hash_array(bands),
                "status": "computed", "solve_time_s": 1., "solve_metadata": {
                    "geometry_convention": "periodic_binary_pixel_cells_v1", "polarization": "TE"}})
        (folder / "scores.json").write_text(json.dumps(scores))
    summary = collect(inputs, selection, pool, tmp_path / "results", tmp_path / "summary.json")
    assert summary["physical_unique"] == 3
    assert summary["arms"]["random"]["queries"] == 2
    assert summary["arms"]["target"]["queries"] == 2
    alternate = collect(inputs, selection, pool, tmp_path / "results", tmp_path / "b6.json",
                        experiment_id="EXP-DAT-076", lower_band=6, frequencies=(.55,))
    assert alternate["arms"]["target"]["hits"]["0.55"]["count"] == 2
    assert alternate["arms"]["random"]["coarse_open_gap"] == 2
    assert alternate["arms"]["random"]["lower_band"] == 6
