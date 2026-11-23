"""Extend development geometry using verified cross-split near-duplicate audits."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256


def _load(source: Path) -> tuple[dict, list[dict], np.ndarray]:
    meta = json.loads((source / 'manifest.json').read_text(encoding='utf8'))
    geometry, records_path = source / 'geometry.npz', source / 'certified_manifest.json'
    if (file_sha256(geometry) != meta['geometry_sha256']
            or file_sha256(records_path) != meta['certified_manifest_sha256']):
        raise ValueError('source geometry identity mismatch')
    records = json.loads(records_path.read_text(encoding='utf8'))['records']
    with np.load(geometry, allow_pickle=False) as data:
        masks = data['binary_mask']
    if (masks.ndim != 3 or masks.dtype != np.uint8 or len(masks) != len(records)
            or len(masks) != meta['structures'] or list(masks.shape[1:]) != meta['shape']
            or not np.isin(masks, (0, 1)).all()):
        raise ValueError('invalid source geometry or record count')
    return meta, records, masks


def extend(base: Path, candidate: Path, audit_inputs: Path, audit_results: Path, output: Path) -> dict:
    """Retain the frozen base and append only extra development masks passing audit."""
    if output.exists():
        raise FileExistsError(output)
    base_meta, base_rows, base_masks = _load(base)
    candidate_meta, candidate_rows, candidate_masks = _load(candidate)
    pool = audit_inputs / 'pool'
    pool_manifest = json.loads((pool / 'manifest.json').read_text(encoding='utf8'))
    reference, source = audit_inputs / 'evaluation_reference.npz', pool / 'candidates.npz'
    if (file_sha256(source) != pool_manifest['candidate_sha256']
            or file_sha256(reference) != pool_manifest['reference_sha256']
            or pool_manifest['candidate_geometry_sha256'] != candidate_meta['geometry_sha256']
            or pool_manifest['reference_geometry_sha256'] != base_meta['geometry_sha256']):
        raise ValueError('audit input identity mismatch')
    base_keys = {r['mask_key'] for r in base_rows}
    if len(base_keys) != len(base_rows):
        raise ValueError('duplicate base masks')
    expected_extra = [i for i, r in enumerate(candidate_rows)
                      if r['split'] == 'development' and r['mask_key'] not in base_keys]
    expected_reference = [i for i, r in enumerate(base_rows) if r['split'] in ('validation', 'test')]
    if (pool_manifest['extra_source_indices'] != expected_extra
            or pool_manifest['reference_indices'] != expected_reference):
        raise ValueError('audit does not cover all extra development masks and frozen evaluation masks')
    with np.load(reference, allow_pickle=False) as data:
        if not np.array_equal(data['binary_mask'], base_masks[expected_reference]):
            raise ValueError('audit reference masks differ from frozen evaluation')
    with np.load(source, allow_pickle=False) as data:
        if not np.array_equal(data['binary_mask'], candidate_masks[expected_extra]):
            raise ValueError('audit pool masks differ from candidate development')
    seen, flagged = set(), set()
    reference_count = len(expected_reference)
    max_pixels = int(np.floor(.01 * base_masks.shape[1] * base_masks.shape[2] + 1e-9))
    shards = sorted(audit_results.glob('shard_*.json'))
    if not shards:
        raise ValueError('missing near-duplicate audits')
    for path in shards:
        result = json.loads(path.read_text(encoding='utf8'))
        if (result['excluded_sha256'] != file_sha256(reference) or result['pool_sha256'] != file_sha256(source)
                or result['frozen_manifest_sha256'] != file_sha256(pool / 'manifest.json')
                or result['prior_reference_count'] != reference_count or result['max_pixels'] != max_pixels
                or result['max_fraction'] != .01
                or [r['index'] for r in result['candidates']] != list(range(result['start'], result['stop']))):
            raise ValueError('near-duplicate audit identity mismatch')
        for row in result['candidates']:
            index = row['index']
            if index in seen or not 0 <= index < len(expected_extra):
                raise ValueError('duplicate or out-of-range audit row')
            seen.add(index)
            if any(m['reference_index'] < reference_count for m in row['matches']):
                flagged.add(index)
    if seen != set(range(len(expected_extra))):
        raise ValueError('near-duplicate audits do not cover every extra development mask')
    accepted = [expected_extra[i] for i in range(len(expected_extra)) if i not in flagged]
    rows = base_rows + [candidate_rows[i] for i in accepted]
    masks = np.concatenate((base_masks, candidate_masks[accepted]), axis=0)
    groups, keys = {}, set()
    for row, mask in zip(rows, masks):
        group = row['group'].replace('field_seed:', 'field:', 1)
        if (not group or row['split'] not in ('development', 'validation', 'test')
                or groups.setdefault(group, row['split']) != row['split'] or row['mask_key'] in keys
                or hash_raster_content(mask, material_kind='binary') != row['mask_key']):
            raise ValueError('combined geometry identity or split mismatch')
        keys.add(row['mask_key'])
    output.mkdir(parents=True)
    np.savez_compressed(output / 'geometry.npz', binary_mask=masks)
    certified = {'schema': 'phc2d.expanded_verified_gap_geometry.v1', 'structures': len(rows), 'records': rows,
                 'base_certified_manifest_sha256': base_meta['certified_manifest_sha256'],
                 'candidate_certified_manifest_sha256': candidate_meta['certified_manifest_sha256'],
                 'near_audit_shards_sha256': [file_sha256(p) for p in shards],
                 'accepted_candidate_indices': accepted, 'excluded_audit_indices': sorted(flagged)}
    (output / 'certified_manifest.json').write_text(json.dumps(certified, indent=2), encoding='utf8')
    certified_hash = file_sha256(output / 'certified_manifest.json')
    result = {'schema': 'phc2d.verified_gap_geometry.v1', 'structures': len(rows), 'shape': list(masks.shape[1:]),
              'split_counts': dict(Counter(r['split'] for r in rows)), 'added_development': len(accepted),
              'excluded_near_evaluation': len(flagged), 'geometry_sha256': file_sha256(output / 'geometry.npz'),
              'certified_manifest_sha256': certified_hash, 'source_manifest_sha256': certified_hash}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base', 'candidate', 'audit-inputs', 'audit-results', 'output'):
        parser.add_argument(f'--{name}', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(extend(args.base, args.candidate, args.audit_inputs, args.audit_results, args.output), indent=2))


if __name__ == '__main__':
    main()
