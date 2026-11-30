"""Select disjoint coarse-gap development cells for dense solver replay."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256


def prepare(pool: Path, coarse_files: tuple[Path, ...], output: Path, *,
            targets: tuple[tuple[int, int, tuple[float, ...]], ...], seed: int) -> dict:
    """Prioritize target-covering coarse gaps, then sample other gaps without reuse."""
    if output.exists():
        raise FileExistsError(output)
    if not coarse_files or not targets or len({x[0] for x in targets}) != len(targets):
        raise ValueError('coarse results and distinct band targets required')
    source_path = pool / 'manifest.json'
    source = json.loads(source_path.read_text(encoding='utf8'))
    if file_sha256(pool / 'candidates.npz') != source['candidate_sha256']:
        raise ValueError('candidate pool identity mismatch')
    results = {}
    for path in coarse_files:
        record = json.loads(path.read_text(encoding='utf8'))
        if (record.get('candidate_pool_sha256') != source['candidate_sha256']
                or record.get('pool_manifest_sha256') != file_sha256(source_path)):
            raise ValueError('coarse result pool mismatch')
        for key, row in record['candidate_results'].items():
            index = int(key)
            if index in results or row['status'] != 'computed':
                raise ValueError('duplicate or failed coarse candidate')
            results[index] = row
    if set(results) != set(range(len(source['candidates']))):
        raise ValueError('incomplete coarse candidate pool')
    rng = np.random.default_rng(seed)
    used = set()
    groups = []
    for band, quota, frequencies in targets:
        if band < 1 or quota < 1 or not frequencies or not np.isfinite(frequencies).all():
            raise ValueError('invalid band quota or targets')
        options = []
        for index, row in results.items():
            if band > len(row['lower']) or band > len(row['upper']):
                raise ValueError('band absent from coarse spectra')
            lo, hi = row['lower'][band - 1], row['upper'][band - 1]
            if index not in used and np.isfinite(lo) and np.isfinite(hi) and lo < hi:
                hit = any(lo < frequency < hi for frequency in frequencies)
                options.append((index, hit))
        rng.shuffle(options)
        options.sort(key=lambda row: not row[1])
        chosen = options[:quota]
        used.update(index for index, _ in chosen)
        groups.append({'band': band, 'quota': quota, 'frequencies': list(frequencies),
                       'coarse_target_hits': sum(hit for _, hit in chosen),
                       'pool_indices': [index for index, _ in chosen]})
    output.mkdir(parents=True)
    with np.load(pool / 'candidates.npz') as data:
        for group in groups:
            band = group['band']
            folder = output / f'b{band:02d}'
            folder.mkdir()
            rows = []
            for i, old in enumerate(group['pool_indices']):
                original = source['candidates'][old]
                mask = data['binary_mask'][old].astype(np.uint8)
                if original['split'] != 'development' or hash_raster_content(mask, material_kind='binary') != original['mask_key']:
                    raise ValueError('development geometry identity mismatch')
                np.save(folder / f'candidate_{i:04d}.npy', mask, allow_pickle=False)
                rows.append({**original, 'index': i, 'coarse_index': old,
                             'mask_sha256': hashlib.sha256(mask.tobytes()).hexdigest()})
            (folder / 'manifest.json').write_text(json.dumps({'lower_band': band,
                'frequency': group['frequencies'][0], 'candidate_pool_sha256': source['candidate_sha256'],
                'coarse_results_sha256': [file_sha256(p) for p in coarse_files], 'candidates': rows}, indent=2), encoding='utf8')
    summary = {'candidate_pool_sha256': source['candidate_sha256'], 'coarse_results_sha256': [file_sha256(p) for p in coarse_files],
               'seed': seed, 'groups': groups}
    (output / 'manifest.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary
