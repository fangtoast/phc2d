"""Build independent probe rosters from frozen refined MPB extrema."""
from __future__ import annotations

import argparse
import io
import json
import tarfile
from pathlib import Path

import numpy as np

from phc2d.query.frozen_models import file_sha256


def prepare(reference_roster, reference_archives, output, *, archive_sha256):
    """Extract each target pair's r128 extrema, preserving geometry identity."""
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    if (not reference_archives or len(reference_archives) != len(archive_sha256)
            or any(file_sha256(path) != sha for path, sha in zip(reference_archives, archive_sha256))):
        raise ValueError('refined reference archive hash mismatch')
    source = json.loads(Path(reference_roster).read_text(encoding='utf8'))
    rows = {int(row['cell']): row for row in source['rows']}
    if not rows or len(rows) != len(source['rows']):
        raise ValueError('invalid frozen reference cohort')
    extrema = {}
    for archive in reference_archives:
        with tarfile.open(archive, 'r:gz') as bundle:
            for member in bundle:
                if not member.name.endswith('_128.npz'):
                    continue
                parts = Path(member.name).parts
                if len(parts) != 3 or parts[0] != 'results' or not parts[1].isdigit():
                    continue
                cell = int(parts[1])
                if cell not in rows or cell in extrema or parts[2] != f'{cell}_128.npz':
                    raise ValueError('unknown or duplicate refined case')
                with np.load(io.BytesIO(bundle.extractfile(member).read()), allow_pickle=False) as data:
                    k, bands = np.asarray(data['k']), np.asarray(data['w'])
                band = int(rows[cell]['band'])
                if (k.ndim != 2 or k.shape[1] != 2 or bands.ndim != 2 or len(k) != len(bands)
                        or not 1 <= band < bands.shape[1] or not np.isfinite(k).all() or not np.isfinite(bands).all()):
                    raise ValueError('invalid refined spectrum')
                extrema[cell] = (k[bands[:, band-1].argmax()].tolist(), k[bands[:, band].argmin()].tolist())
    if set(extrema) != set(rows):
        raise ValueError('incomplete refined extrema')
    result = [{'cell': cell, 'band': row['band'], 'group': row['group'], 'structure': row['structure'],
               'lower_k': extrema[cell][0], 'upper_k': extrema[cell][1]} for cell, row in rows.items()]
    output.mkdir(parents=True)
    roster = output/'roster.json'
    roster.write_text(json.dumps({'rows': result}), encoding='utf8')
    manifest = {'reference_roster_sha256': file_sha256(reference_roster), 'archive_sha256': list(archive_sha256),
                'roster_sha256': file_sha256(roster), 'cases': len(result),
                'scope': 'independent r128 extrema determine physical probe positions'}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference-roster', type=Path, required=True)
    parser.add_argument('--reference-archives', type=Path, nargs='+', required=True)
    parser.add_argument('--archive-sha256', nargs='+', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(args.reference_roster, args.reference_archives, args.output,
                             archive_sha256=args.archive_sha256)))


if __name__ == '__main__':
    main()
