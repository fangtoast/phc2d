"""Freeze equal-budget v51 retrieval and periodic local-deformation candidates.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_certified_intervals import certified_interval
from phc2d.data.periodic_geometry import periodic_warp
from phc2d.inverse.generative.verified_diffusion import evaluation_requests, load_geometry


def retrieval_roster(config: dict, request_set: str, *, base_seed: int = 20262451) -> list[dict]:
    """Keep first-stage warp seeds stable when expanding the frozen request roster."""
    if request_set not in ('first', 'all'):
        raise ValueError('retrieval roster must be first or all')
    first = evaluation_requests(config, 'first')
    all_requests = evaluation_requests(config, 'all')
    keys = lambda rows: [(int(row['lower_band']), float(row['frequency'])) for row in rows]
    first_keys, all_keys = keys(first), keys(all_requests)
    if (len(set(first_keys)) != len(first_keys) or len(set(all_keys)) != len(all_keys)
            or not set(first_keys).issubset(all_keys)):
        raise ValueError('retrieval roster contains duplicate or unfrozen requests')
    stable = first_keys + [key for key in all_keys if key not in set(first_keys)]
    selected = first if request_set == 'first' else all_requests
    return [{'condition': row, 'seed': base_seed + stable.index(key)} for row, key in zip(selected, keys(selected))]


def freeze(data: Path, output: Path, *, source_manifest_sha256: str, geometry_sha256: str,
           lower_band: int, frequency: float, count: int, seed: int) -> dict:
    """Rank development records by certified target margin and deform each parent once."""
    if output.exists():
        raise FileExistsError(output)
    if lower_band < 1 or count < 1 or not np.isfinite(frequency):
        raise ValueError('invalid retrieval request')
    if file_sha256(data / 'geometry.npz') != geometry_sha256:
        raise ValueError('geometry hash mismatch')
    masks, records = load_geometry(data, source_manifest_sha256=source_manifest_sha256)
    ranked = []
    for index, row in enumerate(records):
        if row['split'] != 'development' or lower_band not in row['valid_pairs']:
            continue
        low, high, uncertainty = certified_interval(row, lower_band)
        margin = min(frequency - low - uncertainty, high - uncertainty - frequency)
        ranked.append((float(margin), index))
    ranked.sort(key=lambda item: (-item[0], item[1]))
    if len(ranked) < count:
        raise ValueError('insufficient development records for equal candidate budget')
    ranked = ranked[:count]
    parents = np.stack([masks[index] for _, index in ranked])
    rng = np.random.default_rng(seed)
    deformed, parameters = [], []
    for mask in parents:
        amplitudes = rng.uniform(-2, 2, size=2)
        phases = rng.uniform(0, 2 * np.pi, size=2)
        deformed.append(periodic_warp(mask, amplitudes=tuple(amplitudes), phases=tuple(phases)))
        parameters.append({'amplitudes': amplitudes.tolist(), 'phases': phases.tolist()})
    output.mkdir(parents=True)
    np.savez_compressed(output / 'retrieval.npz', binary_mask=parents)
    np.savez_compressed(output / 'retrieval_warp.npz', binary_mask=np.stack(deformed))
    result = {'source_manifest_sha256': source_manifest_sha256, 'geometry_sha256': geometry_sha256,
              'lower_band': lower_band, 'frequency': frequency, 'count': count, 'seed': seed,
              'ranking': 'descending_certified_target_margin_then_record_index',
              'retrieval_sha256': file_sha256(output / 'retrieval.npz'),
              'retrieval_warp_sha256': file_sha256(output / 'retrieval_warp.npz'),
              'parents': [{'record_index': index, 'certified_margin': margin, 'warp': parameters[i]}
                          for i, (margin, index) in enumerate(ranked)]}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--source-manifest-sha256', required=True)
    parser.add_argument('--geometry-sha256', required=True)
    parser.add_argument('--lower-band', type=int, required=True)
    parser.add_argument('--frequency', type=float, required=True)
    parser.add_argument('--count', type=int, required=True)
    parser.add_argument('--seed', type=int, required=True)
    args = parser.parse_args()
    print(json.dumps(freeze(args.data, args.output, source_manifest_sha256=args.source_manifest_sha256,
        geometry_sha256=args.geometry_sha256, lower_band=args.lower_band, frequency=args.frequency,
        count=args.count, seed=args.seed)))


if __name__ == '__main__':
    main()
