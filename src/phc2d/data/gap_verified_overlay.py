"""Attach independently certified band pairs to existing verified geometries.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import json
from pathlib import Path
import shutil

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_certified_intervals import certified_interval, validate_secondary_spectrum


def overlay(source: Path, batch: Path, output: Path, *, origin: Path | None = None) -> dict:
    """Attach certified pairs, optionally verifying their older source snapshot."""
    import h5py

    if output.exists():
        raise FileExistsError(output)
    base = json.loads((source / 'manifest.json').read_text(encoding='utf8'))
    added = json.loads((batch / 'manifest.json').read_text(encoding='utf8'))
    origin = source if origin is None else origin
    old = json.loads((origin / 'manifest.json').read_text(encoding='utf8'))
    if (file_sha256(source / 'positive.h5') != base['positive_h5_sha256']
            or file_sha256(batch / 'positive.h5') != added['positive_h5_sha256']
            or file_sha256(origin / 'positive.h5') != old['positive_h5_sha256']):
        raise ValueError('dataset or batch hash mismatch')
    if added.get('source_manifest_sha256') != file_sha256(origin / 'manifest.json'):
        raise ValueError('batch does not identify the source manifest')
    records = deepcopy(base['records'])
    if len(records) != base['structures']:
        raise ValueError('source structure count mismatch')
    lookup = {row['mask_key']: i for i, row in enumerate(records)}
    if len(lookup) != len(records):
        raise ValueError('source contains duplicate geometry keys')
    origin_lookup = {row['mask_key']: i for i, row in enumerate(old['records'])}
    if len(origin_lookup) != len(old['records']) or len(origin_lookup) != old['structures']:
        raise ValueError('origin contains duplicated or missing structures')
    positive = [row for row in added['candidates'] if row['valid_pairs']]
    expected = {row['index']: row for row in positive}
    if len(expected) != len(positive):
        raise ValueError('batch contains duplicate candidate indices')
    pending = {}
    band_count = len(base['positive_by_band'])
    batch_manifest_sha256 = file_sha256(batch / 'manifest.json')
    with h5py.File(source / 'positive.h5', 'r') as src, h5py.File(batch / 'positive.h5', 'r') as incoming, \
            h5py.File(origin / 'positive.h5', 'r') as previous:
        if len(src) != len(records) or len(previous) != len(old['records']) or len(incoming) != len(expected):
            raise ValueError('source or batch item count mismatch')
        lineage_splits = {}
        for i, row in enumerate(records):
            group = src[f'sample_{i:06d}']
            if (json.loads(group.attrs['record_json']) != row
                    or hash_raster_content(group['binary_mask'][:], material_kind='binary') != row['mask_key']):
                raise ValueError('source record differs from manifest')
            if lineage_splits.setdefault(row['group'], row['split']) != row['split']:
                raise ValueError('source lineage crosses splits')
            if (not row['valid_pairs'] or len(set(row['valid_pairs'])) != len(row['valid_pairs'])
                    or any(not isinstance(b, int) or not 1 <= b <= band_count for b in row['valid_pairs'])):
                raise ValueError('invalid source certified pairs')
            for band in row['valid_pairs']:
                certified_interval(row, band)
                if band != row['lower_band']:
                    validate_secondary_spectrum(row, band, group)
        if base['positive_by_band'] != [sum(b in row['valid_pairs'] for row in records)
                                        for b in range(1, band_count + 1)]:
            raise ValueError('source per-band counts differ')
        for index, row in expected.items():
            group = incoming[f'candidate_{index:04d}']
            if json.loads(group.attrs['record_json']) != row:
                raise ValueError('batch record differs from manifest')
            key, band = row['mask_key'], row['lower_band']
            if key not in lookup or key not in origin_lookup or row['valid_pairs'] != [band] or not row.get('numerical_gate'):
                raise ValueError('batch geometry or certified pair invalid')
            if band > band_count:
                raise ValueError('band exceeds source spectrum metadata')
            position = lookup[key]
            original = records[position]
            origin_index = origin_lookup[key]
            origin_record = old['records'][origin_index]
            origin_group = previous[f'sample_{origin_index:06d}']
            if (json.loads(origin_group.attrs['record_json']) != origin_record
                    or origin_record['group'] != row['group'] or origin_record['split'] != row['split']):
                raise ValueError('batch lineage or split differs from origin')
            if row['split'] != original['split'] or row['group'] != original['group']:
                raise ValueError('batch lineage or split differs from source')
            if band in original['valid_pairs'] or (position, band) in pending:
                raise ValueError('pair is already certified')
            mask, points, bands = group['binary_mask'][:], group['k_points'][:], group['bands'][:]
            original_mask = src[f'sample_{position:06d}/binary_mask'][:]
            if (hash_raster_content(mask, material_kind='binary') != key
                    or not np.array_equal(mask, original_mask) or not np.array_equal(mask, origin_group['binary_mask'][:])
                    or points.ndim != 2 or points.shape[1] != 2
                    or bands.ndim != 2 or bands.shape[0] != len(points) or not 1 <= band < bands.shape[1]
                    or bands.shape[1] != src[f'sample_{position:06d}/bands'].shape[1]
                    or not np.isfinite(points).all() or not np.isfinite(bands).all()):
                raise ValueError('batch geometry or spectrum invalid')
            lower, upper, uncertainty = certified_interval(row, band)
            if (upper - lower <= 2 * uncertainty
                    or not np.isclose(bands[:, band - 1].max(), lower, atol=1e-7, rtol=0)
                    or not np.isclose(bands[:, band].min(), upper, atol=1e-7, rtol=0)):
                raise ValueError('batch spectrum or numerical interval invalid')
            pending[position, band] = (row, points, bands)
        by_position = {}
        for (position, band), (row, points, bands) in pending.items():
            record = records[position]
            record['valid_pairs'] = sorted([*record['valid_pairs'], band])
            record.setdefault('pair_labels', {})[str(band)] = {
                'lower': row['lower'], 'upper': row['upper'], 'uncertainty': row['uncertainty'],
                'refinement_sha256': row['refinement_sha256'], 'source_batch': batch.as_posix(),
                'batch_manifest_sha256': batch_manifest_sha256}
            by_position.setdefault(position, []).append((band, row, points, bands))
        output.mkdir(parents=True)
        # Copy the verified file once, then edit only the affected geometries.
        # Recreating every HDF5 group is costly for large accumulated datasets.
        shutil.copyfile(source / 'positive.h5', output / 'positive.h5')
        with h5py.File(output / 'positive.h5', 'r+') as dst:
            for name in list(dst.attrs):
                del dst.attrs[name]
            dst.attrs['schema'] = 'phc2d.verified_gap_multiband.v1'
            dst.attrs['frequency_unit'] = 'a/lambda'
            for i, additions in by_position.items():
                group = dst[f'sample_{i:06d}']
                group.attrs['record_json'] = json.dumps(records[i])
                for band, extra, points, bands in additions:
                    target = group.require_group('certified_pairs').create_group(str(band))
                    target['k_points'] = points
                    target['bands'] = bands
                    target.attrs['record_json'] = json.dumps(extra)
                    target.attrs['batch_manifest_sha256'] = batch_manifest_sha256
    result = {'schema': 'phc2d.verified_gap_multiband.v1', 'structures': len(records),
              'positive_by_band': [sum(b in row['valid_pairs'] for row in records) for b in range(1, band_count + 1)],
              'records': records, 'source_manifest_sha256': file_sha256(source / 'manifest.json'),
              'source_positive_h5_sha256': base['positive_h5_sha256'],
              'origin_manifest_sha256': file_sha256(origin / 'manifest.json'),
              'overlay_manifest_sha256': batch_manifest_sha256,
              'added_certified_pairs': len(pending), 'positive_h5_sha256': file_sha256(output / 'positive.h5')}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--batch', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--origin', type=Path, help='original source snapshot if the current dataset grew')
    args = parser.parse_args()
    result = overlay(args.source, args.batch, args.output, origin=args.origin)
    print(json.dumps({k: v for k, v in result.items() if k != 'records'}))


if __name__ == '__main__':
    main()
