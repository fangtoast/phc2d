"""Validate sparse-band seed selection and neighborhood isolation.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import numpy as np
import pytest

from phc2d.data.multiband_sparse import (
    aligned_hamming, make_offset_neighborhood, make_sparse_seeds, spectral_lower_bound,
)


def test_aligned_hamming_respects_periodic_d4():
    mask = np.zeros((16, 16), dtype=np.uint8)
    mask[3:8, 5:10] = 1
    assert aligned_hamming(mask, np.roll(np.rot90(mask), (3, 5), axis=(0, 1))) == 0


def test_spectral_embedding_never_exceeds_aligned_hamming():
    rng = np.random.default_rng(22)
    x = rng.integers(0, 2, (16, 16), dtype=np.uint8)
    y = np.roll(np.rot90(x), (3, 7), axis=(0, 1)).copy()
    y.flat[:12] ^= 1
    vectors = spectral_lower_bound(np.stack([x, y]), bins=16)
    squared = np.square(vectors[0] - vectors[1]).sum()
    assert squared <= aligned_hamming(x, y) * x.size + 1e-8


def test_seed_variants_are_isolated_and_come_only_from_train(tmp_path):
    h5py = pytest.importorskip("h5py")
    source = tmp_path / "data.h5"
    masks = np.zeros((3, 64, 64), dtype=np.uint8)
    masks[0, 20:44, 20:44] = 1
    masks[1, 10:50, 28:36] = 1
    masks[2, 1:63, 1:63] = 1
    bands = np.tile(np.array([[[.1, .2, .3, .5], [.11, .21, .31, .51]]]), (3, 1, 1))
    with h5py.File(source, "w") as data:
        data["idx_train"] = [0, 1]
        data["Wh"] = bands
        data["material_weight_grid_64"] = masks
        data["sample_id"] = np.asarray(["a", "b", "test"], dtype=h5py.string_dtype())
    output = tmp_path / "variants"
    result = make_sparse_seeds(source, output, variants_per_seed=2)
    assert result["candidate_source_split"] == "original train only"
    with np.load(output / "seeds_and_variants.npz") as data:
        assert len(data["binary_mask"]) == 6
        assert set(data["seed_index"]) == {0, 1}
        for a in data["binary_mask"][data["split"] == "train"]:
            for b in data["binary_mask"][data["split"] == "val"]:
                assert aligned_hamming(a, b) >= .005


def test_catalog_seed_selection_preserves_train_validation_membership(tmp_path):
    h5py = pytest.importorskip("h5py")
    source = tmp_path / "data.h5"
    masks = np.zeros((2, 64, 64), dtype=np.uint8)
    masks[0, 20:44, 20:44] = 1
    masks[1, 10:50, 28:36] = 1
    bands = np.tile(np.array([[[.1, .2, .3, .5], [.11, .21, .31, .51]]]), (2, 1, 1))
    with h5py.File(source, "w") as data:
        data["idx_train"] = [0, 1]
        data["Wh"] = bands
        data["material_weight_grid_64"] = masks
        data["sample_id"] = np.asarray(["a", "b"], dtype=h5py.string_dtype())
    catalog = tmp_path / "catalog"
    catalog.mkdir()
    np.savez(catalog / "catalog.npz", bands=bands, binary_mask=masks,
             split=np.array(["train", "val"]), source_index=np.array([0, 1]))
    output = tmp_path / "out"
    make_sparse_seeds(source, output, variants_per_seed=1, catalog=catalog)
    with np.load(output / "seeds_and_variants.npz") as data:
        assert set(data["seed_index"][data["split"] == "train"]) == {0}
        assert set(data["seed_index"][data["split"] == "val"]) == {1}


def test_offset_neighborhood_requires_actual_common_gap(tmp_path):
    import hashlib
    import json
    from phc2d.solvers.mpb_parallel import hash_array
    pilot = tmp_path / "pilot"
    (pilot / "mpb").mkdir(parents=True)
    masks = np.zeros((2, 64, 64), dtype=np.uint8)
    masks[0, 20:44, 20:44] = 1
    masks[1, 10:50, 28:36] = 1
    source = pilot / "candidates.npz"
    np.savez(source, binary_mask=masks, split=np.array(["train", "val"]),
             seed_index=[4, 7], offset_pixels=[-1, -1])
    (pilot / "mpb" / "identity.json").write_text(json.dumps({
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest()}))
    (pilot / "mpb" / "shards").mkdir()
    scores = []
    for i, (lo, hi) in enumerate(((.40, .48), (.43, .50))):
        bands = np.array([[.1, .2, lo, hi]])
        np.save(pilot / "mpb" / "shards" / f"candidate_{i:04d}.npy", bands)
        scores.append({"sample_index": i, "status": "computed", "rho_hash": hash_array(masks[i]),
            "Wh_hash": hash_array(bands), "solve_metadata": {"solver_backend": "meep.mpb.ModeSolver",
            "geometry_convention": "periodic_binary_pixel_cells_v1", "polarization": "TE"},
            "gap": {"lower_edge_frequency": lo, "upper_edge_frequency": hi}})
    (pilot / "mpb" / "scores.json").write_text(json.dumps(scores))
    result = make_offset_neighborhood(pilot, tmp_path / "expanded", variants_per_seed=1)
    assert .43 < result["suggested_target"] < .48
    with np.load(tmp_path / "expanded" / "seeds_and_variants.npz") as data:
        assert set(data["seed_index"][data["split"] == "train"]) == {4}
        assert set(data["seed_index"][data["split"] == "val"]) == {7}
