"""Reuse exact-mask coarse spectra between frozen generative batches.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.replay.generated_masks import solver_config
from phc2d.replay.protocol_identity import solver_protocol_identity
from phc2d.solvers.mpb_parallel import hash_array
from phc2d.workflows.data.gap_acquisition.online_batch import prepare


def plan(previous_pool: Path, previous_summary: Path, previous_inputs: Path, previous_results: Path,
         current_pool: Path, output: Path, *, shards: int, code_root: Path, environment_sha256: str) -> dict:
    """Freeze cache mapping and new queries while preserving current pool identities."""
    if output.exists():
        raise FileExistsError(output)
    prior_path, current_path = previous_pool / 'manifest.json', current_pool / 'manifest.json'
    prior, current = (json.loads(p.read_text(encoding='utf8')) for p in (prior_path, current_path))
    summary = json.loads(previous_summary.read_text(encoding='utf8'))
    protocol = solver_protocol_identity(code_root, environment_sha256)
    if summary.get('solver_protocol') != protocol:
        raise ValueError('prior solver implementation or environment differs')
    if (file_sha256(previous_pool / 'candidates.npz') != prior['candidate_sha256']
            or file_sha256(current_pool / 'candidates.npz') != current['candidate_sha256']
            or summary['candidate_pool_sha256'] != prior['candidate_sha256']
            or summary['pool_manifest_sha256'] != file_sha256(prior_path)):
        raise ValueError('coarse cache provenance mismatch')
    old_results = summary['candidate_results']
    if set(old_results) != {str(i) for i in range(len(prior['candidates']))}:
        raise ValueError('prior coarse results are incomplete')
    input_manifest = json.loads((previous_inputs / 'manifest.json').read_text(encoding='utf8'))
    if input_manifest['selection_sha256'] != summary['selection_sha256']:
        raise ValueError('prior shard selection identity mismatch')
    previous_shards = input_manifest['shards']
    points, _ = build_full_bz_grid(9)
    identity_hashes = []
    for shard in previous_shards:
        identity_path = previous_results / f"shard_{shard['index']:02d}" / 'identity.json'
        identity = json.loads(identity_path.read_text(encoding='utf8'))
        if (file_sha256(previous_inputs / shard['file']) != shard['sha256']
                or identity['source_sha256'] != shard['sha256']
                or identity['solver'] != asdict(solver_config(64))
                or not np.array_equal(identity['k_points'], points)):
            raise ValueError('prior solver protocol differs from the current coarse protocol')
        identity_hashes.append(file_sha256(identity_path))
    with np.load(previous_pool / 'candidates.npz', allow_pickle=False) as data:
        old_masks = data['binary_mask']
    with np.load(current_pool / 'candidates.npz', allow_pickle=False) as data:
        new_masks = data['binary_mask']
    if len(old_masks) != len(prior['candidates']) or len(new_masks) != len(current['candidates']):
        raise ValueError('candidate pool count mismatch')
    lookup = {}
    for index, mask in enumerate(old_masks):
        digest = hash_array(mask)
        if digest != prior['candidates'][index]['mask_hash']:
            raise ValueError('prior mask identity mismatch')
        if old_results[str(index)]['status'] == 'computed':
            lookup.setdefault(digest, []).append(index)
    reused, pending = {}, []
    for index, mask in enumerate(new_masks):
        digest = hash_array(mask)
        if digest != current['candidates'][index]['mask_hash']:
            raise ValueError('current mask identity mismatch')
        match = next((i for i in lookup.get(digest, []) if np.array_equal(old_masks[i], mask)), None)
        if match is None:
            pending.append(index)
        else:
            reused[str(index)] = match
    if pending and not 1 <= shards <= len(pending):
        raise ValueError('invalid shard count for uncached masks')
    output.mkdir(parents=True)
    result = {'previous_pool_manifest_sha256': file_sha256(prior_path),
              'previous_summary_sha256': file_sha256(previous_summary),
              'current_pool_manifest_sha256': file_sha256(current_path),
              'current_pool_sha256': current['candidate_sha256'], 'prior_solver_identity_sha256': identity_hashes,
              'solver_protocol': protocol,
              'reused': reused, 'pending': pending}
    (output / 'cache.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    if pending:
        selection = output / 'selection'
        selection.mkdir()
        indices = np.asarray(pending, dtype=np.int64)
        np.savez_compressed(selection / 'selected.npz', binary_mask=new_masks[indices], pool_index=indices)
        selected = {'selected_sha256': file_sha256(selection / 'selected.npz'),
                    'pool_sha256': current['candidate_sha256'], 'union_pool_indices': pending, 'query_only': True}
        (selection / 'selection.json').write_text(json.dumps(selected, indent=2), encoding='utf8')
        prepare(selection, output / 'inputs', shards=shards)
    return {'reused': len(reused), 'pending': len(pending), 'shards': shards if pending else 0}


def combine(cache: Path, previous_pool: Path, previous_summary: Path, current_pool: Path,
            new_summary: Path | None, output: Path) -> dict:
    """Combine verified new solves and cached spectra without changing occurrences."""
    mapping = json.loads(cache.read_text(encoding='utf8'))
    if (mapping['previous_pool_manifest_sha256'] != file_sha256(previous_pool / 'manifest.json')
            or mapping['previous_summary_sha256'] != file_sha256(previous_summary)
            or mapping['current_pool_manifest_sha256'] != file_sha256(current_pool / 'manifest.json')):
        raise ValueError('coarse cache inputs changed')
    prior = json.loads(previous_summary.read_text(encoding='utf8'))
    current = json.loads((current_pool / 'manifest.json').read_text(encoding='utf8'))
    previous_meta = json.loads((previous_pool / 'manifest.json').read_text(encoding='utf8'))
    if (file_sha256(previous_pool / 'candidates.npz') != previous_meta['candidate_sha256']
            or file_sha256(current_pool / 'candidates.npz') != current['candidate_sha256']):
        raise ValueError('coarse cache candidate pool changed')
    pending = set(mapping['pending'])
    computed = {}
    if pending:
        if new_summary is None:
            raise ValueError('new coarse results are required')
        new = json.loads(new_summary.read_text(encoding='utf8'))
        if (new['candidate_pool_sha256'] != current['candidate_sha256']
                or new['pool_manifest_sha256'] != file_sha256(current_pool / 'manifest.json')
                or new.get('solver_protocol') != mapping['solver_protocol']
                or {int(i) for i in new['candidate_results']} != pending):
            raise ValueError('new coarse results do not match pending queries')
        computed.update(new['candidate_results'])
    for index, old_index in mapping['reused'].items():
        row = dict(prior['candidate_results'][str(old_index)])
        if row['status'] != 'computed':
            raise ValueError('failed coarse result cannot be reused')
        row['original_solve_time_s'] = row.get('solve_time_s')
        row['solve_time_s'] = 0.0
        row['reused_from'] = {'summary_sha256': file_sha256(previous_summary), 'pool_index': old_index}
        computed[index] = row
    if set(computed) != {str(i) for i in range(len(current['candidates']))}:
        raise ValueError('combined coarse results do not cover current pool')
    result = {'experiment_id': 'EXP-INV-027', 'candidate_pool_sha256': current['candidate_sha256'],
              'pool_manifest_sha256': file_sha256(current_pool / 'manifest.json'), 'candidate_results': computed,
              'solver_protocol': mapping['solver_protocol'],
              'cache_sha256': file_sha256(cache), 'physical_unique': len(pending), 'reused_count': len(mapping['reused'])}
    output.write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    planned = sub.add_parser('plan')
    for name in ('previous-pool', 'previous-summary', 'previous-inputs', 'previous-results', 'current-pool', 'output'):
        planned.add_argument(f'--{name}', type=Path, required=True)
    planned.add_argument('--shards', type=int, required=True)
    planned.add_argument('--code-root', type=Path, required=True)
    planned.add_argument('--environment-sha256', required=True)
    combined = sub.add_parser('combine')
    for name in ('cache', 'previous-pool', 'previous-summary', 'current-pool', 'output'):
        combined.add_argument(f'--{name}', type=Path, required=True)
    combined.add_argument('--new-summary', type=Path)
    args = parser.parse_args()
    if args.command == 'plan':
        result = plan(args.previous_pool, args.previous_summary, args.previous_inputs, args.previous_results,
                      args.current_pool, args.output, shards=args.shards, code_root=args.code_root,
                      environment_sha256=args.environment_sha256)
    else:
        result = combine(args.cache, args.previous_pool, args.previous_summary, args.current_pool,
                         args.new_summary, args.output)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
