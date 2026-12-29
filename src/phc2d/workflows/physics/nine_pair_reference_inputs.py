"""Prepare nine-pair MPB references after all model predictions are frozen."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from phc2d.query.frozen_models import file_sha256
from phc2d.workflows.physics.query_coarse import coarse_grid
from phc2d.workflows.physics.target_reference_inputs import read_coarse_archive


def prepare(roster_path, assignment_path, structures_path, coarse_archive, prediction_dirs, output, *,
            roster_sha256, assignment_sha256, coarse_sha256):
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    for path, sha in ((roster_path, roster_sha256), (assignment_path, assignment_sha256),
                      (coarse_archive, coarse_sha256)):
        if file_sha256(path) != sha:
            raise ValueError('frozen nine-pair source hash mismatch')
    source = json.loads(Path(roster_path).read_text(encoding='utf8'))['rows']
    assignment = json.loads(Path(assignment_path).read_text(encoding='utf8'))['rows']
    selected = {int(row['cell']): row['group'] for row in source}
    if not selected or len(selected) != len(source) or not prediction_dirs:
        raise ValueError('invalid frozen model cohort')
    hashes = {}
    for directory in map(Path, prediction_dirs):
        manifest = json.loads((directory/'manifest.json').read_text(encoding='utf8'))
        result = json.loads((directory/'results.json').read_text(encoding='utf8'))
        records = [json.loads(line) for line in (directory/'partial.jsonl').read_text(encoding='utf8').splitlines()]
        identities = {int(row['cell']): row['group'] for row in records}
        if (manifest['stage'] != 'frozen_predictions' or manifest['mpb_reference_loaded']
                or result['completed'] != result['expected'] or result['completed'] != len(source)
                or len(records) != len(source) or identities != selected):
            raise ValueError(f'incomplete frozen predictions: {directory}')
        hashes[str(directory)] = file_sha256(directory/'partial.jsonl')
    structures = [json.loads(line) for line in Path(structures_path).read_text(encoding='utf8').splitlines()]
    coarse = read_coarse_archive(coarse_archive, structure_sha256=file_sha256(structures_path))
    if len(structures) != len(coarse) or len(coarse) != len(assignment):
        raise ValueError('geometry and coarse candidate counts differ')
    rows = []
    for cell, group in selected.items():
        if not 0 <= cell < len(coarse) or assignment[cell]['index'] != cell:
            raise ValueError('invalid selected candidate identity')
        rows.append({'cell': cell, 'group': group, 'preflight_stratum': assignment[cell]['stratum'],
                     'structure': structures[cell], 'coarse_bands': coarse[cell]['spectrum']})
    output.mkdir(parents=True)
    roster = output/'roster.json'
    roster.write_text(json.dumps({'rows': rows, 'k_points': coarse_grid().tolist()}), encoding='utf8')
    manifest = {'cohort_roster_sha256': roster_sha256, 'assignment_sha256': assignment_sha256,
                'coarse_sha256': coarse_sha256, 'structure_sha256': file_sha256(structures_path),
                'prediction_sha256': hashes, 'roster_sha256': file_sha256(roster), 'cases': len(rows),
                'scope': 'all nine-pair model predictions precede independent MPB reference'}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('roster', 'assignment', 'structures', 'coarse-archive', 'output'):
        parser.add_argument('--'+name, type=Path, required=True)
    for name in ('roster-sha256', 'assignment-sha256', 'coarse-sha256'):
        parser.add_argument('--'+name, required=True)
    parser.add_argument('--predictions', nargs='+', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(args.roster, args.assignment, args.structures, args.coarse_archive,
                             args.predictions, args.output, roster_sha256=args.roster_sha256,
                             assignment_sha256=args.assignment_sha256, coarse_sha256=args.coarse_sha256)))


if __name__ == '__main__':
    main()
