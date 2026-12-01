"""Complete unresolved paired comparisons without changing the initial replay.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256


def prepare(pool: Path, coarse: Path, initial_inputs: Path, initial_scores: Path,
            summary: Path, output: Path) -> dict:
    """Select previously unrefined mask/band pairs used by paired comparisons."""
    if output.exists():
        raise FileExistsError(output)
    pool_path, input_path = pool / 'manifest.json', initial_inputs / 'manifest.json'
    meta, coarse_data, initial, scores, physical = (json.loads(p.read_text(encoding='utf8')) for p in
        (pool_path, coarse, input_path, initial_scores, summary))
    pool_hash, coarse_hash = file_sha256(pool_path), file_sha256(coarse)
    if (file_sha256(pool / 'candidates.npz') != meta['candidate_sha256']
            or coarse_data['pool_manifest_sha256'] != pool_hash
            or coarse_data['candidate_pool_sha256'] != meta['candidate_sha256']
            or initial['pool_manifest_sha256'] != pool_hash or initial['coarse_summary_sha256'] != coarse_hash
            or scores['dense_manifest_sha256'] != file_sha256(input_path)
            or physical['pool_manifest_sha256'] != pool_hash
            or physical['dense_scores_sha256'] != file_sha256(initial_scores)
            or not initial.get('solver_protocol')):
        raise ValueError('paired supplement input identity mismatch')
    existing = {(r['pool_index'], r['lower_band']) for r in initial['candidates']}
    chosen = {(r['pool_index'], r['target']['lower_band']) for r in physical['occurrences']
              if r['status'] == 'unresolved' and r['source_condition']['lower_band'] == r['target']['lower_band']
              and (r['pool_index'], r['target']['lower_band']) not in existing}
    with np.load(pool / 'candidates.npz', allow_pickle=False) as data:
        masks = data['binary_mask']
    output.mkdir(parents=True)
    candidates = []
    for index, (pool_index, band) in enumerate(sorted(chosen)):
        if not 0 <= pool_index < len(masks):
            raise ValueError('pool index out of bounds')
        mask = np.ascontiguousarray(masks[pool_index], dtype=np.uint8)
        path = output / f'candidate_{index:04d}.npy'
        np.save(path, mask, allow_pickle=False)
        frequencies = sorted({float(t['frequency']) for t in meta['targets'] if t['lower_band'] == band})
        if not frequencies:
            raise ValueError('missing paired frequencies')
        candidates.append({'index': index, 'pool_index': pool_index, 'lower_band': band,
            'mask_sha256': hashlib.sha256(mask.tobytes()).hexdigest(), 'file_sha256': file_sha256(path),
            'reasons': ['paired_unresolved_supplement'], 'frequencies': frequencies})
    result = {'pool_manifest_sha256': pool_hash, 'coarse_summary_sha256': coarse_hash,
              'solver_protocol': initial['solver_protocol'], 'initial_dense_manifest_sha256': file_sha256(input_path),
              'initial_physical_summary_sha256': file_sha256(summary), 'candidates': candidates}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return {'candidates': len(candidates)}


def combine(initial_inputs: Path, initial_results: Path, extra_inputs: Path, extra_results: Path, output: Path) -> dict:
    """Create a provenance-checked combined view without copying solver outputs."""
    if output.exists():
        raise FileExistsError(output)
    paths = (initial_inputs / 'manifest.json', extra_inputs / 'manifest.json')
    initial, extra = (json.loads(p.read_text(encoding='utf8')) for p in paths)
    if (extra['initial_dense_manifest_sha256'] != file_sha256(paths[0])
            or any(initial[k] != extra[k] for k in ('pool_manifest_sha256', 'coarse_summary_sha256', 'solver_protocol'))):
        raise ValueError('paired supplement protocol mismatch')
    keys = set()
    inputs, results = output / 'inputs', output / 'results'
    inputs.mkdir(parents=True)
    results.mkdir()
    candidates = []
    for manifest, source_inputs, source_results in ((initial, initial_inputs, initial_results),
                                                     (extra, extra_inputs, extra_results)):
        for row in manifest['candidates']:
            key = (row['pool_index'], row['lower_band'])
            if key in keys:
                raise ValueError('duplicate paired supplement')
            keys.add(key)
            mask = source_inputs / f"candidate_{row['index']:04d}.npy"
            folder = source_results / f"candidate_{row['index']:04d}"
            if file_sha256(mask) != row['file_sha256'] or not (folder / 'identity.json').is_file() or not (folder / 'refinement.json').is_file():
                raise ValueError('incomplete or changed paired supplement result')
            new_index = len(candidates)
            (inputs / f'candidate_{new_index:04d}.npy').symlink_to(mask.resolve())
            (results / f'candidate_{new_index:04d}').symlink_to(folder.resolve(), target_is_directory=True)
            candidates.append(dict(row, index=new_index))
    merged = {k: initial[k] for k in ('pool_manifest_sha256', 'coarse_summary_sha256', 'solver_protocol')}
    merged.update(candidates=candidates, source_dense_manifests=[file_sha256(p) for p in paths])
    (inputs / 'manifest.json').write_text(json.dumps(merged, indent=2), encoding='utf8')
    return {'candidates': len(candidates)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    planned = sub.add_parser('prepare')
    for name in ('pool', 'coarse', 'initial-inputs', 'initial-scores', 'summary', 'output'):
        planned.add_argument('--' + name, type=Path, required=True)
    merged = sub.add_parser('combine')
    for name in ('initial-inputs', 'initial-results', 'extra-inputs', 'extra-results', 'output'):
        merged.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    if args.command == 'prepare':
        result = prepare(args.pool, args.coarse, args.initial_inputs, args.initial_scores, args.summary, args.output)
    else:
        result = combine(args.initial_inputs, args.initial_results, args.extra_inputs, args.extra_results, args.output)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
