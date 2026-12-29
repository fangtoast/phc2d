"""Select a development-only F-Eigen teacher from frozen calibration evidence."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def select_teacher(records, *, cutoff=32, boundary_max=1e-6, direction_mean_min=0.98,
                   reversal_max=1e-6):
    """Select lowest matched-edge MAE among candidates passing physical checks."""
    groups = {}
    for row in records:
        if row.get('max_g2') != cutoff or row.get('status'):
            continue
        groups.setdefault(row['model'], []).append(row)
    cell_sets = [{row['cell'] for row in rows} for rows in groups.values()]
    if cell_sets and any(cells != cell_sets[0] for cells in cell_sets):
        raise ValueError('models must be evaluated on identical cells')
    report = []
    for name, rows in sorted(groups.items()):
        cosine = [value for row in rows for value in row['direction_cosines']]
        reversal = [row.get('time_reversal') for row in rows]
        if len({row['cell'] for row in rows}) != len(rows):
            raise ValueError('duplicate calibration cells')
        if len({row['checkpoint_sha256'] for row in rows}) != 1:
            raise ValueError('mixed checkpoint identities')
        boundary = max(row['boundary_max_abs_diff'] for row in rows)
        symmetry_ok = all(v is not None and v['slope_odd_max_abs_diff'] is not None and
                          v['frequency_max_abs_diff'] <= reversal_max and
                          v['slope_odd_max_abs_diff'] <= reversal_max for v in reversal)
        mean_direction = float(np.mean(cosine)) if cosine else None
        edge_mae = float(np.mean([abs(row[key]) for row in rows for key in ('lower_edge_error', 'upper_edge_error')]))
        eligible = boundary <= boundary_max and symmetry_ok and mean_direction is not None and mean_direction >= direction_mean_min
        report.append({'model': name, 'cells': len(rows), 'valid_slopes': len(cosine),
                       'boundary_max': boundary, 'time_reversal_passed': symmetry_ok,
                       'mean_direction_cosine': mean_direction, 'edge_mae': edge_mae,
                       'checkpoint_sha256': rows[0]['checkpoint_sha256'], 'eligible': eligible})
    choices = sorted((r for r in report if r['eligible']), key=lambda r: (r['edge_mae'], r['model']))
    return {'selected': choices[0] if choices else None, 'candidates': report,
            'scope': 'development teacher selection, not F2b or independent physical acceptance'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    result = select_teacher(json.loads(args.input.read_text(encoding='utf8')))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2), encoding='utf8')
    print(json.dumps(result), flush=True)
    if result['selected'] is None:
        raise SystemExit('No teacher passes development calibration')


if __name__ == '__main__':
    main()
