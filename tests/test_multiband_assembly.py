"""Contract checks for multi-band dataset assembly.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import hashlib
import json

import numpy as np

from phc2d.data.multiband_assembly import assemble, update_dense_edges
from phc2d.solvers.mpb_parallel import hash_array


def test_assembly_checks_mpb_identity_and_deduplicates(tmp_path):
    masks = np.zeros((4, 16, 16), dtype=np.uint8)
    masks[0, 3:9, 3:9] = 1
    masks[1, 2:13, 5:9] = 1
    masks[2, 3:12, 3:7] = 1
    masks[2, 8:12, 7:13] = 1
    masks[3, 2:6, 2:12] = 1
    masks[3, 10:14, 3:11] = 1
    spectrum = np.tile(np.array([[[.1, .4], [.2, .41]]]), (2, 1, 1))
    base, sparse, catalog = [tmp_path / name for name in ("base", "sparse_b3", "catalog")]
    base.mkdir()
    sparse.mkdir()
    catalog.mkdir()
    np.savez(base / "geometry.npz", binary_mask=masks[:2], bands=spectrum,
             split=np.array(["train", "val"]), original_index=[0, 1], k_points=[[0, 0], [.1, .1]])
    (base / "manifest.json").write_text(json.dumps({"rows": [
        {"family": "x", "source": 0, "sample_id": "x"},
        {"family": "y", "source": 0, "sample_id": "y"}]}))
    source = sparse / "seeds_and_variants.npz"
    np.savez(source, binary_mask=np.stack([masks[0], masks[2]]),
             split=np.array(["train", "val"]), seed_index=[1, 2])
    (sparse / "manifest.json").write_text("{}")
    solver = sparse / "variants_mpb"
    (solver / "shards").mkdir(parents=True)
    (solver / "identity.json").write_text(json.dumps({
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "k_points": [[0, 0], [.1, .1]]}))
    scores = []
    for i, mask in enumerate([masks[0], masks[2]]):
        band = spectrum[i]
        np.save(solver / "shards" / f"candidate_{i:04d}.npy", band)
        scores.append({"sample_index": i, "status": "computed",
                       "solve_metadata": {"solver_backend": "meep.mpb.ModeSolver", "polarization": "TE",
                                          "geometry_convention": "periodic_binary_pixel_cells_v1"},
                       "rho_hash": hash_array(mask), "Wh_hash": hash_array(band)})
    (solver / "scores.json").write_text(json.dumps(scores))
    np.savez(catalog / "catalog.npz", binary_mask=masks[3:], bands=spectrum[:1],
             split=np.array(["train"]), source_index=[3], sample_id=["catalog"],
             family=["free"], k_points=[[0, 0], [.1, .1]])
    (catalog / "manifest.json").write_text("{}")
    from phc2d.data.full_cell_grid import build_full_bz_grid
    probe = tmp_path / "probe"
    (probe / "mpb25" / "shards").mkdir(parents=True)
    np.savez(probe / "candidates.npz", binary_mask=masks[2:3], sparse_index=[1])
    (probe / "selection.json").write_text(json.dumps({"sparse_source_name": "sparse_b3"}))
    probe_points, _ = build_full_bz_grid(25)
    (probe / "mpb25" / "identity.json").write_text(json.dumps({
        "source_sha256": hashlib.sha256((probe / "candidates.npz").read_bytes()).hexdigest(),
        "k_points": probe_points.tolist(), "solver": {"resolution": 64}}))
    dense = np.tile(np.array([[.2, .25]]), (len(probe_points), 1))
    np.save(probe / "mpb25" / "shards" / "candidate_0000.npy", dense)
    (probe / "mpb25" / "scores.json").write_text(json.dumps([{
        "sample_index": 0, "status": "computed", "rho_hash": hash_array(masks[2]),
        "Wh_hash": hash_array(dense), "solve_metadata": {"solver_backend": "meep.mpb.ModeSolver",
        "polarization": "TE", "geometry_convention": "periodic_binary_pixel_cells_v1"}}]))
    result = assemble(base, sparse, catalog, tmp_path / "output", edge_probe=[probe])
    assert result["accepted_sparse"] == 1
    assert result["accepted_catalog"] == 1
    assert result["rejected"]["equivalent"] == 1
    assert result["dense_edge_updates"] == 1
    assert result["targets"]["status"] == "support_gate_not_met"
    with np.load(tmp_path / "output" / "geometry.npz") as output:
        assert output["bands"][2, 0, 1] == .4
        assert output["gap_upper"][2, 0] == .25
    from phc2d.data.multiband_manifest import audit_isolation
    assert audit_isolation(tmp_path / "output", tmp_path / "output" / "isolation_audit.json")["passed"]
    updated = update_dense_edges(tmp_path / "output", [probe], tmp_path / "updated", fixed_targets={})
    assert updated["dense_edge_updates"] == 1
    with np.load(tmp_path / "updated" / "geometry.npz") as output:
        assert output["bands"][2, 0, 1] == .4 and output["gap_upper"][2, 0] == .25
    inherited = json.loads((tmp_path / "updated" / "isolation_audit.json").read_text())
    assert inherited["passed"] and inherited["inherited_audit_sha256"]
