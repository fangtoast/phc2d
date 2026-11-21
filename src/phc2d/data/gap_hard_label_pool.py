"""Build a group-isolated acquisition pool from completed hard-mask MPB labels."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256


def build(pool: Path, physics: list[Path], output: Path, *, seed: int) -> dict:
    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((pool / 'manifest.json').read_text(encoding='utf8'))
    source = pool / 'candidates.npz'
    if file_sha256(source) != manifest['candidate_sha256']:
        raise ValueError('candidate pool hash mismatch')
    records = manifest['candidates']
    labels = {}
    for path in physics:
        data = json.loads(path.read_text(encoding='utf8'))
        if data['computed'] != data['physical_unique']:
            raise ValueError('incomplete physical batch')
        for key, value in data['candidate_results'].items():
            index = int(key)
            if index in labels or value['status'] != 'computed':
                raise ValueError('duplicated or failed physical label')
            labels[index] = value
    if set(labels) != set(range(len(records))):
        raise ValueError('physical labels do not cover candidate pool')
    groups = [f"{row['source']}:{row['source_row']}" if row['proposal'] == 'periodic_warp'
              else f"field:{row['seed']}" for row in records]
    unique = sorted(set(groups))
    if len(unique) < 5:
        raise ValueError('insufficient independent groups')
    rng = np.random.default_rng(seed)
    order = rng.permutation(unique)
    n = len(order)
    validation = set(order[:n // 5])
    initial = set(order[n // 5:2 * n // 5])
    split = np.asarray(['validation' if g in validation else 'initial' if g in initial else 'pool'
                        for g in groups])
    with np.load(source) as data:
        masks = data['binary_mask']
    lower = np.asarray([labels[i]['lower'] for i in range(len(records))], dtype=np.float32)
    upper = np.asarray([labels[i]['upper'] for i in range(len(records))], dtype=np.float32)
    if len(masks) != len(records) or lower.ndim != 2 or upper.shape != lower.shape:
        raise ValueError('geometry and label shape mismatch')
    output.mkdir(parents=True)
    np.savez_compressed(output / 'pool.npz', binary_mask=masks, lower=lower, upper=upper, split=split,
                        source=np.asarray([r.get('source', 'field') for r in records]),
                        source_row=np.asarray([r['source_row'] if r['proposal'] == 'periodic_warp'
                                               else r['seed'] for r in records]),
                        group=np.asarray(groups))
    result = {'pool_sha256': file_sha256(output / 'pool.npz'), 'candidate_pool_sha256': file_sha256(source),
              'physical_results_sha256': [file_sha256(path) for path in physics], 'seed': seed,
              'group_counts': {name: len(set(g for g, s in zip(groups, split) if s == name))
                               for name in ('initial', 'pool', 'validation')},
              'counts': {name: int(np.sum(split == name)) for name in ('initial', 'pool', 'validation')},
              'geometry': 'hard binary masks; r64 81-point MPB labels; group-separated development split'}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pool', type=Path, required=True)
    parser.add_argument('--physics', type=Path, nargs='+', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--seed', type=int, required=True)
    args = parser.parse_args()
    result = build(args.pool, args.physics, args.output, seed=args.seed)
    print(json.dumps({'counts': result['counts'], 'group_counts': result['group_counts']}))


if __name__ == '__main__':
    main()
