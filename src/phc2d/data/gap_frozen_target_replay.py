"""Freeze target-aware replay selections from pre-split guided fields."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256


def prepare(pool: Path, coarse: Path, output: Path, *, lower_band: int,
            frequencies: tuple[float, ...], quota: int) -> dict:
    """Select first coarse hits per frozen split and focus without reassigning parents."""
    if output.exists():
        raise FileExistsError(output)
    if lower_band < 1 or quota < 1 or not frequencies or len(set(frequencies)) != len(frequencies) or not np.isfinite(frequencies).all():
        raise ValueError('invalid band, frequency or quota')
    manifest_path = pool / 'manifest.json'
    source = json.loads(manifest_path.read_text(encoding='utf8'))
    if source.get('schema') != 'phc2d.frozen_guided_candidates.v1' or file_sha256(pool / 'candidates.npz') != source['candidate_sha256']:
        raise ValueError('frozen guided pool identity mismatch')
    result = json.loads(coarse.read_text(encoding='utf8'))
    rows = source['candidates']
    if (result.get('candidate_pool_sha256') != source['candidate_sha256']
            or result.get('pool_manifest_sha256') != file_sha256(manifest_path)):
        raise ValueError('coarse result pool mismatch')
    if result['computed'] != len(rows) or result['physical_unique'] != len(rows):
        raise ValueError('coarse result incomplete')
    groups = {(s, f): [] for s in ('validation', 'test') for f in frequencies}
    seen_groups = set()
    for i, row in enumerate(rows):
        cell = result['candidate_results'].get(str(i))
        key = (row['split'], row['focus_frequency'])
        if (row['index'] != i or key not in groups or row['group'] in seen_groups or not cell
                or cell['status'] != 'computed' or lower_band > len(cell['lower'])
                or lower_band > len(cell['upper'])):
            raise ValueError('invalid frozen identity, group, or coarse record')
        seen_groups.add(row['group'])
        lo, hi = cell['lower'][lower_band - 1], cell['upper'][lower_band - 1]
        if not np.isfinite(lo) or not np.isfinite(hi):
            raise ValueError('nonfinite coarse edges')
        if lo < key[1] < hi:
            groups[key].append(i)
    output.mkdir(parents=True)
    reports = []
    with np.load(pool / 'candidates.npz') as z:
        for (split, frequency), hits in groups.items():
            selected = hits[:quota]
            folder = output / f'{split}_{frequency:.3f}'.replace('.', '_')
            if selected:
                folder.mkdir()
                entries = []
                for i, old in enumerate(selected):
                    row = rows[old]
                    mask = z['binary_mask'][old].astype(np.uint8)
                    if hash_raster_content(mask, material_kind='binary') != row['mask_key']:
                        raise ValueError('frozen candidate mask identity mismatch')
                    np.save(folder / f'candidate_{i:04d}.npy', mask, allow_pickle=False)
                    entries.append({**row, 'index': i, 'coarse_index': old,
                                    'mask_sha256': hashlib.sha256(mask.tobytes()).hexdigest()})
                (folder / 'manifest.json').write_text(json.dumps({'lower_band': lower_band,
                    'frequency': frequency, 'frozen_manifest_sha256': file_sha256(manifest_path),
                    'coarse_results_sha256': file_sha256(coarse), 'candidates': entries}, indent=2), encoding='utf8')
            reports.append({'split': split, 'frequency': frequency, 'coarse_hits': len(hits),
                            'selected': len(selected), 'pool_indices': selected})
    summary = {'frozen_manifest_sha256': file_sha256(manifest_path), 'coarse_results_sha256': file_sha256(coarse),
               'lower_band': lower_band, 'quota_per_group': quota, 'groups': reports}
    (output / 'manifest.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary
