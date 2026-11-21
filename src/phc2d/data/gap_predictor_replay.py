"""Compare frozen acquisition decisions against a fully solved candidate pool."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from phc2d.data.full_cell_mixed import file_sha256


def compare(pool: Path, selections: dict[str, Path], physics: list[Path], output: Path, *,
            lower_band: int, frequencies: list[float], queries_per_arm: int) -> dict:
    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((pool / 'manifest.json').read_text(encoding='utf8'))
    pool_hash = file_sha256(pool / 'candidates.npz')
    if pool_hash != manifest['candidate_sha256'] or lower_band < 1 or queries_per_arm < 1:
        raise ValueError('invalid pool or comparison settings')
    rows = manifest['candidates']
    results = {}
    for path in physics:
        data = json.loads(path.read_text(encoding='utf8'))
        if data['computed'] != data['physical_unique']:
            raise ValueError('physical query incomplete')
        for key, value in data['candidate_results'].items():
            index = int(key)
            if index in results or value['status'] != 'computed':
                raise ValueError('duplicate or incomplete physics')
            results[index] = value
    if set(results) != set(range(len(rows))):
        raise ValueError('candidate pool is not completely solved')
    models = {}
    for name, path in selections.items():
        selection = json.loads(path.read_text(encoding='utf8'))
        if selection['pool_sha256'] != pool_hash:
            raise ValueError('selection pool mismatch')
        arms = {}
        for arm in ('random', 'target'):
            indices = selection[arm]
            if (len(indices) != queries_per_arm or len(set(indices)) != len(indices)
                    or any(i not in results for i in indices)):
                raise ValueError('invalid acquisition arm')
            hits = {}
            for frequency in frequencies:
                matches = [i for i in indices if results[i]['lower'][lower_band - 1] < frequency
                           < results[i]['upper'][lower_band - 1]]
                parents = {(rows[i]['source'], rows[i]['source_row']) if rows[i]['proposal'] == 'periodic_warp'
                           else ('field', rows[i]['seed']) for i in matches}
                hits[str(frequency)] = {'count': len(matches), 'pool_indices': matches,
                                        'independent_parents': len(parents)}
            arms[arm] = {'queries': len(indices), 'hits': hits}
        models[name] = {'selection_sha256': file_sha256(path), 'checkpoint_sha256': selection['checkpoint_sha256'],
                        'arms': arms}
    result = {'pool_sha256': pool_hash, 'physics_sha256': [file_sha256(p) for p in physics],
              'scope': 'shared development candidate pool; sampled k-point labels', 'models': models}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pool', type=Path, required=True)
    parser.add_argument('--selection', type=Path, action='append', required=True)
    parser.add_argument('--physics', type=Path, nargs='+', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--lower-band', type=int, required=True)
    parser.add_argument('--frequency', type=float, action='append', required=True)
    parser.add_argument('--queries-per-arm', type=int, required=True)
    args = parser.parse_args()
    selections = {path.parent.name: path for path in args.selection}
    if len(selections) != len(args.selection):
        parser.error('selection parent names must be unique')
    result = compare(args.pool, selections, args.physics, args.output, lower_band=args.lower_band,
                     frequencies=args.frequency, queries_per_arm=args.queries_per_arm)
    print(json.dumps(result['models']))


if __name__ == '__main__':
    main()
