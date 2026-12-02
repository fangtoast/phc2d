"""Reuse completed dense refinement artifacts for exact mask/band identities.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.solvers.mpb_parallel import hash_array


def merge_scores(previous_pool: Path, previous_inputs: Path, previous_scores: Path,
                 current_pool: Path, current_inputs: Path, current_scores: Path, output: Path) -> dict:
    """Reuse all scored mask/band/target results in a new pool without solving again."""
    if output.exists():
        raise FileExistsError(output)
    old_meta = json.loads((previous_pool / 'manifest.json').read_text(encoding='utf8'))
    new_meta = json.loads((current_pool / 'manifest.json').read_text(encoding='utf8'))
    old_input = json.loads((previous_inputs / 'manifest.json').read_text(encoding='utf8'))
    new_input = json.loads((current_inputs / 'manifest.json').read_text(encoding='utf8'))
    old_scores = json.loads(previous_scores.read_text(encoding='utf8'))
    new_scores = json.loads(current_scores.read_text(encoding='utf8'))
    for pool, meta, inputs, input_path, scores in ((previous_pool, old_meta, old_input, previous_inputs, old_scores),
                                                   (current_pool, new_meta, new_input, current_inputs, new_scores)):
        if (file_sha256(pool / 'candidates.npz') != meta['candidate_sha256']
                or inputs['pool_manifest_sha256'] != file_sha256(pool / 'manifest.json')
                or scores['dense_manifest_sha256'] != file_sha256(input_path / 'manifest.json')):
            raise ValueError('dense score source identity mismatch')
        expected = {(x['pool_index'], x['lower_band'], float(f)) for x in inputs['candidates'] for f in x['frequencies']}
        actual = {(x['pool_index'], x['lower_band'], float(x['frequency'])) for x in scores['rows']}
        if expected != actual or len(actual) != len(scores['rows']):
            raise ValueError('dense score rows differ from their frozen input')
    if not old_input.get('solver_protocol') or old_input['solver_protocol'] != new_input.get('solver_protocol'):
        raise ValueError('dense score solver protocols differ')
    with np.load(previous_pool / 'candidates.npz', allow_pickle=False) as data:
        old_masks = data['binary_mask']
    with np.load(current_pool / 'candidates.npz', allow_pickle=False) as data:
        new_masks = data['binary_mask']
    if len(old_masks) != len(old_meta['candidates']) or len(new_masks) != len(new_meta['candidates']):
        raise ValueError('dense score pool length mismatch')
    for inputs, masks in ((old_input, old_masks), (new_input, new_masks)):
        for row in inputs['candidates']:
            index = row['pool_index']
            if (not 0 <= index < len(masks)
                    or hashlib.sha256(np.ascontiguousarray(masks[index]).tobytes()).hexdigest() != row['mask_sha256']):
                raise ValueError('dense score input mask mismatch')
    lookup = {}
    for index, mask in enumerate(new_masks):
        digest = hash_array(mask)
        if digest != new_meta['candidates'][index]['mask_hash'] or digest in lookup:
            raise ValueError('current pool mask identity mismatch')
        lookup[digest] = index
    mapped = {}
    for index, mask in enumerate(old_masks):
        digest = hash_array(mask)
        if digest != old_meta['candidates'][index]['mask_hash']:
            raise ValueError('previous pool mask identity mismatch')
        if digest in lookup:
            target = lookup[digest]
            if not np.array_equal(mask, new_masks[target]):
                raise ValueError('dense score mask hash collision')
            mapped[index] = target
    targets = {(int(x['lower_band']), float(x['frequency'])) for x in new_meta['targets']}
    rows = {(x['pool_index'], x['lower_band'], float(x['frequency'])): dict(x) for x in new_scores['rows']}
    prior_score_hash = file_sha256(previous_scores)
    added = replaced = 0
    for row in old_scores['rows']:
        if row['pool_index'] not in mapped or (int(row['lower_band']), float(row['frequency'])) not in targets:
            continue
        target_index = mapped[row['pool_index']]
        key = (target_index, row['lower_band'], float(row['frequency']))
        candidate = dict(row, pool_index=target_index,
                         prior_score_source={'scores_sha256': prior_score_hash, 'pool_index': row['pool_index']})
        current = rows.get(key)
        if current is None:
            rows[key] = candidate
            added += 1
        elif current['status'] == 'unresolved' and row['status'] != 'unresolved':
            rows[key] = candidate
            replaced += 1
        elif current['status'] != 'unresolved' and row['status'] != 'unresolved':
            if current['status'] != row['status'] or abs(current['margin'] - row['margin']) > 1e-10:
                raise ValueError('matching dense scores disagree')
    payload = {'dense_manifest_sha256': file_sha256(current_inputs / 'manifest.json'), 'rows': list(rows.values()),
               'prior_pool_manifest_sha256': file_sha256(previous_pool / 'manifest.json'),
               'prior_dense_manifest_sha256': file_sha256(previous_inputs / 'manifest.json'),
               'prior_scores_sha256': prior_score_hash, 'current_scores_sha256': file_sha256(current_scores),
               'mapped_masks': len(mapped), 'added_rows': added, 'replaced_unresolved_rows': replaced}
    output.write_text(json.dumps(payload, indent=2), encoding='utf8')
    return {'mapped_masks': len(mapped), 'added_rows': added, 'replaced_unresolved_rows': replaced}


def materialize(previous_inputs: Path, previous_results: Path, current_inputs: Path, output: Path) -> dict:
    """Copy completed matching refinements into the new results namespace."""
    if output.exists():
        raise FileExistsError(output)
    old_path, new_path = previous_inputs / 'manifest.json', current_inputs / 'manifest.json'
    old, new = (json.loads(p.read_text(encoding='utf8')) for p in (old_path, new_path))
    if not old.get('solver_protocol') or old['solver_protocol'] != new.get('solver_protocol'):
        raise ValueError('dense solver implementation or environment differs')
    lookup = {}
    for row in old['candidates']:
        index = row['index']
        if file_sha256(previous_inputs / f'candidate_{index:04d}.npy') != row['file_sha256']:
            raise ValueError('previous dense mask identity mismatch')
        folder = previous_results / f'candidate_{index:04d}'
        identity_path, result_path = folder / 'identity.json', folder / 'refinement.json'
        if not identity_path.is_file() or not result_path.is_file():
            continue
        identity = json.loads(identity_path.read_text(encoding='utf8'))
        result = json.loads(result_path.read_text(encoding='utf8'))
        if (identity.get('mask_sha256') != row['mask_sha256'] or identity.get('lower_band') != row['lower_band']
                or identity.get('base_resolution') != 128 or identity.get('resolution_levels') != [160, 192]
                or identity.get('grid_sides') != [9, 17, 25, 33] or identity.get('fine_sampling_gate') is not True
                or identity.get('tolerance') != .0005 or result.get('lower_band') != row['lower_band']):
            raise ValueError('previous dense solver identity mismatch')
        lookup.setdefault((row['mask_sha256'], row['lower_band']), []).append((row, identity, folder))
    output.mkdir(parents=True)
    reused = []
    for row in new['candidates']:
        index = row['index']
        current_mask = current_inputs / f'candidate_{index:04d}.npy'
        if file_sha256(current_mask) != row['file_sha256']:
            raise ValueError('current dense mask identity mismatch')
        for prior, identity, folder in lookup.get((row['mask_sha256'], row['lower_band']), []):
            if identity['frequency'] != row['frequencies'][0]:
                continue
            if not np.array_equal(np.load(current_mask, allow_pickle=False),
                                  np.load(previous_inputs / f"candidate_{prior['index']:04d}.npy", allow_pickle=False)):
                raise ValueError('dense raster hash collision')
            destination = output / f'candidate_{index:04d}'
            shutil.copytree(folder, destination)
            reused.append({'index': index, 'prior_index': prior['index'],
                           'prior_identity_sha256': file_sha256(folder / 'identity.json'),
                           'prior_result_sha256': file_sha256(folder / 'refinement.json')})
            break
    result = {'previous_manifest_sha256': file_sha256(old_path), 'current_manifest_sha256': file_sha256(new_path),
              'reused': reused, 'pending': len(new['candidates']) - len(reused)}
    (output / 'dense_cache.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('previous-inputs', 'previous-results', 'current-inputs', 'output'):
        parser.add_argument(f'--{name}', type=Path, required=True)
    args = parser.parse_args()
    result = materialize(args.previous_inputs, args.previous_results, args.current_inputs, args.output)
    print(json.dumps({'reused': len(result['reused']), 'pending': result['pending']}))


if __name__ == '__main__':
    main()
