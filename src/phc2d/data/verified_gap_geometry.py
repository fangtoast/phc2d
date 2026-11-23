"""Export verified gap geometries for lightweight conditional model training.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import shutil

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256


def export(source: Path, output: Path) -> dict:
    """Copy verified raster masks and original records without resampling spectra."""
    import h5py

    if output.exists():
        raise FileExistsError(output)
    manifest_path, h5_path = source / 'manifest.json', source / 'positive.h5'
    manifest = json.loads(manifest_path.read_text(encoding='utf8'))
    if file_sha256(h5_path) != manifest['positive_h5_sha256']:
        raise ValueError('source HDF5 hash mismatch')
    records = manifest['records']
    if len(records) != manifest['structures'] or not records:
        raise ValueError('source record count mismatch')
    masks, keys, split_by_group = [], set(), {}
    with h5py.File(h5_path, 'r') as data:
        if len(data) != len(records):
            raise ValueError('source group count mismatch')
        for i, row in enumerate(records):
            group = data[f'sample_{i:06d}']
            mask = group['binary_mask'][:]
            if (json.loads(group.attrs['record_json']) != row or mask.ndim != 2
                    or mask.dtype != np.uint8 or not np.isin(mask, (0, 1)).all()
                    or hash_raster_content(mask, material_kind='binary') != row['mask_key']):
                raise ValueError('source mask or metadata mismatch')
            if masks and mask.shape != masks[0].shape:
                raise ValueError('inconsistent geometry shapes')
            lineage = row['group'].replace('field_seed:', 'field:', 1)
            if (row['split'] not in ('development', 'validation', 'test') or not lineage
                    or split_by_group.setdefault(lineage, row['split']) != row['split']
                    or row['mask_key'] in keys):
                raise ValueError('duplicate geometry or cross-split lineage')
            keys.add(row['mask_key'])
            masks.append(mask)
    output.mkdir(parents=True)
    np.savez_compressed(output / 'geometry.npz', binary_mask=np.stack(masks))
    shutil.copyfile(manifest_path, output / 'certified_manifest.json')
    result = {'schema': 'phc2d.verified_gap_geometry.v1', 'structures': len(records),
              'shape': list(masks[0].shape), 'split_counts': dict(Counter(r['split'] for r in records)),
              'source_manifest_sha256': file_sha256(manifest_path),
              'source_positive_h5_sha256': manifest['positive_h5_sha256'],
              'geometry_sha256': file_sha256(output / 'geometry.npz'),
              'certified_manifest_sha256': file_sha256(output / 'certified_manifest.json')}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(export(args.source, args.output), indent=2))


if __name__ == '__main__':
    main()
