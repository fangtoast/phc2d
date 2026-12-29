"""Freeze the nine-pair cohort only after its protocol has been locked."""
from __future__ import annotations

import argparse
import json
import tarfile
from pathlib import Path

import numpy as np

from phc2d.query.enrichment_roster import select_enrichment
from phc2d.query.frozen_models import file_sha256


def prepare(protocol_path, assignment_path, geometry_path, coarse_archive, output, *,
            protocol_sha256, assignment_sha256, geometry_sha256, coarse_sha256,
            grid_field='material_area_fraction_grid_64'):
    """Keep test spectra out of prediction inputs and never fill short quotas."""
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    for path, sha in ((protocol_path, protocol_sha256), (assignment_path, assignment_sha256),
                      (geometry_path, geometry_sha256), (coarse_archive, coarse_sha256)):
        if file_sha256(path) != sha:
            raise ValueError('frozen nine-pair input hash mismatch')
    protocol = json.loads(Path(protocol_path).read_text(encoding='utf8'))
    if not protocol['locked_before_nine_pair_test_labels'] or not 512 <= protocol['enrichment_size'] <= 768:
        raise ValueError('nine-pair protocol not locked')
    assignment = json.loads(Path(assignment_path).read_text(encoding='utf8'))['rows']
    with np.load(geometry_path, allow_pickle=False) as data:
        area = np.asarray(data[grid_field], dtype=np.float32)
    if (area.ndim != 3 or len(area) != len(assignment) or not np.isfinite(area).all()
            or any(row['index'] != i for i, row in enumerate(assignment))):
        raise ValueError('candidate geometry order mismatch')
    random = np.asarray([row['random_reserved'] for row in assignment], dtype=bool)
    if random.sum() != 512 or any(sum(random[i] and row['stratum'] == s for i, row in enumerate(assignment)) != 128
                                  for s in range(4)):
        raise ValueError('stratified random cohort differs from frozen plan')
    with tarfile.open(coarse_archive, 'r:gz') as archive:
        stream = archive.extractfile('results/partial.jsonl')
        if stream is None:
            raise ValueError('coarse MPB spectra missing')
        coarse = [json.loads(line) for line in stream]
    if len(coarse) != len(area) or any(row['candidate_index'] != i for i, row in enumerate(coarse)):
        raise ValueError('coarse MPB candidate order mismatch')
    gaps = []
    for row in coarse:
        bands = np.asarray(row['spectrum'], dtype=float)
        if bands.ndim != 2 or bands.shape[1] < 10 or not np.isfinite(bands).all():
            raise ValueError('invalid coarse MPB spectrum')
        gaps.append(bands[:, 1:10].min(axis=0)-bands[:, :9].max(axis=0))
    selection = select_enrichment(gaps, random, target_size=int(protocol['enrichment_size']))
    output.mkdir(parents=True)
    (output/'selection.json').write_text(json.dumps(selection, indent=2), encoding='utf8')
    if not selection['complete']:
        manifest = {'status': 'needs_more_candidates', 'selection': selection,
                    'protocol_sha256': protocol_sha256, 'coarse_sha256': coarse_sha256}
        (output/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
        return manifest
    indices = np.flatnonzero(random).tolist() + selection['positive_indices'] + selection['near_indices']
    groups = ['random'] * int(random.sum()) + ['enriched'] * protocol['enrichment_size']
    if len(set(indices)) != len(indices):
        raise ValueError('nine-pair cohorts overlap')
    geometry = output/'geometry.npz'
    np.savez_compressed(geometry, area=area[indices])
    roster = {'geometry_sha256': file_sha256(geometry), 'rows': [
        {'cell': i, 'image_index': position, 'group': group}
        for position, (i, group) in enumerate(zip(indices, groups))]}
    (output/'roster.json').write_text(json.dumps(roster, indent=2), encoding='utf8')
    manifest = {'status': 'frozen_geometry_only', 'protocol_sha256': protocol_sha256,
                'assignment_sha256': assignment_sha256, 'coarse_sha256': coarse_sha256,
                'geometry_sha256': roster['geometry_sha256'], 'roster_sha256': file_sha256(output/'roster.json'),
                'random': int(random.sum()), 'enriched': protocol['enrichment_size'],
                'screened': selection['screened'], 'power_assessable': protocol['power_assessable'],
                'scope': 'model predictions see no MPB spectra'}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('protocol', 'assignment', 'geometry', 'coarse-archive', 'output'):
        parser.add_argument('--'+name, type=Path, required=True)
    for name in ('protocol-sha256', 'assignment-sha256', 'geometry-sha256', 'coarse-sha256'):
        parser.add_argument('--'+name, required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(args.protocol, args.assignment, args.geometry, args.coarse_archive, args.output,
                             protocol_sha256=args.protocol_sha256, assignment_sha256=args.assignment_sha256,
                             geometry_sha256=args.geometry_sha256, coarse_sha256=args.coarse_sha256)))


if __name__ == '__main__':
    main()
