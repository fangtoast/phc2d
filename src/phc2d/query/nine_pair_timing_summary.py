"""Summarize paired full-pipeline timings without promoting a scientific gate."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.query.paired_validation import paired_speed_comparison


def summarize(directories, output):
    directories = list(map(Path, directories))
    output = Path(output)
    if len(directories) != 3 or output.exists():
        raise ValueError('expected three timing seeds and a new output')
    manifests, timings = [], []
    for directory in directories:
        manifest = json.loads((directory/'manifest.json').read_text(encoding='utf8'))
        result = json.loads((directory/'results.json').read_text(encoding='utf8'))
        timing = json.loads((directory/'timings.json').read_text(encoding='utf8'))
        if manifest['stage'] != 'timing' or result['completed'] != result['expected'] or len(timing['rows']) != result['expected']:
            raise ValueError('incomplete timed pipeline')
        manifests.append(manifest)
        timings.append(timing)
    if ({m['seed'] for m in manifests} != {0, 1, 2}
            or len({m['roster_sha256'] for m in manifests}) != 1
            or len({m['protocol_sha256'] for m in manifests}) != 1
            or len({m['gpu'] for m in manifests}) != 1):
        raise ValueError('timing seeds do not share roster, protocol and GPU type')
    inventory = [{(int(row['cell']), row['group']) for row in item['rows']} for item in timings]
    if any(group != inventory[0] for group in inventory[1:]):
        raise ValueError('timing structures differ across seeds')
    summaries = []
    for manifest, timing in zip(manifests, timings):
        for group in ('random', 'enriched'):
            rows = [r for r in timing['rows'] if r['group'] == group]
            if not rows:
                raise ValueError('missing timing stratum')
            names = set(rows[0]['seconds'])
            if 'full_eigen' not in names or any(set(r['seconds']) != names for r in rows):
                raise ValueError('inconsistent timed methods')
            medians = {}
            for name in sorted(names):
                cells = [float(np.median(r['seconds'][name])) for r in rows]
                if not np.isfinite(cells).all() or min(cells) <= 0:
                    raise ValueError('invalid pipeline timing')
                medians[name] = float(np.median(cells))
            summaries.append({'seed': manifest['seed'], 'group': group, 'cells': len(rows),
                              'median_seconds': medians,
                              'ratio_to_full_eigen': {name: value/medians['full_eigen'] for name, value in medians.items()}})
    comparisons = {}
    for group in ('random', 'enriched'):
        cells = sorted(cell for cell, stratum in inventory[0] if stratum == group)
        paired = {manifest['seed']: {int(row['cell']): row for row in timing['rows'] if row['group'] == group}
                  for manifest, timing in zip(manifests, timings)}
        names = set(paired[0][cells[0]]['seconds'])
        values = {name: np.asarray([[np.median(paired[seed][cell]['seconds'][name]) for cell in cells]
                                    for seed in range(3)], dtype=float) for name in names}
        comparisons[group] = {name: paired_speed_comparison(value, values['full_eigen'])
                              for name, value in values.items() if name != 'full_eigen'}
    result = {'status': 'paired_timing_evidence_only', 'scientific_acceptance': 'requires accuracy, reviewer, power and formal validation gates',
              'roster_sha256': manifests[0]['roster_sha256'], 'gpu': manifests[0]['gpu'],
              'warmups': [t['warmups'] for t in timings], 'repeats': [t['repeats'] for t in timings],
              'per_seed_and_stratum': summaries, 'paired_speed_comparisons': comparisons}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directories', nargs=3, type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(summarize(args.directories, args.output)))


if __name__ == '__main__':
    main()
