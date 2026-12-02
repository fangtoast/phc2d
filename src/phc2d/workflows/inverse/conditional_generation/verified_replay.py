"""Freeze unfiltered diffusion outputs for the existing sharded MPB workflow."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.inverse.generative.verified_diffusion import evaluation_requests
from phc2d.solvers.mpb_parallel import hash_array
from phc2d.workflows.data.gap_acquisition.online_batch import prepare


def freeze(samples: Path, checkpoint: Path, config_path: Path, output: Path, *, shards: int,
           request_set: str = 'first') -> dict:
    """Preserve every generated occurrence while solving exact duplicate masks only once."""
    if output.exists():
        raise FileExistsError(output)
    config = yaml.safe_load(config_path.read_text(encoding="utf8"))
    evaluation = config["evaluation"]
    manifest_path = samples / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf8"))
    conditions = evaluation_requests(config, request_set)
    recorded = manifest['conditions']
    recorded_conditions = [row['condition'] for row in recorded]
    if recorded_conditions == conditions:
        selected_rows = recorded
    elif request_set in ('main', 'reserved') and recorded_conditions == evaluation_requests(config, 'all'):
        # A full sample roster may be partitioned before any physical scoring.
        if any(recorded_conditions.count(condition) != 1 for condition in conditions):
            raise ValueError('sample roster contains ambiguous duplicate conditions')
        selected_rows = [recorded[recorded_conditions.index(condition)] for condition in conditions]
    else:
        raise ValueError('sample manifest does not match frozen evaluation')
    count = evaluation["raw_candidates_per_condition"]
    if (manifest["checkpoint_sha256"] != file_sha256(checkpoint)
            or manifest["filtering"] is not False or manifest["shared_noise_across_conditions"] is not True):
        raise ValueError("sample manifest does not match frozen evaluation")
    noise_ids = manifest.get("noise_ids", list(range(count)))
    if len(noise_ids) != count or len(set(noise_ids)) != count:
        raise ValueError("sampling noise identities are incomplete or repeated")
    threshold = .5 if config.get("model_name") == "conditional_vae_grid" else 0.
    cells, lookup, occurrences = [], {}, []
    expected_shape = tuple(config["model"]["input_shape"][1:])
    for condition_index, (row, condition) in enumerate(zip(selected_rows, conditions)):
        path = samples / row["file"]
        if (row["condition"] != condition or row["count"] != count or row["seed"] != manifest["seed"]
                or path.parent != samples or file_sha256(path) != row["sha256"]):
            raise ValueError("condition identity mismatch")
        with np.load(path, allow_pickle=False) as data:
            raw, binary = data["raw"], data["binary_mask"]
        if (raw.shape != (count, *expected_shape) or binary.shape != raw.shape
                or binary.dtype != np.uint8 or not np.isfinite(raw).all()
                or (threshold == .5 and ((raw < 0).any() or (raw > 1).any()))
                or not np.array_equal(binary, (raw > threshold).astype(np.uint8))):
            raise ValueError("generated raster or threshold mismatch")
        for noise_index, cell in enumerate(binary):
            key = hash_array(cell)
            if key not in lookup:
                lookup[key] = len(cells)
                cells.append(cell.copy())
            elif not np.array_equal(cells[lookup[key]], cell):
                raise ValueError("raster hash collision")
            occurrences.append({"condition_index": condition_index, "noise_index": noise_ids[noise_index],
                                "pool_index": lookup[key]})
    if shards < 1 or shards > len(cells):
        raise ValueError("invalid shard count for unique generated masks")
    output.mkdir(parents=True)
    pool, selection = output / "pool", output / "selection"
    pool.mkdir()
    selection.mkdir()
    indices = np.arange(len(cells), dtype=np.int64)
    masks = np.stack(cells)
    np.savez_compressed(pool / "candidates.npz", binary_mask=masks)
    pool_hash = file_sha256(pool / "candidates.npz")
    pool_meta = {"candidate_sha256": pool_hash, "sample_manifest_sha256": file_sha256(manifest_path),
                 "checkpoint_sha256": manifest["checkpoint_sha256"], "config_sha256": file_sha256(config_path),
                 "sampling_seed": manifest["seed"], "sampling_batch_size": manifest.get("batch_size"),
                 "training_seed": manifest.get("training_seed"),
                 "model_name": config.get("model_name", "periodic_conditional_ddpm_grid"),
                 "frequency_condition": config.get("training", {}).get("frequency_condition", True), "noise_ids": noise_ids,
                 "conditions": conditions, "targets": evaluation.get("replay_targets", conditions) if request_set == 'first' else conditions, "occurrences": occurrences,
                 "candidates": [{"mask_hash": hash_array(cell)} for cell in masks]}
    (pool / "manifest.json").write_text(json.dumps(pool_meta, indent=2), encoding="utf8")
    np.savez_compressed(selection / "selected.npz", binary_mask=masks, pool_index=indices)
    selected = {"selected_sha256": file_sha256(selection / "selected.npz"), "pool_sha256": pool_hash,
                "union_pool_indices": indices.tolist(), "query_only": True}
    (selection / "selection.json").write_text(json.dumps(selected, indent=2), encoding="utf8")
    prepare(selection, output / "inputs", shards=shards)
    return {"occurrences": len(occurrences), "unique_masks": len(cells), "shards": shards}


def merge_pools(pools: list[Path], output: Path, *, shards: int) -> dict:
    """Deduplicate exact masks across frozen batches while preserving every occurrence."""
    if output.exists():
        raise FileExistsError(output)
    if not pools:
        raise ValueError('at least one frozen pool is required')
    cells, lookup, occurrences, conditions, groups = [], {}, [], [], []
    source_hashes = set()
    used_noise: dict[tuple, set[int]] = {}
    targets = None
    for path in pools:
        meta_path = path / 'manifest.json'
        source_hash = file_sha256(meta_path)
        if source_hash in source_hashes:
            raise ValueError('duplicate source pool')
        source_hashes.add(source_hash)
        meta = json.loads(meta_path.read_text(encoding='utf8'))
        if meta.get('noise_ids') is not None:
            for condition in meta['conditions']:
                key = (meta['checkpoint_sha256'], meta.get('model_name'), meta.get('sampling_seed'), json.dumps(condition, sort_keys=True))
                ids = set(meta['noise_ids'])
                if used_noise.setdefault(key, set()) & ids:
                    raise ValueError('overlapping noise identities for the same checkpoint and condition')
                used_noise[key].update(ids)
        source = path / 'candidates.npz'
        if file_sha256(source) != meta['candidate_sha256']:
            raise ValueError('source pool hash mismatch')
        source_targets = meta.get('targets', meta['conditions'])
        if targets is None:
            targets = source_targets
        elif targets != source_targets:
            raise ValueError('source pools have different replay targets')
        with np.load(source, allow_pickle=False) as data:
            masks = data['binary_mask']
        if len(masks) != len(meta['candidates']):
            raise ValueError('source candidate count mismatch')
        mapped = []
        for mask, candidate in zip(masks, meta['candidates']):
            key = hash_array(mask)
            if key != candidate['mask_hash']:
                raise ValueError('source mask identity mismatch')
            if key not in lookup:
                lookup[key] = len(cells)
                cells.append(mask.copy())
            elif not np.array_equal(cells[lookup[key]], mask):
                raise ValueError('raster hash collision')
            mapped.append(lookup[key])
        offset = len(conditions)
        conditions.extend(meta['conditions'])
        for row in meta['occurrences']:
            occurrences.append({**row, 'condition_index': offset + row['condition_index'],
                                'pool_index': mapped[row['pool_index']]})
        groups.append({'pool_manifest_sha256': source_hash, 'condition_offset': offset,
                       'condition_count': len(meta['conditions']), 'checkpoint_sha256': meta['checkpoint_sha256'],
                       'config_sha256': meta['config_sha256'], 'sampling_seed': meta.get('sampling_seed'),
                       'sampling_batch_size': meta.get('sampling_batch_size'),
                       'training_seed': meta.get('training_seed'), 'model_name': meta.get('model_name'),
                       'frequency_condition': meta.get('frequency_condition'), 'noise_ids': meta.get('noise_ids')})
    if shards < 1 or shards > len(cells):
        raise ValueError('invalid shard count for merged masks')
    output.mkdir(parents=True)
    pool, selection = output / 'pool', output / 'selection'
    pool.mkdir()
    selection.mkdir()
    masks = np.stack(cells)
    indices = np.arange(len(masks), dtype=np.int64)
    np.savez_compressed(pool / 'candidates.npz', binary_mask=masks)
    pool_hash = file_sha256(pool / 'candidates.npz')
    meta = {'candidate_sha256': pool_hash, 'conditions': conditions, 'targets': targets,
            'occurrences': occurrences, 'source_groups': groups,
            'candidates': [{'mask_hash': hash_array(cell)} for cell in masks]}
    (pool / 'manifest.json').write_text(json.dumps(meta, indent=2), encoding='utf8')
    np.savez_compressed(selection / 'selected.npz', binary_mask=masks, pool_index=indices)
    selected = {'selected_sha256': file_sha256(selection / 'selected.npz'), 'pool_sha256': pool_hash,
                'union_pool_indices': indices.tolist(), 'query_only': True}
    (selection / 'selection.json').write_text(json.dumps(selected, indent=2), encoding='utf8')
    prepare(selection, output / 'inputs', shards=shards)
    return {'occurrences': len(occurrences), 'unique_masks': len(cells), 'shards': shards}


def freeze_retrieval(source: Path, config_path: Path, output: Path, *, method: str, shards: int,
                     request_set: str = 'first') -> dict:
    """Adapt a frozen retrieval baseline to the shared unfiltered replay pool."""
    if output.exists():
        raise FileExistsError(output)
    if method not in ('retrieval', 'retrieval_warp'):
        raise ValueError('unknown retrieval baseline')
    manifest_path = source / 'manifest.json'
    meta = json.loads(manifest_path.read_text(encoding='utf8'))
    config = yaml.safe_load(config_path.read_text(encoding='utf8'))
    if (meta['source_manifest_sha256'] != config['dataset_manifest_sha256']
            or meta['geometry_sha256'] != config['geometry_sha256']):
        raise ValueError('retrieval dataset identity mismatch')
    path = source / f'{method}.npz'
    if file_sha256(path) != meta[f'{method}_sha256']:
        raise ValueError('retrieval candidate hash mismatch')
    with np.load(path, allow_pickle=False) as data:
        masks = data['binary_mask']
    if (masks.ndim != 3 or len(masks) != meta['count'] or masks.dtype != np.uint8
            or not np.isin(masks, (0, 1)).all()):
        raise ValueError('retrieval candidate raster invalid')
    evaluation = config['evaluation']
    targets = (evaluation.get('replay_targets', evaluation.get('conditions', evaluation['main_requests']))
               if request_set == 'first' else evaluation_requests(config, request_set))
    condition = {'lower_band': meta['lower_band'], 'frequency': meta['frequency']}
    if condition not in targets:
        raise ValueError('retrieval condition is outside frozen targets')
    cells, lookup, occurrences = [], {}, []
    for index, mask in enumerate(masks):
        key = hash_array(mask)
        if key not in lookup:
            lookup[key] = len(cells)
            cells.append(mask.copy())
        elif not np.array_equal(cells[lookup[key]], mask):
            raise ValueError('raster hash collision')
        occurrences.append({'condition_index': 0, 'noise_index': index, 'pool_index': lookup[key]})
    if not 1 <= shards <= len(cells):
        raise ValueError('invalid shard count for retrieval pool')
    output.mkdir(parents=True)
    pool, selection = output / 'pool', output / 'selection'
    pool.mkdir()
    selection.mkdir()
    unique = np.stack(cells)
    indices = np.arange(len(unique), dtype=np.int64)
    np.savez_compressed(pool / 'candidates.npz', binary_mask=unique)
    pool_hash = file_sha256(pool / 'candidates.npz')
    pool_meta = {'candidate_sha256': pool_hash, 'sample_manifest_sha256': file_sha256(manifest_path),
                 'checkpoint_sha256': None, 'config_sha256': file_sha256(config_path),
                 'sampling_seed': meta['seed'], 'sampling_batch_size': None, 'training_seed': None,
                 'model_name': method, 'frequency_condition': True, 'noise_ids': list(range(len(masks))),
                 'conditions': [condition], 'targets': targets, 'occurrences': occurrences,
                 'candidates': [{'mask_hash': hash_array(cell)} for cell in unique]}
    (pool / 'manifest.json').write_text(json.dumps(pool_meta, indent=2), encoding='utf8')
    np.savez_compressed(selection / 'selected.npz', binary_mask=unique, pool_index=indices)
    selected = {'selected_sha256': file_sha256(selection / 'selected.npz'), 'pool_sha256': pool_hash,
                'union_pool_indices': indices.tolist(), 'query_only': True}
    (selection / 'selection.json').write_text(json.dumps(selected, indent=2), encoding='utf8')
    prepare(selection, output / 'inputs', shards=shards)
    return {'occurrences': len(occurrences), 'unique_masks': len(unique), 'shards': shards}


def summarize(pool: Path, coarse_summary: Path, output: Path) -> dict:
    """Cross-evaluate all original outputs; coarse hits require dense confirmation."""
    meta = json.loads((pool / "manifest.json").read_text(encoding="utf8"))
    summary = json.loads(coarse_summary.read_text(encoding="utf8"))
    if (file_sha256(pool / "candidates.npz") != meta["candidate_sha256"]
            or summary["candidate_pool_sha256"] != meta["candidate_sha256"]
            or summary["pool_manifest_sha256"] != file_sha256(pool / "manifest.json")):
        raise ValueError("coarse results belong to a different pool")
    results = summary["candidate_results"]
    if set(results) != {str(i) for i in range(len(meta["candidates"]))}:
        raise ValueError("coarse results do not cover the frozen pool")
    matrix = []
    for source_index, source in enumerate(meta["conditions"]):
        rows = [r for r in meta["occurrences"] if r["condition_index"] == source_index]
        for target_index, target in enumerate(meta.get("targets", meta["conditions"])):
            band, frequency = int(target["lower_band"]) - 1, float(target["frequency"])
            statuses = [results[str(r["pool_index"])] for r in rows]
            computed = [r for r in statuses if r["status"] == "computed"]
            if any(band < 0 or band >= len(r["lower"]) or band >= len(r["upper"]) for r in computed):
                raise ValueError("requested band missing from spectrum")
            hits = [r for r in computed if r["lower"][band] < frequency < r["upper"][band]]
            matrix.append({"source_condition": source_index, "target_condition": target_index,
                           "generated": len(rows), "computed": len(computed),
                           "solver_unresolved": len(rows) - len(computed), "coarse_hits": len(hits),
                           "coarse_hits_require_dense_confirmation": True})
    result = {"pool_manifest_sha256": file_sha256(pool / "manifest.json"),
              "coarse_summary_sha256": file_sha256(coarse_summary), "matrix": matrix}
    output.write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def prepare_dense(pool: Path, coarse_summary: Path, output: Path) -> dict:
    """Freeze every coarse hit for every evaluation target, including cross-evaluation."""
    if output.exists():
        raise FileExistsError(output)
    meta = json.loads((pool / "manifest.json").read_text(encoding="utf8"))
    summary = json.loads(coarse_summary.read_text(encoding="utf8"))
    if (file_sha256(pool / "candidates.npz") != meta["candidate_sha256"]
            or summary["candidate_pool_sha256"] != meta["candidate_sha256"]
            or summary["pool_manifest_sha256"] != file_sha256(pool / "manifest.json")):
        raise ValueError("coarse results belong to a different pool")
    results = summary["candidate_results"]
    if set(results) != {str(i) for i in range(len(meta["candidates"]))}:
        raise ValueError("coarse results do not cover the frozen pool")
    with np.load(pool / "candidates.npz", allow_pickle=False) as data:
        masks = data["binary_mask"]
    if len(masks) != len(meta["candidates"]):
        raise ValueError("candidate count differs from pool manifest")
    groups = []
    output.mkdir(parents=True)
    for target_index, target in enumerate(meta.get("targets", meta["conditions"])):
        band, frequency = int(target["lower_band"]), float(target["frequency"])
        chosen = []
        for index, cell in enumerate(masks):
            row = results[str(index)]
            if hash_array(cell) != meta["candidates"][index]["mask_hash"]:
                raise ValueError("candidate mask identity mismatch")
            if row["status"] != "computed":
                continue
            if band < 1 or band > len(row["lower"]) or band > len(row["upper"]):
                raise ValueError("requested band missing from spectrum")
            if row["lower"][band - 1] < frequency < row["upper"][band - 1]:
                chosen.append(index)
        folder = output / f"target_{target_index:02d}"
        folder.mkdir()
        candidates = []
        for index, pool_index in enumerate(chosen):
            mask = np.ascontiguousarray(masks[pool_index])
            np.save(folder / f"candidate_{index:04d}.npy", mask, allow_pickle=False)
            candidates.append({"index": index, "pool_index": pool_index, "sample_id": f"generated_{pool_index:06d}",
                               "seed": pool_index, "mask_sha256": hashlib.sha256(mask.tobytes()).hexdigest()})
        group = {"target_index": target_index, "lower_band": band, "frequency": frequency,
                 "candidates": candidates, "pool_manifest_sha256": file_sha256(pool / "manifest.json"),
                 "coarse_summary_sha256": file_sha256(coarse_summary)}
        (folder / "manifest.json").write_text(json.dumps(group, indent=2), encoding="utf8")
        groups.append({"target_index": target_index, "directory": folder.name, "selected": len(chosen),
                       "manifest_sha256": file_sha256(folder / "manifest.json")})
    result = {"pool_manifest_sha256": file_sha256(pool / "manifest.json"),
              "coarse_summary_sha256": file_sha256(coarse_summary), "groups": groups}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def prepare_shared_dense(pool: Path, coarse_summary: Path, output: Path) -> dict:
    """Freeze coarse hits and negative controls once per exact mask and band."""
    if output.exists():
        raise FileExistsError(output)
    meta_path = pool / 'manifest.json'
    meta = json.loads(meta_path.read_text(encoding='utf8'))
    coarse = json.loads(coarse_summary.read_text(encoding='utf8'))
    if (file_sha256(pool / 'candidates.npz') != meta['candidate_sha256']
            or coarse['candidate_pool_sha256'] != meta['candidate_sha256']
            or coarse['pool_manifest_sha256'] != file_sha256(meta_path)):
        raise ValueError('coarse results belong to a different pool')
    results, targets = coarse['candidate_results'], meta.get('targets', meta['conditions'])
    if set(results) != {str(i) for i in range(len(meta['candidates']))}:
        raise ValueError('coarse results do not cover the frozen pool')
    with np.load(pool / 'candidates.npz', allow_pickle=False) as data:
        masks = data['binary_mask']
    if len(masks) != len(meta['candidates']):
        raise ValueError('candidate count differs from pool manifest')
    selected: dict[tuple[int, int], set[str]] = {}
    for i, mask in enumerate(masks):
        if hash_array(mask) != meta['candidates'][i]['mask_hash']:
            raise ValueError('candidate mask identity mismatch')
        row = results[str(i)]
        if row['status'] != 'computed':
            continue
        for target in targets:
            band, frequency = int(target['lower_band']), float(target['frequency'])
            if not 1 <= band <= min(len(row['lower']), len(row['upper'])):
                raise ValueError('requested band missing from spectrum')
            if row['lower'][band - 1] < frequency < row['upper'][band - 1]:
                selected.setdefault((i, band), set()).add('coarse_hit')
    controls = []
    groups = meta.get('source_groups')
    if not groups:
        raise ValueError('shared dense selection requires merged source groups')
    for group_index, group in enumerate(groups):
        start = group['condition_offset']
        end = start + group['condition_count']
        negatives: dict[tuple[int, int], float] = {}
        for occurrence in meta['occurrences']:
            ci = occurrence['condition_index']
            if not start <= ci < end:
                continue
            index = occurrence['pool_index']
            row = results[str(index)]
            if row['status'] != 'computed':
                continue
            band = int(meta['conditions'][ci]['lower_band'])
            margins = [min(float(target['frequency']) - row['lower'][band - 1],
                           row['upper'][band - 1] - float(target['frequency']))
                       for target in targets if int(target['lower_band']) == band]
            if not margins:
                raise ValueError('source band has no replay target')
            negative_margins = [margin for margin in margins if margin <= 0]
            if negative_margins:
                negatives[(index, band)] = max(negative_margins)
        ordered = sorted(negatives, key=lambda key: (-negatives[key], key))
        closest, remainder = ordered[:4], ordered[4:]
        seed = int(hashlib.sha256((group['pool_manifest_sha256'] + ':negative-controls').encode()).hexdigest()[:16], 16)
        generator = np.random.default_rng(seed)
        random_ids = sorted(generator.choice(len(remainder), size=min(4, len(remainder)), replace=False).tolist())
        random_selection = [remainder[i] for i in random_ids]
        for reason, keys in (('closest_negative', closest), ('random_negative', random_selection)):
            for key in keys:
                selected.setdefault(key, set()).add(reason)
        controls.append({'source_group': group_index, 'seed': seed,
                         'closest': [list(x) for x in closest], 'random': [list(x) for x in random_selection]})
    output.mkdir(parents=True)
    items = []
    for ordinal, ((index, band), reasons) in enumerate(sorted(selected.items())):
        path = output / f'candidate_{ordinal:04d}.npy'
        np.save(path, masks[index], allow_pickle=False)
        items.append({'index': ordinal, 'pool_index': index, 'lower_band': band,
                      'mask_sha256': hashlib.sha256(np.ascontiguousarray(masks[index]).tobytes()).hexdigest(),
                      'file_sha256': file_sha256(path), 'reasons': sorted(reasons),
                      'frequencies': sorted({float(t['frequency']) for t in targets if int(t['lower_band']) == band})})
    result = {'pool_manifest_sha256': file_sha256(meta_path), 'coarse_summary_sha256': file_sha256(coarse_summary),
              'solver_protocol': coarse.get('solver_protocol'), 'candidates': items, 'negative_controls': controls}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def score_shared_dense(inputs: Path, results: Path, output: Path) -> dict:
    """Score each requested frequency using one refinement per mask and band."""
    manifest_path = inputs / 'manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf8'))
    rows = []
    for expected, candidate in enumerate(manifest['candidates']):
        if candidate['index'] != expected:
            raise ValueError('dense candidate indices are not contiguous')
        mask_path = inputs / f'candidate_{expected:04d}.npy'
        if file_sha256(mask_path) != candidate['file_sha256']:
            raise ValueError('dense mask file identity mismatch')
        folder = results / f'candidate_{expected:04d}'
        result_path, identity_path = folder / 'refinement.json', folder / 'identity.json'
        result = None
        if result_path.exists() or identity_path.exists():
            if not (result_path.is_file() and identity_path.is_file()):
                result = None
            else:
                identity = json.loads(identity_path.read_text(encoding='utf8'))
                result = json.loads(result_path.read_text(encoding='utf8'))
                if (identity.get('mask_sha256') != candidate['mask_sha256']
                        or identity.get('lower_band') != candidate['lower_band']
                        or identity.get('base_resolution') != 128
                        or identity.get('resolution_levels') != [160, 192]
                        or identity.get('grid_sides') != [9, 17, 25, 33]
                        or identity.get('fine_sampling_gate') is not True
                        or identity.get('tolerance') != .0005
                        or identity.get('frequency') not in candidate['frequencies']
                        or result.get('lower_band') != candidate['lower_band']
                        or result.get('frequency') != identity.get('frequency')):
                    raise ValueError('dense solver identity mismatch')
        for frequency in candidate['frequencies']:
            status, margin, uncertainty = 'unresolved', None, None
            if result is not None:
                edge = result['sampled_grids_and_refinement'][-1]
                margin = min(frequency - edge['lower_edge_frequency'], edge['upper_edge_frequency'] - frequency)
                sampling_error, resolution_error = result['sampling_error'], result['resolution_error']
                uncertainty = sampling_error + resolution_error
                if (np.isfinite([margin, sampling_error, resolution_error]).all()
                        and 0 <= sampling_error <= .0005 and 0 <= resolution_error <= .0005
                        and result['numerical_gate']):
                    if margin > uncertainty:
                        status = 'confirmed_hit'
                    elif margin < -uncertainty:
                        status = 'confirmed_miss'
            rows.append({'pool_index': candidate['pool_index'], 'lower_band': candidate['lower_band'],
                         'frequency': frequency, 'status': status, 'margin': margin, 'uncertainty': uncertainty})
    payload = {'dense_manifest_sha256': file_sha256(manifest_path), 'rows': rows}
    output.write_text(json.dumps(payload, indent=2), encoding='utf8')
    return payload


def summarize_shared(pool: Path, coarse_summary: Path, dense_inputs: Path, dense_scores: Path, output: Path) -> dict:
    """Preserve each generated occurrence and cross-target physical status."""
    meta_path, dense_path = pool / 'manifest.json', dense_inputs / 'manifest.json'
    meta = json.loads(meta_path.read_text(encoding='utf8'))
    coarse = json.loads(coarse_summary.read_text(encoding='utf8'))
    dense = json.loads(dense_path.read_text(encoding='utf8'))
    scores = json.loads(dense_scores.read_text(encoding='utf8'))
    if (file_sha256(pool / 'candidates.npz') != meta['candidate_sha256']
            or coarse['candidate_pool_sha256'] != meta['candidate_sha256']
            or coarse['pool_manifest_sha256'] != file_sha256(meta_path)
            or dense['pool_manifest_sha256'] != file_sha256(meta_path)
            or dense['coarse_summary_sha256'] != file_sha256(coarse_summary)
            or scores['dense_manifest_sha256'] != file_sha256(dense_path)):
        raise ValueError('shared replay provenance mismatch')
    status = {(r['pool_index'], r['lower_band'], r['frequency']): r for r in scores['rows']}
    if len(status) != len(scores['rows']):
        raise ValueError('duplicate dense score')
    targets = meta.get('targets', meta['conditions'])
    occurrences, matrix = [], []
    groups = meta['source_groups']
    for group_index, group in enumerate(groups):
        start, end = group['condition_offset'], group['condition_offset'] + group['condition_count']
        for ci in range(start, end):
            source = meta['conditions'][ci]
            original = [x for x in meta['occurrences'] if x['condition_index'] == ci]
            for target_index, target in enumerate(targets):
                band, frequency = int(target['lower_band']), float(target['frequency'])
                target_rows = []
                for occurrence in original:
                    index = occurrence['pool_index']
                    scored = status.get((index, band, frequency))
                    outcome = scored['status'] if scored else 'unresolved'
                    target_rows.append(outcome)
                    occurrences.append({'source_group': group_index, 'training_seed': group['training_seed'],
                        'model_name': group['model_name'], 'frequency_condition': group['frequency_condition'],
                        'sampling_seed': group['sampling_seed'], 'sampling_batch_size': group['sampling_batch_size'],
                        'noise_id': occurrence['noise_index'],
                        'pool_index': index, 'source_condition': source, 'target': target,
                        'status': outcome, 'margin': scored['margin'] if scored else None})
                matrix.append({'source_group': group_index, 'condition_index': ci, 'target_index': target_index,
                               'generated': len(original), 'confirmed_hit': target_rows.count('confirmed_hit'),
                               'confirmed_miss': target_rows.count('confirmed_miss'),
                               'unresolved': target_rows.count('unresolved')})
    payload = {'pool_manifest_sha256': file_sha256(meta_path), 'dense_scores_sha256': file_sha256(dense_scores),
               'matrix': matrix, 'occurrences': occurrences}
    output.write_text(json.dumps(payload, indent=2), encoding='utf8')
    return payload


def summarize_verified(pool: Path, coarse_summary: Path, dense_inputs: Path, verified: Path, output: Path) -> dict:
    """Count dense-confirmed hits against every original, unfiltered occurrence."""
    meta = json.loads((pool / "manifest.json").read_text(encoding="utf8"))
    coarse = json.loads(coarse_summary.read_text(encoding="utf8"))
    dense = json.loads((dense_inputs / "manifest.json").read_text(encoding="utf8"))
    pool_digest, coarse_digest = file_sha256(pool / "manifest.json"), file_sha256(coarse_summary)
    if (file_sha256(pool / "candidates.npz") != meta["candidate_sha256"]
            or coarse["candidate_pool_sha256"] != meta["candidate_sha256"]
            or coarse["pool_manifest_sha256"] != pool_digest
            or dense["pool_manifest_sha256"] != pool_digest or dense["coarse_summary_sha256"] != coarse_digest
            or len(dense["groups"]) != len(meta.get("targets", meta["conditions"]))):
        raise ValueError("replay provenance mismatch")
    results = coarse["candidate_results"]
    if set(results) != {str(i) for i in range(len(meta["candidates"]))}:
        raise ValueError("coarse results do not cover the frozen pool")
    matrix = []
    for target_index, target in enumerate(meta.get("targets", meta["conditions"])):
        group = dense["groups"][target_index]
        input_path = dense_inputs / group["directory"] / "manifest.json"
        if group["target_index"] != target_index or file_sha256(input_path) != group["manifest_sha256"]:
            raise ValueError("dense input identity mismatch")
        inputs = json.loads(input_path.read_text(encoding="utf8"))
        band, frequency = int(target["lower_band"]), float(target["frequency"])
        if (inputs["target_index"] != target_index or inputs["lower_band"] != band
                or inputs["frequency"] != frequency or inputs["pool_manifest_sha256"] != pool_digest
                or inputs["coarse_summary_sha256"] != coarse_digest):
            raise ValueError("dense target identity mismatch")
        expected = {int(i) for i, r in results.items() if r["status"] == "computed"
                    and r["lower"][band - 1] < frequency < r["upper"][band - 1]}
        candidates = inputs["candidates"]
        if (len(candidates) != group["selected"] or len(candidates) != len(expected)
                or {r["pool_index"] for r in candidates} != expected
                or [r["index"] for r in candidates] != list(range(len(candidates)))):
            raise ValueError("dense candidates do not cover all coarse hits")
        extracted_path = verified / group["directory"] / "manifest.json"
        evaluated = {}
        if candidates and extracted_path.exists():
            extracted = json.loads(extracted_path.read_text(encoding="utf8"))
            if (extracted["input_manifest_sha256"] != file_sha256(input_path)
                    or extracted["expected"] != len(candidates)
                    or file_sha256(extracted_path.parent / "positive.h5") != extracted["positive_h5_sha256"]
                    or len(extracted["candidates"]) != len(candidates)):
                raise ValueError("verified results identity mismatch")
            for candidate, row in zip(candidates, extracted["candidates"]):
                if row["index"] != candidate["index"] or row["sample_id"] != candidate["sample_id"]:
                    raise ValueError("verified candidate mapping mismatch")
                evaluated[candidate["pool_index"]] = row
        for source_index in range(len(meta["conditions"])):
            occurrences = [r for r in meta["occurrences"] if r["condition_index"] == source_index]
            counts = {"confirmed_hit": 0, "coarse_negative": 0, "solver_unresolved": 0,
                      "dense_pending": 0, "dense_not_confirmed": 0}
            for occurrence in occurrences:
                index = occurrence["pool_index"]
                if results[str(index)]["status"] != "computed":
                    key = "solver_unresolved"
                elif index not in expected:
                    key = "coarse_negative"
                elif index not in evaluated:
                    key = "dense_pending"
                elif evaluated[index]["target_hit"]:
                    key = "confirmed_hit"
                else:
                    key = "dense_not_confirmed"
                counts[key] += 1
            count = len(occurrences)
            matrix.append({"source_condition": source_index, "target_condition": target_index,
                           "generated": count, **counts,
                           "confirmed_hit_fraction_of_all_generated": counts["confirmed_hit"] / count if count else None,
                           "complete_dense_replay": counts["dense_pending"] == 0 and counts["solver_unresolved"] == 0})
    result = {"pool_manifest_sha256": pool_digest, "coarse_summary_sha256": coarse_digest,
              "dense_manifest_sha256": file_sha256(dense_inputs / "manifest.json"), "matrix": matrix}
    output.write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    frozen = sub.add_parser("freeze")
    for name in ("samples", "checkpoint", "config", "output"):
        frozen.add_argument(f"--{name}", type=Path, required=True)
    frozen.add_argument("--shards", type=int, required=True)
    frozen.add_argument("--request-set", choices=("first", "main", "reserved", "all"), default="first")
    merged = sub.add_parser("merge")
    merged.add_argument("--pools", type=Path, nargs="+", required=True)
    merged.add_argument("--output", type=Path, required=True)
    merged.add_argument("--shards", type=int, required=True)
    retrieval = sub.add_parser("freeze-retrieval")
    for name in ("source", "config", "output"):
        retrieval.add_argument(f"--{name}", type=Path, required=True)
    retrieval.add_argument("--method", choices=("retrieval", "retrieval_warp"), required=True)
    retrieval.add_argument("--shards", type=int, required=True)
    retrieval.add_argument("--request-set", choices=("first", "main", "reserved", "all"), default="first")
    gather = sub.add_parser("summarize")
    for name in ("pool", "coarse-summary", "output"):
        gather.add_argument(f"--{name}", type=Path, required=True)
    dense = sub.add_parser("prepare-dense")
    for name in ("pool", "coarse-summary", "output"):
        dense.add_argument(f"--{name}", type=Path, required=True)
    shared = sub.add_parser("prepare-shared-dense")
    for name in ("pool", "coarse-summary", "output"):
        shared.add_argument(f"--{name}", type=Path, required=True)
    scored = sub.add_parser("score-shared-dense")
    for name in ("inputs", "results", "output"):
        scored.add_argument(f"--{name}", type=Path, required=True)
    shared_summary = sub.add_parser("summarize-shared")
    for name in ("pool", "coarse-summary", "dense-inputs", "dense-scores", "output"):
        shared_summary.add_argument(f"--{name}", type=Path, required=True)
    verified = sub.add_parser("summarize-verified")
    for name in ("pool", "coarse-summary", "dense-inputs", "verified", "output"):
        verified.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "freeze":
        result = freeze(args.samples, args.checkpoint, args.config, args.output, shards=args.shards,
                        request_set=args.request_set)
    elif args.command == "merge":
        result = merge_pools(args.pools, args.output, shards=args.shards)
    elif args.command == "freeze-retrieval":
        result = freeze_retrieval(args.source, args.config, args.output, method=args.method, shards=args.shards,
                                  request_set=args.request_set)
    elif args.command == "summarize":
        result = summarize(args.pool, args.coarse_summary, args.output)
    elif args.command == "prepare-dense":
        result = prepare_dense(args.pool, args.coarse_summary, args.output)
    elif args.command == "prepare-shared-dense":
        result = prepare_shared_dense(args.pool, args.coarse_summary, args.output)
    elif args.command == "score-shared-dense":
        result = score_shared_dense(args.inputs, args.results, args.output)
    elif args.command == "summarize-shared":
        result = summarize_shared(args.pool, args.coarse_summary, args.dense_inputs, args.dense_scores, args.output)
    else:
        result = summarize_verified(args.pool, args.coarse_summary, args.dense_inputs, args.verified, args.output)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
