"""Reuse completed dense refinement artifacts for exact mask/band identities.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256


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
