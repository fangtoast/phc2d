import hashlib
import json

import h5py
import numpy as np
import pytest

from phc2d.data import gap_verified_batch
from phc2d.workflows.data.gap_dataset.verified_batches import extract, main


def test_legacy_verified_batch_exports_canonical_entrypoints():
    assert gap_verified_batch.extract is extract
    assert gap_verified_batch.main is main


def test_extract_checks_spectrum_and_keeps_only_robust_positive(tmp_path):
    inputs, results = tmp_path / "inputs", tmp_path / "results"
    inputs.mkdir()
    rows = []
    for i in range(2):
        mask = np.array([[0, 1], [i, 0]], dtype=np.uint8)
        np.save(inputs / f"candidate_{i:04d}.npy", mask)
        digest = hashlib.sha256(mask.tobytes()).hexdigest()
        rows.append({"index": i, "sample_id": str(i), "source": "old", "source_row": i,
                     "mask_sha256": digest})
        folder = results / f"candidate_{i:04d}"
        folder.mkdir(parents=True)
        (folder / "identity.json").write_text(json.dumps({"mask_sha256": digest, "lower_band": 7,
            "frequency": .57, "grid_sides": [9, 17, 25, 33], "base_resolution": 128,
            "resolution_levels": [160, 192], "fine_sampling_gate": True}))
        bands = np.tile(np.arange(10, dtype=np.float32), (3, 1))
        bands[:, 6] = .56
        bands[:, 7] = .58 if i == 0 else .5601
        np.savez(folder / "refined_spectrum.npz", k_points=np.zeros((3, 2)), bands=bands)
        edge = {"lower_edge_frequency": float(bands[0, 6]), "upper_edge_frequency": float(bands[0, 7])}
        (folder / "refinement.json").write_text(json.dumps({"numerical_gate": True, "target_hit": i == 0,
            "sampling_error": .0001, "resolution_error": .0001, "sampled_grids_and_refinement": [edge]}))
    (inputs / "manifest.json").write_text(json.dumps({"lower_band": 7, "candidates": rows,
                                                      "source_manifest_sha256": "source-id"}))
    report = extract(inputs, results, tmp_path / "output", frequency=.57)
    assert (report["expected"], report["positive"], report["target_hits"]) == (2, 1, 1)
    assert report['source_manifest_sha256'] == 'source-id'
    with h5py.File(tmp_path / "output/positive.h5") as h:
        assert list(h) == ["candidate_0000"]
    with pytest.raises(ValueError, match="invalid refined spectrum"):
        extract(inputs, results, tmp_path / "wrong_band_count", frequency=.57, num_bands=11)
    row = json.loads((results / "candidate_0000/refinement.json").read_text())
    row["sampled_grids_and_refinement"][0]["lower_edge_frequency"] = .4
    (results / "candidate_0000/refinement.json").write_text(json.dumps(row))
    with pytest.raises(ValueError, match="spectrum and recorded band edge differ"):
        extract(inputs, results, tmp_path / "bad", frequency=.57)


def test_extract_requires_original_frozen_split_and_group(tmp_path):
    from phc2d.data.full_cell_hashing import hash_raster_content
    from phc2d.data.full_cell_mixed import file_sha256
    inputs, results = tmp_path / 'inputs', tmp_path / 'results'
    inputs.mkdir()
    folder = results / 'candidate_0000'
    folder.mkdir(parents=True)
    mask = np.array([[0, 1], [0, 0]], dtype=np.uint8)
    np.save(inputs / 'candidate_0000.npy', mask)
    digest = hashlib.sha256(mask.tobytes()).hexdigest()
    frozen = tmp_path / 'frozen.json'
    item = {'index': 0, 'sample_id': 'x', 'seed': 11, 'group': 'field:11', 'split': 'test',
            'mask_key': hash_raster_content(mask, material_kind='binary')}
    frozen.write_text(json.dumps({'candidates': [item]}))
    row = {**item, 'coarse_index': 0, 'mask_sha256': digest}
    (inputs / 'manifest.json').write_text(json.dumps({'lower_band': 1, 'candidates': [row],
                                                    'frozen_manifest_sha256': file_sha256(frozen)}))
    (folder / 'identity.json').write_text(json.dumps({'mask_sha256': digest, 'lower_band': 1,
        'frequency': .5, 'grid_sides': [9, 17, 25, 33], 'base_resolution': 128,
        'resolution_levels': [160, 192], 'fine_sampling_gate': True}))
    bands = np.array([[.4, .6], [.4, .6]], dtype=np.float32)
    np.savez(folder / 'refined_spectrum.npz', k_points=np.zeros((2, 2)), bands=bands)
    (folder / 'refinement.json').write_text(json.dumps({'numerical_gate': True, 'target_hit': True,
        'sampling_error': .0001, 'resolution_error': .0001,
        'sampled_grids_and_refinement': [{'lower_edge_frequency': float(bands[0, 0]), 'upper_edge_frequency': float(bands[0, 1])}]}))
    report = extract(inputs, results, tmp_path / 'out', frequency=.5, frozen_manifest=frozen)
    assert report['candidates'][0]['split'] == 'test'
    row['split'] = 'validation'
    (inputs / 'manifest.json').write_text(json.dumps({'lower_band': 1, 'candidates': [row],
                                                    'frozen_manifest_sha256': file_sha256(frozen)}))
    with pytest.raises(ValueError, match='frozen geometry, split, or group'):
        extract(inputs, results, tmp_path / 'bad', frequency=.5, frozen_manifest=frozen)
