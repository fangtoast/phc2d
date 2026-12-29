"""Freeze an evenly spaced timing subset before independent physical scoring."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.query.frozen_models import file_sha256


def freeze(source, output, *, source_sha256, per_group=32):
    source, output = Path(source), Path(output)
    if output.exists():
        raise FileExistsError(output)
    if file_sha256(source) != source_sha256 or per_group < 1:
        raise ValueError('invalid timing roster input')
    roster = json.loads(source.read_text(encoding='utf8'))
    rows = roster['rows']
    selected = []
    for group in ('random', 'enriched'):
        eligible = [row for row in rows if row['group'] == group]
        if len(eligible) < per_group:
            raise ValueError('insufficient timing structures')
        indices = np.linspace(0, len(eligible)-1, per_group, dtype=int)
        selected.extend(eligible[int(i)] for i in indices)
    result = {'geometry_sha256': roster['geometry_sha256'], 'rows': selected}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding='utf8')
    manifest = {'source_sha256': source_sha256, 'timing_roster_sha256': file_sha256(output),
                'selection': 'evenly spaced within random and enriched cohorts',
                'per_group': per_group, 'before_independent_physical_scoring': True}
    output.with_suffix('.manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--source-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--per-group', type=int, default=32)
    args = parser.parse_args()
    print(json.dumps(freeze(args.source, args.output, source_sha256=args.source_sha256, per_group=args.per_group)))


if __name__ == '__main__':
    main()
