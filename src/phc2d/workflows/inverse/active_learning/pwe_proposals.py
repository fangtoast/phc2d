"""Propose binary field variants with differentiable finite PWE guidance."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.inverse.search.pwe import optimize


def generate(pool: Path, parents: Path, output: Path, *, lower_band: int, target_frequency: float,
             target_gap: float, cutoff: int, k_grid_side: int, steps: int, learning_rate: float,
             binary_penalty: float, tv_penalty: float, device: str,
             preserve_frozen_split: bool = False, projection_mode: str = 'soft') -> dict:
    if output.exists():
        raise FileExistsError(output)
    source = json.loads((pool / 'manifest.json').read_text(encoding='utf8'))
    chosen = json.loads((parents / 'selection.json').read_text(encoding='utf8'))
    if (file_sha256(pool / 'candidates.npz') != source['candidate_sha256']
            or chosen['pool_sha256'] != source['candidate_sha256']
            or file_sha256(parents / 'parents.npz') != chosen['parents_sha256']):
        raise ValueError('parent identity mismatch')
    with np.load(parents / 'parents.npz') as z:
        masks, ids = z['binary_mask'], z['pool_index']
    with np.load(pool / 'candidates.npz') as z:
        if ids.tolist() != chosen['pool_indices'] or not np.array_equal(masks, z['binary_mask'][ids]):
            raise ValueError('parent mapping differs from source')
    if preserve_frozen_split and (source.get('schema') != 'phc2d.frozen_field_candidates.v1'
            or chosen.get('pool_manifest_sha256') != file_sha256(pool / 'manifest.json')):
        raise ValueError('frozen source manifest identity mismatch')
    if preserve_frozen_split and any(source['candidates'][int(i)]['split'] not in ('validation', 'test')
            or not source['candidates'][int(i)].get('group') for i in ids):
        raise ValueError('invalid frozen parent split or group')
    if not preserve_frozen_split and any(source['candidates'][int(i)]['split'] != 'development' for i in ids):
        raise ValueError('development proposals require development parents')
    hard, metrics = optimize(masks, lower_band=lower_band, target_frequency=target_frequency,
        target_gap=target_gap, cutoff=cutoff, k_grid_side=k_grid_side, steps=steps,
        learning_rate=learning_rate, binary_penalty=binary_penalty, tv_penalty=tv_penalty, device=device,
        projection_mode=projection_mode)
    rows = []
    for i, index in enumerate(ids):
        parent = source['candidates'][int(index)]
        split = parent['split'] if preserve_frozen_split else 'development'
        if preserve_frozen_split and (split not in ('validation', 'test') or not parent.get('group')):
            raise ValueError('invalid frozen parent split or group')
        if 'source' in parent and 'source_row' in parent:
            lineage = {'source': str(parent['source']), 'source_row': int(parent['source_row'])}
            group = f"{lineage['source']}:{lineage['source_row']}"
        elif 'seed' in parent:
            lineage = {'seed': int(parent['seed'])}
            group = f"field:{lineage['seed']}"
        else:
            raise ValueError('parent requires a source row or field seed')
        rows.append({'index': i, 'sample_id': f'pwe_{int(index):04d}', 'proposal': 'pwe_optimized_field',
                     'source_pool_index': int(index), **lineage, 'split': split,
                     'group': parent['group'] if preserve_frozen_split else group,
                     'parent_mask_key': parent['mask_key'], 'mask_key': hash_raster_content(hard[i], material_kind='binary')})
    output.mkdir(parents=True)
    np.savez_compressed(output / 'candidates.npz', binary_mask=hard)
    result = {'parent_pool_sha256': source['candidate_sha256'], 'parent_manifest_sha256': file_sha256(pool / 'manifest.json'),
              'preserve_frozen_split': preserve_frozen_split, 'parent_selection_sha256': file_sha256(parents / 'selection.json'),
              'candidate_sha256': file_sha256(output / 'candidates.npz'), 'settings': {'lower_band': lower_band,
              'target_frequency': target_frequency, 'target_gap': target_gap, 'cutoff': cutoff,
              'k_grid_side': k_grid_side, 'steps': steps, 'learning_rate': learning_rate,
              'binary_penalty': binary_penalty, 'tv_penalty': tv_penalty, 'projection_mode': projection_mode},
              'proxy_edges': metrics, 'candidates': rows}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('pool', 'parents', 'output'):
        p.add_argument(f'--{name}', type=Path, required=True)
    p.add_argument('--lower-band', type=int, required=True); p.add_argument('--target-frequency', type=float, required=True)
    p.add_argument('--target-gap', type=float, required=True); p.add_argument('--cutoff', type=int, required=True)
    p.add_argument('--k-grid-side', type=int, required=True); p.add_argument('--steps', type=int, required=True)
    p.add_argument('--learning-rate', type=float, required=True); p.add_argument('--binary-penalty', type=float, required=True)
    p.add_argument('--tv-penalty', type=float, required=True); p.add_argument('--device', default='cuda')
    p.add_argument('--preserve-frozen-split', action='store_true')
    p.add_argument('--projection-mode', choices=('soft', 'straight_through'), default='soft')
    a = p.parse_args(); r = generate(a.pool, a.parents, a.output, lower_band=a.lower_band,
        target_frequency=a.target_frequency, target_gap=a.target_gap, cutoff=a.cutoff, k_grid_side=a.k_grid_side,
        steps=a.steps, learning_rate=a.learning_rate, binary_penalty=a.binary_penalty, tv_penalty=a.tv_penalty, device=a.device,
        preserve_frozen_split=a.preserve_frozen_split, projection_mode=a.projection_mode)
    print(json.dumps({'count': len(r['candidates']), 'candidate_sha256': r['candidate_sha256']}))


if __name__ == '__main__':
    main()
