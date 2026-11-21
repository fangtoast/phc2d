"""Audit acquisition histories against coarse and refined hard-mask labels."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256


def analyze(pool: Path, runs: dict[str, Path], refinements: list[tuple[Path, Path]], *,
            band: int, frequency: float, index_offset: int = 0,
            candidate_hash_key: str = 'candidate_pool_sha256') -> dict:
    manifest = json.loads((pool / 'manifest.json').read_text(encoding='utf8'))
    if file_sha256(pool / 'pool.npz') != manifest['pool_sha256']:
        raise ValueError('pool hash mismatch')
    with np.load(pool / 'pool.npz') as data:
        lower, upper, split, groups = data['lower'], data['upper'], data['split'], data['group']
    if band < 1 or band > lower.shape[1] or index_offset < 0:
        raise ValueError('invalid band')
    coarse = (lower[:, band - 1] < frequency) & (frequency < upper[:, band - 1])
    refined = {}
    for inputs, summary in refinements:
        source = json.loads(inputs.read_text(encoding='utf8'))
        result = json.loads(summary.read_text(encoding='utf8'))
        if (file_sha256(inputs) != result['input_manifest_sha256'] or result['frequency'] != frequency
                or source['parent_candidate_sha256'] != manifest[candidate_hash_key]
                or result['completed'] != result['expected'] or len(source['candidates']) != result['expected']):
            raise ValueError('refinement summary identity or completeness mismatch')
        for row, assessed in zip(source['candidates'], result['candidates']):
            index = int(row['coarse_index']) + index_offset
            if (row['index'] != assessed['index'] or row['sample_id'] != assessed['sample_id']
                    or index in refined or not 0 <= index < len(coarse) or not coarse[index]):
                raise ValueError('refinement candidate identity mismatch')
            refined[index] = bool(assessed['target_hit'])
    required = set(np.flatnonzero((split == 'pool') & coarse))
    if not required.issubset(refined):
        raise ValueError('coarse-positive acquisition candidates lack refinement')
    summaries = {}
    for name, path in runs.items():
        data = json.loads(path.read_text(encoding='utf8'))
        if data['pool_sha256'] != manifest['pool_sha256']:
            raise ValueError('training pool mismatch')
        selected = [i for row in data['history'] for i in row['selected_pool_indices']]
        if (len(selected) != data['rounds'] * data['batch_size'] or len(set(selected)) != len(selected)
                or any(not 0 <= i < len(split) or split[i] != 'pool' for i in selected)):
            raise ValueError('invalid acquisition history')
        selected_positive = [i for i in selected if coarse[i]]
        hits = [i for i in selected_positive if refined[i]]
        summaries[name] = {'queries': len(selected), 'coarse_hits': len(selected_positive),
                           'refined_hits': len(hits), 'refined_hit_groups': len(set(groups[hits])),
                           'validation_edge_mae': data['history'][-1]['validation_edge_mae'],
                           'results_sha256': file_sha256(path)}
    return {'pool_sha256': manifest['pool_sha256'], 'band': band, 'frequency': frequency,
            'refinement_inputs_sha256': [file_sha256(inputs) for inputs, _ in refinements],
            'refinement_results_sha256': [file_sha256(summary) for _, summary in refinements],
            'verified_coarse_positive_candidates': len(required),
            'scope': 'shared development pool; coarse negatives were not all refined', 'runs': summaries}
