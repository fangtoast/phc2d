"""Freeze fair refinement assignments for pre-split candidate fields."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_balanced_assignment import assign


def prepare(pool: Path, coarse: Path, output: Path, *, frequencies: tuple[float, ...], quota: int) -> dict:
    """Assign coarse gaps once per cell; preserve frozen groups and split identities."""
    if output.exists():
        raise FileExistsError(output)
    if not frequencies or quota < 1 or not np.isfinite(frequencies).all():
        raise ValueError('invalid frequency or quota')
    manifest_path = pool / 'manifest.json'
    frozen = json.loads(manifest_path.read_text(encoding='utf8'))
    if file_sha256(pool / 'candidates.npz') != frozen['candidate_sha256']:
        raise ValueError('frozen geometry hash mismatch')
    result = json.loads(coarse.read_text(encoding='utf8'))
    original = frozen['candidates']
    if (result.get('candidate_pool_sha256') != frozen['candidate_sha256']
            or result.get('pool_manifest_sha256') != file_sha256(manifest_path)):
        raise ValueError('coarse results do not match frozen candidate pool')
    if result['computed'] != len(original) or result['physical_unique'] != len(original):
        raise ValueError('coarse evaluation incomplete')
    rows = []
    for i, row in enumerate(original):
        cell = result['candidate_results'].get(str(i))
        if row['index'] != i or row['split'] not in ('validation', 'test') or not cell or cell['status'] != 'computed':
            raise ValueError('invalid frozen candidate identity')
        lower, upper = cell['lower'], cell['upper']
        if len(lower) != len(frequencies) or len(upper) != len(frequencies):
            raise ValueError('coarse pair count differs')
        pairs = [j + 1 for j, (a, b) in enumerate(zip(lower, upper)) if np.isfinite(a) and np.isfinite(b) and a < b]
        rows.append({'mask_key': row['mask_key'], 'group': row['group'], 'split': row['split'], 'valid_pairs': pairs})
    assignment = assign(rows, {'validation': quota, 'test': quota}, band_pairs=len(frequencies))
    by_key = {row['mask_key']: i for i, row in enumerate(original)}
    by_group = {}
    for chosen in assignment['assignment']:
        by_group.setdefault((chosen['split'], chosen['lower_band']), []).append(by_key[chosen['mask_key']])
    output.mkdir(parents=True)
    with np.load(pool / 'candidates.npz') as data:
        for (split, band), ids in sorted(by_group.items()):
            folder = output / f'{split}_b{band:02d}'
            folder.mkdir()
            entries = []
            for index, source in enumerate(ids):
                row = original[source]
                mask = data['binary_mask'][source].astype(np.uint8)
                if hash_raster_content(mask, material_kind='binary') != row['mask_key']:
                    raise ValueError('candidate mask identity mismatch')
                np.save(folder / f'candidate_{index:04d}.npy', mask, allow_pickle=False)
                entries.append({**row, 'index': index, 'coarse_index': source,
                                'mask_sha256': hashlib.sha256(mask.tobytes()).hexdigest()})
            (folder / 'manifest.json').write_text(json.dumps({'lower_band': band,
                'frequency': frequencies[band - 1], 'frozen_manifest_sha256': file_sha256(manifest_path),
                'coarse_results_sha256': file_sha256(coarse), 'candidates': entries}, indent=2), encoding='utf8')
    summary = {'frozen_manifest_sha256': file_sha256(manifest_path), 'coarse_results_sha256': file_sha256(coarse),
               'quota': quota, 'splits': assignment['splits'],
               'groups': [{'split': s, 'band': b, 'count': len(ids), 'frequency': frequencies[b - 1]}
                          for (s, b), ids in sorted(by_group.items())]}
    (output / 'manifest.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary
