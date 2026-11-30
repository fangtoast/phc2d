"""Freeze independently seeded periodic fields for split-specific replay.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.periodic_geometry import (
    independent_periodic_field,
    periodic_d4_equivalent,
    symmetry_signature,
)


def prepare_frozen_fields(excluded: Path, output: Path, *, seed: int, side: int,
            validation_count: int, test_count: int, development_count: int = 0) -> dict:
    """Freeze split and exact geometry identity before any physics calculation."""
    if output.exists():
        raise FileExistsError(output)
    if (side < 2 or min(validation_count, test_count, development_count) < 0
            or validation_count + test_count + development_count < 1):
        raise ValueError('nonnegative split counts and a positive total are required')
    with np.load(excluded, allow_pickle=False) as data:
        reference = list(data['binary_mask'])
    if any(mask.shape != (side, side) for mask in reference):
        raise ValueError('reference geometry shape differs')
    signatures: dict[bytes, list[int]] = {}
    for i, mask in enumerate(reference):
        signatures.setdefault(symmetry_signature(mask), []).append(i)
    rng = np.random.default_rng(seed)
    masks, rows, seeds = [], [], set()
    for split, count in (('development', development_count), ('validation', validation_count), ('test', test_count)):
        accepted, attempts = 0, 0
        while accepted < count and attempts < 100 * count:
            attempts += 1
            sample_seed = int(rng.integers(0, 2**32))
            if sample_seed in seeds:
                continue
            seeds.add(sample_seed)
            mask, params = independent_periodic_field(sample_seed, side)
            mask = mask.astype(np.uint8)
            signature = symmetry_signature(mask)
            if not mask.any() or mask.all() or any(periodic_d4_equivalent(mask, reference[i])
                                                    for i in signatures.get(signature, [])):
                continue
            signatures.setdefault(signature, []).append(len(reference))
            reference.append(mask)
            masks.append(mask)
            rows.append({'index': len(rows), 'sample_id': f'field_{sample_seed:010d}',
                         'group': f'field_seed:{sample_seed}', 'split': split,
                         'proposal': 'independent_periodic_field', **params,
                         'mask_key': hash_raster_content(mask, material_kind='binary')})
            accepted += 1
        if accepted != count:
            raise ValueError(f'insufficient unique fields for {split}')
    output.mkdir(parents=True)
    np.savez_compressed(output / 'candidates.npz', binary_mask=np.asarray(masks, dtype=np.uint8))
    result = {'schema': 'phc2d.frozen_field_candidates.v1', 'seed': seed, 'side': side,
              'excluded_sha256': file_sha256(excluded), 'candidate_sha256': file_sha256(output / 'candidates.npz'),
              'development_count': development_count, 'validation_count': validation_count, 'test_count': test_count,
              'near_duplicate_audit': 'required_before_acceptance', 'candidates': rows}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def frozen_fields_main():
    parser = argparse.ArgumentParser(description='Freeze independently seeded periodic fields into validation and test groups.')
    parser.add_argument('--excluded', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--side', type=int, required=True)
    parser.add_argument('--validation-count', type=int, required=True)
    parser.add_argument('--test-count', type=int, required=True)
    parser.add_argument('--development-count', type=int, default=0)
    args = parser.parse_args()
    result = prepare_frozen_fields(args.excluded, args.output, seed=args.seed, side=args.side,
                     validation_count=args.validation_count, test_count=args.test_count, development_count=args.development_count)
    print(json.dumps({'count': len(result['candidates']), 'candidate_sha256': result['candidate_sha256']}))
