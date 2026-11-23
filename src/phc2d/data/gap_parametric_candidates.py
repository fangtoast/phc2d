"""Select unlabeled parametric cells for a reproducible development pilot."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.periodic_geometry import periodic_d4_equivalent, symmetry_signature


def prepare(source: Path, excluded: Path, output: Path, *, families: tuple[str, ...],
            per_family: int, seed: int) -> dict:
    """Sample nominal bases without consulting physics, excluding equivalent masks."""
    if output.exists():
        raise FileExistsError(output)
    if not families or len(set(families)) != len(families) or per_family < 1:
        raise ValueError('unique families and a positive quota are required')
    with np.load(excluded, allow_pickle=False) as data:
        reference = list(data['binary_mask'])
    signatures = {}
    for i, mask in enumerate(reference):
        signatures.setdefault(symmetry_signature(mask), []).append(i)
    rng = np.random.default_rng(seed)
    rows, masks, used_bases = [], [], set()
    with np.load(source, allow_pickle=False) as archive:
        data = {name: archive[name] for name in ('family_id', 'perturbation', 'base_id', 'binary_mask', 'sample_id', 'structure_json')}
    for family in families:
        available = np.flatnonzero((data['family_id'] == family) & (data['perturbation'] == 'nominal'))
        rng.shuffle(available)
        count = 0
        for index in available:
            base = str(data['base_id'][index])
            if base in used_bases:
                continue
            mask = np.asarray(data['binary_mask'][index], dtype=np.uint8)
            if mask.ndim != 2 or not np.isin(mask, (0, 1)).all() or not mask.any() or mask.all():
                raise ValueError('invalid binary geometry')
            signature = symmetry_signature(mask)
            if any(periodic_d4_equivalent(mask, reference[i]) for i in signatures.get(signature, [])):
                continue
            signatures.setdefault(signature, []).append(len(reference))
            reference.append(mask)
            used_bases.add(base)
            rows.append({'index': len(rows), 'sample_id': str(data['sample_id'][index]),
                         'source': 'DAT009', 'source_row': int(index), 'group': base,
                         'family': family, 'split': 'development', 'proposal': 'nominal_parametric',
                         'mask_key': hash_raster_content(mask, material_kind='binary'),
                         'structure_json': str(data['structure_json'][index])})
            masks.append(mask)
            count += 1
            if count == per_family:
                break
        if count != per_family:
            raise ValueError(f'insufficient distinct nominal cells for {family}')
    output.mkdir(parents=True)
    np.savez_compressed(output / 'candidates.npz', binary_mask=np.asarray(masks, dtype=np.uint8))
    result = {'source_sha256': file_sha256(source), 'excluded_sha256': file_sha256(excluded),
              'candidate_sha256': file_sha256(output / 'candidates.npz'), 'seed': seed,
              'families': list(families), 'per_family': per_family, 'candidates': rows}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--excluded', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--family', action='append', required=True)
    parser.add_argument('--per-family', type=int, required=True)
    parser.add_argument('--seed', type=int, required=True)
    args = parser.parse_args()
    result = prepare(args.source, args.excluded, args.output, families=tuple(args.family),
                     per_family=args.per_family, seed=args.seed)
    print(json.dumps({'count': len(result['candidates']), 'candidate_sha256': result['candidate_sha256']}))


if __name__ == '__main__':
    main()
