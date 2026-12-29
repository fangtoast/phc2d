"""Freeze geometry-only inputs for targeted model predictions."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare(selection_path, geometries, output, *, grid_field, selection_sha256):
    """Translate frozen coarse-spectrum selection into label-free inputs."""
    selection_path, output = Path(selection_path), Path(output)
    geometries = list(map(Path, geometries))
    if output.exists():
        raise FileExistsError(output)
    if _sha(selection_path) != selection_sha256:
        raise ValueError('frozen selection hash mismatch')
    selected = json.loads(selection_path.read_text(encoding='utf8'))
    if not selected['complete'] or not selected['rows'] or not geometries:
        raise ValueError('selection must be complete')
    arrays = []
    for path in geometries:
        with np.load(path, allow_pickle=False) as data:
            arrays.append(np.asarray(data[grid_field], dtype=np.float32))
    if (any(a.ndim != 3 or not np.isfinite(a).all() for a in arrays)
            or len({a.shape[1:] for a in arrays}) != 1):
        raise ValueError('invalid geometry arrays')
    all_geometry = np.concatenate(arrays)
    rows, images, seen = [], [], set()
    for item in selected['rows']:
        cell, band, group = int(item['id']), int(item['pair']), item['group']
        if cell in seen or not 0 <= cell < len(all_geometry) or not 1 <= band <= 9 or group not in ('random', 'near'):
            raise ValueError('invalid selected geometry')
        seen.add(cell)
        rows.append({'cell': cell, 'image_index': len(images), 'band': band, 'group': group})
        images.append(all_geometry[cell])
    output.mkdir(parents=True)
    geometry_path = output / 'geometry.npz'
    np.savez_compressed(geometry_path, area=np.stack(images))
    roster = {'geometry_sha256': _sha(geometry_path), 'rows': rows}
    (output / 'roster.json').write_text(json.dumps(roster, indent=2), encoding='utf8')
    manifest = {'selection_sha256': _sha(selection_path), 'source_geometry_sha256': [_sha(p) for p in geometries],
                'geometry_sha256': roster['geometry_sha256'], 'roster_sha256': _sha(output / 'roster.json'),
                'cases': len(rows), 'scope': 'geometry and preassigned target only; no reference spectra'}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--selection', required=True, type=Path)
    parser.add_argument('--geometries', required=True, nargs='+', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--selection-sha256', required=True)
    parser.add_argument('--grid-field', default='material_area_fraction_grid_64')
    args = parser.parse_args()
    print(json.dumps(prepare(args.selection, args.geometries, args.output,
                             grid_field=args.grid_field, selection_sha256=args.selection_sha256)))


if __name__ == '__main__':
    main()
