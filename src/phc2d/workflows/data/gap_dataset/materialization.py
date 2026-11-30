"""Data workflows for materializing datasets and adding verified labels.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import json
import shutil
from collections import Counter
from copy import deepcopy
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_certified_intervals import certified_interval, validate_secondary_spectrum
from phc2d.data.periodic_geometry import periodic_d4_equivalent, symmetry_signature


def materialize(source: Path, allocation: Path, output: Path) -> dict:
    """Copy assigned verified cells, checking split, provenance, and quotas.

    The output retains the source spectra and certified record for each cell;
    the allocation adds only the selected primary pair and optional reservation.
    """
    import h5py

    if output.exists():
        raise FileExistsError(output)
    manifest_path = source / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf8"))
    selection = json.loads(allocation.read_text(encoding="utf8"))
    if (selection.get("source_manifest_sha256") != file_sha256(manifest_path)
            or not selection.get("complete")
            or file_sha256(source / "positive.h5") != manifest["positive_h5_sha256"]):
        raise ValueError("source identity or complete allocation is invalid")
    records = manifest["records"]
    lookup = {row["mask_key"]: (i, row) for i, row in enumerate(records)}
    if len(lookup) != len(records):
        raise ValueError("source contains duplicate mask keys")
    chosen, counts, reservations, reservation_groups, groups, seen = [], Counter(), Counter(), Counter(), {}, set()
    for item in selection["assignment"]:
        key = item["mask_key"]
        if key in seen or key not in lookup:
            raise ValueError("allocation contains duplicate or unknown masks")
        index, row = lookup[key]
        split, band, group = item["split"], item["lower_band"], item["group"]
        if (split not in selection["splits"] or not isinstance(band, int)
                or not 1 <= band <= len(selection["splits"][split]["counts"])
                or split != row["split"] or group != row["group"]
                or band not in row["valid_pairs"]):
            raise ValueError("allocation differs from certified record")
        lower, upper, uncertainty = certified_interval(row, band)
        if group in groups and groups[group] != split:
            raise ValueError("lineage group crosses splits")
        frequency = item.get("reserved_frequency")
        if frequency is not None and not lower + uncertainty < frequency < upper - uncertainty:
            raise ValueError("reserved frequency is not reliably covered")
        if frequency is not None:
            reservations[split, band, frequency] += 1
            reservation_groups[split, band, frequency, group] += 1
        groups[group] = split
        seen.add(key)
        counts[split, band] += 1
        chosen.append((index, row, item))
    cap = selection.get("target_group_cap")
    if cap is not None and (not isinstance(cap, int) or cap < 1
                            or any(count > cap for count in reservation_groups.values())):
        raise ValueError("target reservation exceeds lineage cap")
    for split, summary in selection["splits"].items():
        quota = summary["quota_per_pair"]
        if (not summary["complete"] or any(count != quota for count in summary["counts"])
                or any(counts[split, band] != count
                       for band, count in enumerate(summary["counts"], 1))
                or any(reservations[split, target["lower_band"], target["frequency"]]
                       != target["reserved"] or target["reserved"] != target["minimum"]
                       for target in summary.get("targets", []))):
            raise ValueError("allocation counts do not match summary")
    if set(split for split, _ in counts) != set(selection["splits"]):
        raise ValueError("allocation contains an unreported split")
    with h5py.File(source / "positive.h5", "r") as src:
        for index, row, item in chosen:
            group = src[f"sample_{index:06d}"]
            if (json.loads(group.attrs["record_json"]) != row
                    or hash_raster_content(group["binary_mask"][:], material_kind="binary") != row["mask_key"]):
                raise ValueError("stored geometry or record differs from source manifest")
            band = item['lower_band']
            if band != row['lower_band']:
                validate_secondary_spectrum(row, band, group)
        output.mkdir(parents=True)
        output_records = []
        with h5py.File(output / "positive.h5", "w") as dst:
            dst.attrs["schema"] = "phc2d.balanced_verified_gap_dataset.v1"
            dst.attrs["frequency_unit"] = "a/lambda"
            for i, (index, row, item) in enumerate(chosen):
                src.copy(f"sample_{index:06d}", dst, name=f"sample_{i:06d}")
                group = dst[f"sample_{i:06d}"]
                effective = deepcopy(row)
                band = item['lower_band']
                if band != row['lower_band']:
                    primary = group.create_group('source_primary_spectrum')
                    group.copy('bands', primary, name='bands')
                    group.copy('k_points', primary, name='k_points')
                    primary.attrs['lower_band'] = row['lower_band']
                    lower, upper, uncertainty = certified_interval(row, band)
                    effective.setdefault('pair_labels', {})[str(row['lower_band'])] = {
                        'lower': row['lower'], 'upper': row['upper'], 'uncertainty': row['uncertainty'],
                        'refinement_sha256': row.get('refinement_sha256'), 'source_batch': row.get('source_batch')}
                    secondary = json.loads(group[f'certified_pairs/{band}'].attrs['record_json'])
                    effective.update({key: value for key, value in secondary.items() if key != 'valid_pairs'})
                    effective['source_batch'] = row['pair_labels'][str(band)]['source_batch']
                    group.attrs['source_record_json'] = json.dumps(row)
                    del group['bands'], group['k_points']
                    group.copy(group[f'certified_pairs/{band}/bands'], group, name='bands')
                    group.copy(group[f'certified_pairs/{band}/k_points'], group, name='k_points')
                    group.attrs['record_json'] = json.dumps(effective)
                group.attrs["allocation_json"] = json.dumps(item)
                output_records.append(effective)
    result = {"schema": "phc2d.balanced_verified_gap_dataset.v1",
              "structures": len(chosen), "splits": selection["splits"],
              "records": output_records,
              "target_group_cap": cap,
              "source_manifest_sha256": file_sha256(manifest_path),
              "source_positive_h5_sha256": manifest["positive_h5_sha256"],
              "allocation_sha256": file_sha256(allocation),
              "positive_h5_sha256": file_sha256(output / "positive.h5")}
    (output / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def materialize_main() -> None:
    parser = argparse.ArgumentParser(description='Materialize a balanced, verified gap allocation as a traceable dataset.')
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--allocation", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = materialize(args.source, args.allocation, args.output)
    print(json.dumps({key: value for key, value in result.items() if key != "records"}))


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


def extend_main() -> None:
    parser = argparse.ArgumentParser(description='Append independently verified development geometries to a mixed gap dataset.\n\nAuthor: fangtoast\nEmail: fangtoast@foxmail.com\nCopyright (c) 2026 fangtoast. All rights reserved.\n')
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--batches', type=Path, nargs='+', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--frozen-manifest', type=Path, action='append', default=[])
    args = parser.parse_args()
    result = extend(args.source, args.batches, args.output, frozen_manifests=tuple(args.frozen_manifest))
    print(json.dumps({key: value for key, value in result.items() if key != 'records'}))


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


def overlay_main() -> None:
    parser = argparse.ArgumentParser(description='Attach independently certified band pairs to existing verified geometries.\n\nAuthor: fangtoast\nEmail: fangtoast@foxmail.com\nCopyright (c) 2026 fangtoast. All rights reserved.\n')
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--batch', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--origin', type=Path, help='original source snapshot if the current dataset grew')
    args = parser.parse_args()
    result = overlay(args.source, args.batch, args.output, origin=args.origin)
    print(json.dumps({k: v for k, v in result.items() if k != 'records'}))
