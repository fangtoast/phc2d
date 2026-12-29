"""Verify that frozen images, identities and solver structures correspond."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.query.frozen_models import file_sha256


def verify(geometry, identities, structures, output, *, geometry_sha256, identity_sha256,
           structure_sha256, grid_field='material_area_fraction_grid_64'):
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    for path, expected in ((geometry, geometry_sha256), (identities, identity_sha256),
                           (structures, structure_sha256)):
        if file_sha256(path) != expected:
            raise ValueError('frozen geometry source hash mismatch')
    with np.load(geometry, allow_pickle=False) as data:
        area = np.asarray(data[grid_field])
    rows = [json.loads(line) for line in Path(identities).read_text(encoding='utf8').splitlines()]
    specs = [json.loads(line) for line in Path(structures).read_text(encoding='utf8').splitlines()]
    if area.ndim != 3 or not np.isfinite(area).all() or len(area) != len(rows) or len(rows) != len(specs) or not rows:
        raise ValueError('incomplete geometry sources')
    for i, (row, spec) in enumerate(zip(rows, specs)):
        if (row['index'] != i or row['sample_id'] != spec['sample_id']
                or row['area_hash'] != hash_raster_content(area[i], material_kind='area_fraction')):
            raise ValueError(f'geometry source identity mismatch at {i}')
    proof = {'status': 'verified', 'cases': len(rows), 'geometry_sha256': geometry_sha256,
             'identity_sha256': identity_sha256, 'structure_sha256': structure_sha256}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(proof, indent=2), encoding='utf8')
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('geometry', 'identities', 'structures', 'output'):
        parser.add_argument('--'+name, type=Path, required=True)
    for name in ('geometry-sha256', 'identity-sha256', 'structure-sha256'):
        parser.add_argument('--'+name, required=True)
    args = parser.parse_args()
    print(json.dumps(verify(args.geometry, args.identities, args.structures, args.output,
                            geometry_sha256=args.geometry_sha256, identity_sha256=args.identity_sha256,
                            structure_sha256=args.structure_sha256)))


if __name__ == '__main__':
    main()
