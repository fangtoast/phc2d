import json

import numpy as np
import pytest
import yaml

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.workflows.data.gap_acquisition.online_batch import collect
from phc2d.workflows.inverse.conditional_generation.verified_replay import freeze, prepare_dense, summarize, summarize_verified
from phc2d.solvers.mpb_parallel import hash_array


def test_frozen_outputs_keep_occurrences_and_solver_failures(tmp_path):
    conditions = [{"lower_band": 1, "frequency": .15}, {"lower_band": 2, "frequency": .25}]
    config = {"evaluation": {"conditions": conditions, "raw_candidates_per_condition": 2},
              "model": {"input_shape": [1, 2, 2]}}
    config_path = tmp_path / "config.yaml"
    config_path.write_text(yaml.safe_dump(config))
    checkpoint = tmp_path / "checkpoint.pt"
    checkpoint.write_bytes(b"checkpoint")
    samples = tmp_path / "samples"
    samples.mkdir()
    a = np.array([[1, 0], [0, 1]], dtype=np.uint8)
    b = 1 - a
    reports = []
    for i, masks in enumerate((np.stack([a, b]), np.stack([a, a]))):
        path = samples / f"condition_{i:02}.npz"
        np.savez_compressed(path, raw=masks.astype(float) - .5, binary_mask=masks)
        reports.append({"condition": conditions[i], "count": 2, "seed": 11,
                        "file": path.name, "sha256": file_sha256(path)})
    manifest = {"checkpoint_sha256": file_sha256(checkpoint), "seed": 11,
                "shared_noise_across_conditions": True, "filtering": False, "conditions": reports}
    (samples / "manifest.json").write_text(json.dumps(manifest))
    root = tmp_path / "frozen"
    assert freeze(samples, checkpoint, config_path, root, shards=2) == {
        "occurrences": 4, "unique_masks": 2, "shards": 2}
    inputs = json.loads((root / "inputs" / "manifest.json").read_text())
    points, _ = build_full_bz_grid(9)
    for shard in inputs["shards"]:
        folder = root / "results" / f"shard_{shard['index']:02d}"
        (folder / "shards").mkdir(parents=True)
        with np.load(root / "inputs" / shard["file"]) as data:
            cell = data["binary_mask"][0]
        (folder / "identity.json").write_text(json.dumps({"source_sha256": shard["sha256"],
            "k_points": points.tolist(), "solver": {"resolution": 64}}))
        row = {"sample_index": 0, "rho_hash": hash_array(cell)}
        if shard["index"] == 0:
            bands = np.tile(np.arange(10) * .1 + .1, (81, 1))
            np.save(folder / "shards" / "candidate_0000.npy", bands)
            row.update({"status": "computed", "Wh_hash": hash_array(bands), "solve_time_s": 1.,
                        "solve_metadata": {"geometry_convention": "periodic_binary_pixel_cells_v1",
                                           "polarization": "TE"}})
        else:
            row.update({"status": "failed", "error": "synthetic failure"})
        (folder / "scores.json").write_text(json.dumps([row]))
    coarse = root / "coarse.json"
    collect(root / "inputs", root / "selection", root / "pool", root / "results", coarse)
    matrix = summarize(root / "pool", coarse, root / "matrix.json")["matrix"]
    assert [(r["generated"], r["computed"], r["solver_unresolved"], r["coarse_hits"])
            for r in matrix] == [(2, 1, 1, 1), (2, 1, 1, 1), (2, 2, 0, 2), (2, 2, 0, 2)]
    assert all(r["coarse_hits_require_dense_confirmation"] for r in matrix)
    dense = prepare_dense(root / "pool", coarse, root / "dense")
    assert [g["selected"] for g in dense["groups"]] == [1, 1]
    for group in dense["groups"]:
        folder = root / "dense" / group["directory"]
        dense_manifest = json.loads((folder / "manifest.json").read_text())
        assert dense_manifest["candidates"][0]["pool_index"] == 0
        assert np.array_equal(np.load(folder / "candidate_0000.npy"), a)
        assert group["manifest_sha256"] == file_sha256(folder / "manifest.json")
    verified_root = root / "verified"
    for group in dense["groups"]:
        folder = verified_root / group["directory"]
        folder.mkdir(parents=True)
        (folder / "positive.h5").write_bytes(b"synthetic verified payload")
        input_manifest = root / "dense" / group["directory"] / "manifest.json"
        source = json.loads(input_manifest.read_text())["candidates"][0]
        verified = {"input_manifest_sha256": file_sha256(input_manifest), "expected": 1,
                    "positive_h5_sha256": file_sha256(folder / "positive.h5"),
                    "candidates": [{"index": 0, "sample_id": source["sample_id"], "target_hit": True}]}
        (folder / "manifest.json").write_text(json.dumps(verified))
    final = summarize_verified(root / "pool", coarse, root / "dense", verified_root, root / "final.json")
    assert [(r["generated"], r["confirmed_hit"], r["solver_unresolved"],
             r["confirmed_hit_fraction_of_all_generated"]) for r in final["matrix"]] == [
                 (2, 1, 1, .5), (2, 2, 0, 1.), (2, 1, 1, .5), (2, 2, 0, 1.)]
    (verified_root / "target_00" / "positive.h5").write_bytes(b"tampered")
    with pytest.raises(ValueError, match="verified results identity"):
        summarize_verified(root / "pool", coarse, root / "dense", verified_root, root / "bad-final.json")
    (samples / "condition_00.npz").write_bytes(b"tampered")
    with pytest.raises(ValueError, match="condition identity"):
        freeze(samples, checkpoint, config_path, tmp_path / "bad", shards=1)
