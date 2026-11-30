"""Data workflows for measuring verified development-set frequency coverage.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_certified_intervals import certified_interval


def coverage(manifest: Path, targets: list[tuple[int, float]]) -> dict:
    data = json.loads(manifest.read_text(encoding='utf8'))
    rows = data['records']
    if len(rows) != data['structures'] or len({row['mask_key'] for row in rows}) != len(rows):
        raise ValueError('development manifest contains duplicated or missing structures')
    if any(pair < 1 or not math.isfinite(frequency) for pair, frequency in targets):
        raise ValueError('invalid target')
    result = []
    for pair, frequency in targets:
        positive = [row for row in rows if pair in row['valid_pairs']]
        selected = []
        for row in positive:
            lower, upper, uncertainty = certified_interval(row, pair)
            if lower + uncertainty < frequency < upper - uncertainty:
                selected.append(row)
        result.append({'lower_band': pair, 'target_frequency': frequency,
                       'verified_positive_structures': len(positive),
                       'reliable_frequency_structures': len(selected),
                       'reliable_frequency_groups': len({row['group'] for row in selected})})
    return {'manifest_sha256': file_sha256(manifest), 'structures': len(rows),
            'split': 'development', 'targets': result}


def coverage_main():
    parser = argparse.ArgumentParser(description='Count reliable frequency coverage in a verified development manifest.')
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--target', action='append', required=True, help='one-based pair:frequency')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    targets = [(int(value.split(':')[0]), float(value.split(':')[1])) for value in args.target]
    result = coverage(args.manifest, targets)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2), encoding='utf8')
    print(json.dumps(result['targets']))
