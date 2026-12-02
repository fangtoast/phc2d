import json

import numpy as np
import pytest
import yaml

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.workflows.data.gap_acquisition.online_batch import collect
from phc2d.workflows.inverse.conditional_generation.verified_replay import freeze, merge_pools, prepare_dense, prepare_shared_dense, score_shared_dense, summarize, summarize_shared, summarize_verified
from phc2d.solvers.mpb_parallel import hash_array


def test_full_roster_freeze_keeps_main_and_reserved_conditions(tmp_path):
    main = {'lower_band': 1, 'frequency': .2}
    reserved = {'lower_band': 1, 'frequency': .25}
    config = {'model_name': 'periodic_seam_dit', 'model': {'input_shape': [1, 2, 2]},
              'evaluation': {'conditions': [main], 'main_requests': [main], 'reserved_requests': [reserved],
                             'raw_candidates_per_condition': 1}}
    config_path = tmp_path / 'config.yaml'
    config_path.write_text(yaml.safe_dump(config))
    checkpoint = tmp_path / 'checkpoint.pt'
    checkpoint.write_bytes(b'checkpoint')
    samples = tmp_path / 'samples'
    samples.mkdir()
    conditions = []
    for index, condition in enumerate((main, reserved)):
        path = samples / f'condition_{index:02d}.npz'
        raw = np.array([[[1., -1.], [-1., 1. if index == 0 else -1.]]])
        np.savez_compressed(path, raw=raw, binary_mask=(raw > 0).astype(np.uint8))
        conditions.append({'condition': condition, 'count': 1, 'seed': 9,
                           'file': path.name, 'sha256': file_sha256(path)})
    manifest = {'checkpoint_sha256': file_sha256(checkpoint), 'seed': 9, 'noise_ids': [32],
                'shared_noise_across_conditions': True, 'filtering': False, 'conditions': conditions}
    (samples / 'manifest.json').write_text(json.dumps(manifest))
    frozen = tmp_path / 'frozen'
    freeze(samples, checkpoint, config_path, frozen, shards=1, request_set='all')
    meta = json.loads((frozen / 'pool/manifest.json').read_text())
    assert meta['conditions'] == meta['targets'] == [main, reserved]
    assert [row['noise_index'] for row in meta['occurrences']] == [32, 32]
    main_only = tmp_path / 'main_only'
    freeze(samples, checkpoint, config_path, main_only, shards=1, request_set='main')
    main_meta = json.loads((main_only / 'pool/manifest.json').read_text())
    assert main_meta['conditions'] == main_meta['targets'] == [main]
    assert len(main_meta['occurrences']) == 1
    reserved_only = tmp_path / 'reserved_only'
    freeze(samples, checkpoint, config_path, reserved_only, shards=1, request_set='reserved')
    reserved_meta = json.loads((reserved_only / 'pool/manifest.json').read_text())
    assert reserved_meta['conditions'] == reserved_meta['targets'] == [reserved]


def test_cvae_probability_threshold_and_noise_offsets_are_preserved(tmp_path):
    condition = {'lower_band': 1, 'frequency': .2}
    targets = [condition, {'lower_band': 1, 'frequency': .25}]
    config = {'model_name': 'conditional_vae_grid', 'model': {'input_shape': [1, 2, 2]},
              'evaluation': {'conditions': [condition], 'replay_targets': targets, 'raw_candidates_per_condition': 2}}
    config_path = tmp_path / 'config.yaml'
    config_path.write_text(yaml.safe_dump(config))
    checkpoint = tmp_path / 'checkpoint.pt'
    checkpoint.write_bytes(b'checkpoint')
    samples = tmp_path / 'samples'
    samples.mkdir()
    raw = np.array([[[.1, .8], [.3, .7]], [[.8, .1], [.7, .3]]])
    path = samples / 'condition_00.npz'
    np.savez_compressed(path, raw=raw, binary_mask=(raw > .5).astype(np.uint8))
    manifest = {'checkpoint_sha256': file_sha256(checkpoint), 'seed': 11, 'noise_ids': [32, 33],
                'shared_noise_across_conditions': True, 'filtering': False,
                'conditions': [{'condition': condition, 'count': 2, 'seed': 11,
                                'file': path.name, 'sha256': file_sha256(path)}]}
    (samples / 'manifest.json').write_text(json.dumps(manifest))
    result = tmp_path / 'frozen'
    freeze(samples, checkpoint, config_path, result, shards=1)
    pool = json.loads((result / 'pool/manifest.json').read_text())
    assert [row['noise_index'] for row in pool['occurrences']] == [32, 33]
    assert pool['targets'] == targets
    manifest['noise_ids'] = [34, 35]
    (samples / 'manifest.json').write_text(json.dumps(manifest))
    second = tmp_path / 'second'
    freeze(samples, checkpoint, config_path, second, shards=1)
    merged = tmp_path / 'merged'
    assert merge_pools([result / 'pool', second / 'pool'], merged, shards=1) == {
        'occurrences': 4, 'unique_masks': 2, 'shards': 1}
    rows = json.loads((merged / 'pool/manifest.json').read_text())['occurrences']
    assert [row['noise_index'] for row in rows] == [32, 33, 34, 35]
    merged_meta = json.loads((merged / 'pool/manifest.json').read_text())
    coarse_path = tmp_path / 'coarse.json'
    coarse_path.write_text(json.dumps({'candidate_pool_sha256': merged_meta['candidate_sha256'],
        'pool_manifest_sha256': file_sha256(merged / 'pool/manifest.json'),
        'candidate_results': {'0': {'status': 'computed', 'lower': [.1], 'upper': [.23]},
                              '1': {'status': 'computed', 'lower': [.4], 'upper': [.5]}}}))
    dense = prepare_shared_dense(merged / 'pool', coarse_path, tmp_path / 'shared_dense')
    assert [(x['pool_index'], x['lower_band']) for x in dense['candidates']] == [(0, 1), (1, 1)]
    assert dense['candidates'][0]['frequencies'] == [.2, .25]
    assert 'coarse_hit' in dense['candidates'][0]['reasons']
    assert len(dense['negative_controls']) == 2
    folder = tmp_path / 'dense_results/candidate_0000'
    folder.mkdir(parents=True)
    (folder / 'identity.json').write_text(json.dumps({'mask_sha256': dense['candidates'][0]['mask_sha256'],
        'lower_band': 1, 'frequency': .2, 'base_resolution': 128, 'resolution_levels': [160, 192],
        'grid_sides': [9, 17, 25, 33], 'fine_sampling_gate': True, 'tolerance': .0005}))
    (folder / 'refinement.json').write_text(json.dumps({'lower_band': 1, 'frequency': .2, 'sampled_grids_and_refinement': [
        {'lower_edge_frequency': .1, 'upper_edge_frequency': .23}], 'sampling_error': .0001,
        'resolution_error': .0001, 'numerical_gate': True}))
    scored = score_shared_dense(tmp_path / 'shared_dense', tmp_path / 'dense_results', tmp_path / 'scored.json')
    assert [row['status'] for row in scored['rows']] == ['confirmed_hit', 'confirmed_miss', 'unresolved', 'unresolved']
    summary = summarize_shared(merged / 'pool', coarse_path, tmp_path / 'shared_dense', tmp_path / 'scored.json', tmp_path / 'summary.json')
    assert len(summary['occurrences']) == 8
    assert [(row['confirmed_hit'], row['confirmed_miss'], row['unresolved']) for row in summary['matrix']] == [
        (1, 0, 1), (0, 1, 1), (1, 0, 1), (0, 1, 1)]
    with pytest.raises(ValueError, match='duplicate source pool'):
        merge_pools([result / 'pool', result / 'pool'], tmp_path / 'duplicate', shards=1)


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
