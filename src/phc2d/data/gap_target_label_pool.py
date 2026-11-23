"""Add verified-parent proposals to a hard-label development acquisition pool."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256


def build(base: Path, proposals: Path, physics: Path, parents: Path, output: Path, *,
          validation_group: str, initial_per_parent: int, seed: int) -> dict:
    if output.exists():
        raise FileExistsError(output)
    base_manifest = json.loads((base / 'manifest.json').read_text(encoding='utf8'))
    proposal_manifest = json.loads((proposals / 'manifest.json').read_text(encoding='utf8'))
    if (file_sha256(base / 'pool.npz') != base_manifest['pool_sha256']
            or file_sha256(proposals / 'candidates.npz') != proposal_manifest['candidate_sha256']):
        raise ValueError('input pool hash mismatch')
    result = json.loads(physics.read_text(encoding='utf8'))
    parent_rows = json.loads(parents.read_text(encoding='utf8'))['candidates']
    rows = proposal_manifest['candidates']
    if (file_sha256(parents) != proposal_manifest['input_manifest_sha256']
            or result['computed'] != result['physical_unique'] or result['computed'] != len(rows)):
        raise ValueError('parent or physical result identity mismatch')
    labels = {int(k): v for k, v in result['candidate_results'].items()}
    if set(labels) != set(range(len(rows))) or any(x['status'] != 'computed' for x in labels.values()):
        raise ValueError('incomplete proposal physics')
    group_for = {i: f"{r['source']}:{r['source_row']}" for i, r in enumerate(parent_rows)}
    groups = np.asarray([group_for[r['parent_index']] for r in rows])
    if validation_group not in set(groups) or initial_per_parent < 1:
        raise ValueError('invalid target validation group or initial count')
    rng = np.random.default_rng(seed)
    proposal_split = np.full(len(rows), 'pool', dtype='<U10')
    for group in sorted(set(groups)):
        ids = np.flatnonzero(groups == group)
        if group == validation_group:
            proposal_split[ids] = 'validation'
        else:
            if len(ids) <= initial_per_parent:
                raise ValueError('insufficient proposals per parent')
            proposal_split[rng.choice(ids, size=initial_per_parent, replace=False)] = 'initial'
    with np.load(base / 'pool.npz') as data:
        masks, lower, upper = data['binary_mask'], data['lower'], data['upper']
        split, base_groups = data['split'].astype('<U10'), data['group']
        sources, source_rows = data['source'], data['source_row']
    split[base_groups == validation_group] = 'validation'
    # Training-side parent groups can appear in the acquisition pool; validation cannot.
    training_parent_groups = set(groups) - {validation_group}
    split[np.isin(base_groups, list(training_parent_groups)) & (split == 'validation')] = 'pool'
    with np.load(proposals / 'candidates.npz') as data:
        extra_masks = data['binary_mask']
    extra_lower = np.asarray([labels[i]['lower'] for i in range(len(rows))], dtype=np.float32)
    extra_upper = np.asarray([labels[i]['upper'] for i in range(len(rows))], dtype=np.float32)
    if len(extra_masks) != len(rows) or extra_lower.shape[1:] != lower.shape[1:]:
        raise ValueError('proposal geometry or band shape mismatch')
    extra_sources = np.asarray([parent_rows[r['parent_index']]['source'] for r in rows])
    extra_rows = np.asarray([parent_rows[r['parent_index']]['source_row'] for r in rows])
    output.mkdir(parents=True)
    np.savez_compressed(output / 'pool.npz', binary_mask=np.concatenate([masks, extra_masks]),
        lower=np.concatenate([lower, extra_lower]), upper=np.concatenate([upper, extra_upper]),
        split=np.concatenate([split, proposal_split]), group=np.concatenate([base_groups, groups]),
        source=np.concatenate([sources, extra_sources]), source_row=np.concatenate([source_rows, extra_rows]))
    all_split, all_groups = np.concatenate([split, proposal_split]), np.concatenate([base_groups, groups])
    if set(all_groups[all_split == 'validation']) & set(all_groups[all_split != 'validation']):
        raise ValueError('validation mother leaks into training or acquisition')
    summary = {'pool_sha256': file_sha256(output / 'pool.npz'), 'base_pool_sha256': base_manifest['pool_sha256'],
        'proposal_sha256': proposal_manifest['candidate_sha256'], 'physics_sha256': file_sha256(physics),
        'parent_manifest_sha256': file_sha256(parents), 'validation_group': validation_group,
        'initial_per_parent': initial_per_parent, 'seed': seed,
        'counts': {name: int(np.sum(all_split == name)) for name in ('initial', 'pool', 'validation')},
        'geometry': 'hard binary masks; r64 81-point MPB; validation mother held out'}
    (output / 'manifest.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base', 'proposals', 'physics', 'parents', 'output'):
        parser.add_argument(f'--{name}', type=Path, required=True)
    parser.add_argument('--validation-group', required=True)
    parser.add_argument('--initial-per-parent', type=int, required=True)
    parser.add_argument('--seed', type=int, required=True)
    args = parser.parse_args()
    result = build(args.base, args.proposals, args.physics, args.parents, args.output,
                   validation_group=args.validation_group, initial_per_parent=args.initial_per_parent, seed=args.seed)
    print(json.dumps({'counts': result['counts'], 'validation_group': result['validation_group']}))


if __name__ == '__main__':
    main()
