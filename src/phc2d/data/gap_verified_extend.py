"""Append independently verified development geometries to a mixed gap dataset.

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
from phc2d.data.periodic_geometry import periodic_d4_equivalent, symmetry_signature


def _lineage(value: str) -> str:
    return value.replace('field_seed:', 'field:', 1)


def _validate_primary(row: dict, group, band_count: int) -> np.ndarray:
    mask, points, bands = group['binary_mask'][:], group['k_points'][:], group['bands'][:]
    band = row['lower_band']
    if (json.loads(group.attrs['record_json']) != row
            or hash_raster_content(mask, material_kind='binary') != row['mask_key']
            or points.ndim != 2 or points.shape[1] != 2 or bands.ndim != 2
            or bands.shape != (len(points), band_count + 1)
            or not np.isfinite(points).all() or not np.isfinite(bands).all()
            or not 1 <= band <= band_count):
        raise ValueError('geometry, primary spectrum, or record differs')
    lower, upper, uncertainty = certified_interval(row, band)
    if (upper - lower <= 2 * uncertainty
            or not np.isclose(bands[:, band - 1].max(), lower, atol=1e-7, rtol=0)
            or not np.isclose(bands[:, band].min(), upper, atol=1e-7, rtol=0)):
        raise ValueError('primary spectrum differs from certified interval')
    return mask


def extend(source: Path, batches: list[Path], output: Path, *,
           frozen_manifests: tuple[Path, ...] = ()) -> dict:
    """Copy a mixed source and append verified, non-equivalent cells.

    Appended evaluation records require their original frozen manifest and
    matching geometry, lineage and split. Cross-split near-duplicate checks remain an
    external gate, since exact periodic equivalence is insufficient.
    """
    import h5py

    if output.exists():
        raise FileExistsError(output)
    if not batches or len(set(batches)) != len(batches) or source in batches:
        raise ValueError('distinct source and batches required')
    base = json.loads((source / 'manifest.json').read_text(encoding='utf8'))
    if file_sha256(source / 'positive.h5') != base['positive_h5_sha256']:
        raise ValueError('source hash mismatch')
    records = deepcopy(base['records'])
    band_count = len(base['positive_by_band'])
    if not band_count or len(records) != base['structures']:
        raise ValueError('source count or band metadata invalid')
    keys, groups, signatures, masks = set(), {}, {}, []

    def register(row: dict, mask: np.ndarray) -> None:
        key, split, group = row['mask_key'], row['split'], _lineage(row['group'])
        if split not in ('development', 'validation', 'test') or not group:
            raise ValueError('invalid split or lineage')
        if groups.setdefault(group, split) != split:
            raise ValueError('lineage crosses splits')
        if key in keys:
            raise ValueError('duplicate geometry key')
        signature = symmetry_signature(mask)
        if any(periodic_d4_equivalent(mask, masks[i]) for i in signatures.get(signature, [])):
            raise ValueError('periodically equivalent geometry')
        signatures.setdefault(signature, []).append(len(masks))
        masks.append(mask)
        keys.add(key)

    with h5py.File(source / 'positive.h5', 'r') as src:
        if len(src) != len(records):
            raise ValueError('source geometry count differs')
        for i, row in enumerate(records):
            valid = row['valid_pairs']
            if (not valid or row['lower_band'] not in valid or len(valid) != len(set(valid))
                    or any(not isinstance(b, int) or not 1 <= b <= band_count for b in valid)):
                raise ValueError('invalid source certified pairs')
            group = src[f'sample_{i:06d}']
            mask = _validate_primary(row, group, band_count)
            for band in valid:
                if band != row['lower_band']:
                    validate_secondary_spectrum(row, band, group)
            register(row, mask)
    if base['positive_by_band'] != [sum(b in row['valid_pairs'] for row in records)
                                    for b in range(1, band_count + 1)]:
        raise ValueError('source band counts differ')

    frozen_sources = {}
    for path in frozen_manifests:
        digest = file_sha256(path)
        if digest in frozen_sources:
            raise ValueError('duplicate frozen manifest')
        frozen = json.loads(path.read_text(encoding='utf8'))
        identities = {(row['sample_id'], row['mask_key'], _lineage(row['group']), row['split'])
                      for row in frozen['candidates']}
        if len(identities) != len(frozen['candidates']):
            raise ValueError('duplicate frozen candidate identity')
        frozen_sources[digest] = identities

    additions, input_hashes = [], []
    for batch in batches:
        manifest = json.loads((batch / 'manifest.json').read_text(encoding='utf8'))
        if file_sha256(batch / 'positive.h5') != manifest['positive_h5_sha256']:
            raise ValueError('batch hash mismatch')
        rows = [row for row in manifest['candidates'] if row['valid_pairs']]
        if len({row['index'] for row in rows}) != len(rows):
            raise ValueError('duplicate batch candidate index')
        if any(row['split'] != 'development' for row in rows):
            frozen = manifest.get('frozen_manifest_sha256')
            if not isinstance(frozen, str) or frozen not in frozen_sources or any(
                    (row['sample_id'], row['mask_key'], _lineage(row['group']), row['split'])
                    not in frozen_sources[frozen]
                    for row in rows if row['split'] != 'development'):
                raise ValueError('unverified or unauthorized frozen split')
        with h5py.File(batch / 'positive.h5', 'r') as incoming:
            if len(incoming) != len(rows):
                raise ValueError('batch positive count differs')
            for row in rows:
                if (row['split'] not in ('development', 'validation', 'test')
                        or row['valid_pairs'] != [row['lower_band']]
                        or not row.get('numerical_gate')):
                    raise ValueError('only verified primary pairs may be appended')
                group = incoming[f"candidate_{row['index']:04d}"]
                mask = _validate_primary(row, group, band_count)
                register(row, mask)
                additions.append((batch, row))
        input_hashes.append({'batch': batch.as_posix(), 'manifest_sha256': file_sha256(batch / 'manifest.json'),
                             'positive_h5_sha256': manifest['positive_h5_sha256']})

    output.mkdir(parents=True)
    shutil.copyfile(source / 'positive.h5', output / 'positive.h5')
    with h5py.File(output / 'positive.h5', 'r+') as dst:
        for batch, row in additions:
            with h5py.File(batch / 'positive.h5', 'r') as incoming:
                name = f'sample_{len(records):06d}'
                incoming.copy(f"candidate_{row['index']:04d}", dst, name=name)
            appended = dict(row, source_batch=batch.as_posix())
            dst[name].attrs['record_json'] = json.dumps(appended)
            records.append(appended)
    result = {'schema': 'phc2d.verified_gap_multiband.v1', 'structures': len(records),
              'positive_by_band': [sum(b in row['valid_pairs'] for row in records)
                                   for b in range(1, band_count + 1)],
              'records': records, 'source_manifest_sha256': file_sha256(source / 'manifest.json'),
              'source_positive_h5_sha256': base['positive_h5_sha256'], 'appended_batches': input_hashes,
              'frozen_manifest_sha256': sorted(frozen_sources),
              'added_structures': len(additions), 'positive_h5_sha256': file_sha256(output / 'positive.h5')}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--batches', type=Path, nargs='+', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--frozen-manifest', type=Path, action='append', default=[])
    args = parser.parse_args()
    result = extend(args.source, args.batches, args.output, frozen_manifests=tuple(args.frozen_manifest))
    print(json.dumps({key: value for key, value in result.items() if key != 'records'}))


if __name__ == '__main__':
    main()
