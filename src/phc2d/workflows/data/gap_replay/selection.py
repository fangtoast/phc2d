"""Select and freeze development and held-out candidates for dense MPB replay.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_frequency_assignment import assign
from phc2d.data.periodic_geometry import periodic_d4_equivalent, symmetry_signature


def prepare_development_replay(pool: Path, coarse_files: tuple[Path, ...], output: Path, *,
            targets: tuple[tuple[int, int, tuple[float, ...]], ...], seed: int) -> dict:
    """Prioritize target-covering coarse gaps, then sample other gaps without reuse."""
    if output.exists():
        raise FileExistsError(output)
    if not coarse_files or not targets or len({x[0] for x in targets}) != len(targets):
        raise ValueError('coarse results and distinct band targets required')
    source_path = pool / 'manifest.json'
    source = json.loads(source_path.read_text(encoding='utf8'))
    if file_sha256(pool / 'candidates.npz') != source['candidate_sha256']:
        raise ValueError('candidate pool identity mismatch')
    results = {}
    for path in coarse_files:
        record = json.loads(path.read_text(encoding='utf8'))
        if (record.get('candidate_pool_sha256') != source['candidate_sha256']
                or record.get('pool_manifest_sha256') != file_sha256(source_path)):
            raise ValueError('coarse result pool mismatch')
        for key, row in record['candidate_results'].items():
            index = int(key)
            if index in results or row['status'] != 'computed':
                raise ValueError('duplicate or failed coarse candidate')
            results[index] = row
    if set(results) != set(range(len(source['candidates']))):
        raise ValueError('incomplete coarse candidate pool')
    rng = np.random.default_rng(seed)
    used = set()
    groups = []
    for band, quota, frequencies in targets:
        if band < 1 or quota < 1 or not frequencies or not np.isfinite(frequencies).all():
            raise ValueError('invalid band quota or targets')
        options = []
        for index, row in results.items():
            if band > len(row['lower']) or band > len(row['upper']):
                raise ValueError('band absent from coarse spectra')
            lo, hi = row['lower'][band - 1], row['upper'][band - 1]
            if index not in used and np.isfinite(lo) and np.isfinite(hi) and lo < hi:
                hit = any(lo < frequency < hi for frequency in frequencies)
                options.append((index, hit))
        rng.shuffle(options)
        options.sort(key=lambda row: not row[1])
        chosen = options[:quota]
        used.update(index for index, _ in chosen)
        groups.append({'band': band, 'quota': quota, 'frequencies': list(frequencies),
                       'coarse_target_hits': sum(hit for _, hit in chosen),
                       'pool_indices': [index for index, _ in chosen]})
    output.mkdir(parents=True)
    with np.load(pool / 'candidates.npz') as data:
        for group in groups:
            band = group['band']
            folder = output / f'b{band:02d}'
            folder.mkdir()
            rows = []
            for i, old in enumerate(group['pool_indices']):
                original = source['candidates'][old]
                mask = data['binary_mask'][old].astype(np.uint8)
                if original['split'] != 'development' or hash_raster_content(mask, material_kind='binary') != original['mask_key']:
                    raise ValueError('development geometry identity mismatch')
                np.save(folder / f'candidate_{i:04d}.npy', mask, allow_pickle=False)
                rows.append({**original, 'index': i, 'coarse_index': old,
                             'mask_sha256': hashlib.sha256(mask.tobytes()).hexdigest()})
            (folder / 'manifest.json').write_text(json.dumps({'lower_band': band,
                'frequency': group['frequencies'][0], 'candidate_pool_sha256': source['candidate_sha256'],
                'coarse_results_sha256': [file_sha256(p) for p in coarse_files], 'candidates': rows}, indent=2), encoding='utf8')
    summary = {'candidate_pool_sha256': source['candidate_sha256'], 'coarse_results_sha256': [file_sha256(p) for p in coarse_files],
               'seed': seed, 'groups': groups}
    (output / 'manifest.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary


def prepare_frozen_refinement(pool: Path, coarse: Path, output: Path, *, frequencies: tuple[float, ...], quota: int) -> dict:
    """Assign coarse gaps once per cell; preserve frozen groups and split identities."""
    if output.exists():
        raise FileExistsError(output)
    if not frequencies or quota < 1 or not np.isfinite(frequencies).all():
        raise ValueError('invalid frequency or quota')
    manifest_path = pool / 'manifest.json'
    frozen = json.loads(manifest_path.read_text(encoding='utf8'))
    if file_sha256(pool / 'candidates.npz') != frozen['candidate_sha256']:
        raise ValueError('frozen geometry hash mismatch')
    result = json.loads(coarse.read_text(encoding='utf8'))
    original = frozen['candidates']
    if (result.get('candidate_pool_sha256') != frozen['candidate_sha256']
            or result.get('pool_manifest_sha256') != file_sha256(manifest_path)):
        raise ValueError('coarse results do not match frozen candidate pool')
    if result['computed'] != len(original) or result['physical_unique'] != len(original):
        raise ValueError('coarse evaluation incomplete')
    rows = []
    for i, row in enumerate(original):
        cell = result['candidate_results'].get(str(i))
        if row['index'] != i or row['split'] not in ('validation', 'test') or not cell or cell['status'] != 'computed':
            raise ValueError('invalid frozen candidate identity')
        lower, upper = cell['lower'], cell['upper']
        if len(lower) != len(frequencies) or len(upper) != len(frequencies):
            raise ValueError('coarse pair count differs')
        pairs = [j + 1 for j, (a, b) in enumerate(zip(lower, upper)) if np.isfinite(a) and np.isfinite(b) and a < b]
        rows.append({'mask_key': row['mask_key'], 'group': row['group'], 'split': row['split'], 'valid_pairs': pairs})
    assignment = assign(rows, {'validation': quota, 'test': quota}, band_pairs=len(frequencies))
    by_key = {row['mask_key']: i for i, row in enumerate(original)}
    by_group = {}
    for chosen in assignment['assignment']:
        by_group.setdefault((chosen['split'], chosen['lower_band']), []).append(by_key[chosen['mask_key']])
    output.mkdir(parents=True)
    with np.load(pool / 'candidates.npz') as data:
        for (split, band), ids in sorted(by_group.items()):
            folder = output / f'{split}_b{band:02d}'
            folder.mkdir()
            entries = []
            for index, source in enumerate(ids):
                row = original[source]
                mask = data['binary_mask'][source].astype(np.uint8)
                if hash_raster_content(mask, material_kind='binary') != row['mask_key']:
                    raise ValueError('candidate mask identity mismatch')
                np.save(folder / f'candidate_{index:04d}.npy', mask, allow_pickle=False)
                entries.append({**row, 'index': index, 'coarse_index': source,
                                'mask_sha256': hashlib.sha256(mask.tobytes()).hexdigest()})
            (folder / 'manifest.json').write_text(json.dumps({'lower_band': band,
                'frequency': frequencies[band - 1], 'frozen_manifest_sha256': file_sha256(manifest_path),
                'coarse_results_sha256': file_sha256(coarse), 'candidates': entries}, indent=2), encoding='utf8')
    summary = {'frozen_manifest_sha256': file_sha256(manifest_path), 'coarse_results_sha256': file_sha256(coarse),
               'quota': quota, 'splits': assignment['splits'],
               'groups': [{'split': s, 'band': b, 'count': len(ids), 'frequency': frequencies[b - 1]}
                          for (s, b), ids in sorted(by_group.items())]}
    (output / 'manifest.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary


def prepare_frozen_target_replay(pool: Path, coarse: Path, output: Path, *, lower_band: int,
            frequencies: tuple[float, ...], quota: int) -> dict:
    """Select first coarse hits per frozen split and focus without reassigning parents."""
    if output.exists():
        raise FileExistsError(output)
    if lower_band < 1 or quota < 1 or not frequencies or len(set(frequencies)) != len(frequencies) or not np.isfinite(frequencies).all():
        raise ValueError('invalid band, frequency or quota')
    manifest_path = pool / 'manifest.json'
    source = json.loads(manifest_path.read_text(encoding='utf8'))
    if source.get('schema') != 'phc2d.frozen_guided_candidates.v1' or file_sha256(pool / 'candidates.npz') != source['candidate_sha256']:
        raise ValueError('frozen guided pool identity mismatch')
    result = json.loads(coarse.read_text(encoding='utf8'))
    rows = source['candidates']
    if (result.get('candidate_pool_sha256') != source['candidate_sha256']
            or result.get('pool_manifest_sha256') != file_sha256(manifest_path)):
        raise ValueError('coarse result pool mismatch')
    if result['computed'] != len(rows) or result['physical_unique'] != len(rows):
        raise ValueError('coarse result incomplete')
    groups = {(s, f): [] for s in ('validation', 'test') for f in frequencies}
    seen_groups = set()
    for i, row in enumerate(rows):
        cell = result['candidate_results'].get(str(i))
        key = (row['split'], row['focus_frequency'])
        if (row['index'] != i or key not in groups or row['group'] in seen_groups or not cell
                or cell['status'] != 'computed' or lower_band > len(cell['lower'])
                or lower_band > len(cell['upper'])):
            raise ValueError('invalid frozen identity, group, or coarse record')
        seen_groups.add(row['group'])
        lo, hi = cell['lower'][lower_band - 1], cell['upper'][lower_band - 1]
        if not np.isfinite(lo) or not np.isfinite(hi):
            raise ValueError('nonfinite coarse edges')
        if lo < key[1] < hi:
            groups[key].append(i)
    output.mkdir(parents=True)
    reports = []
    with np.load(pool / 'candidates.npz') as z:
        for (split, frequency), hits in groups.items():
            selected = hits[:quota]
            folder = output / f'{split}_{frequency:.3f}'.replace('.', '_')
            if selected:
                folder.mkdir()
                entries = []
                for i, old in enumerate(selected):
                    row = rows[old]
                    mask = z['binary_mask'][old].astype(np.uint8)
                    if hash_raster_content(mask, material_kind='binary') != row['mask_key']:
                        raise ValueError('frozen candidate mask identity mismatch')
                    np.save(folder / f'candidate_{i:04d}.npy', mask, allow_pickle=False)
                    entries.append({**row, 'index': i, 'coarse_index': old,
                                    'mask_sha256': hashlib.sha256(mask.tobytes()).hexdigest()})
                (folder / 'manifest.json').write_text(json.dumps({'lower_band': lower_band,
                    'frequency': frequency, 'frozen_manifest_sha256': file_sha256(manifest_path),
                    'coarse_results_sha256': file_sha256(coarse), 'candidates': entries}, indent=2), encoding='utf8')
            reports.append({'split': split, 'frequency': frequency, 'coarse_hits': len(hits),
                            'selected': len(selected), 'pool_indices': selected})
    summary = {'frozen_manifest_sha256': file_sha256(manifest_path), 'coarse_results_sha256': file_sha256(coarse),
               'lower_band': lower_band, 'quota_per_group': quota, 'groups': reports}
    (output / 'manifest.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary


def prepare_stock_replay(inventory: Path, validation_pool: Path, output: Path, *, targets,
            per_target: int, seed: int, excluded_manifests: list[Path] | None = None,
            excluded_verified: Path | None = None, tolerance: float = 0.) -> dict:
    """Freeze distinct historical mothers, excluding the predictor validation pool."""
    import h5py

    if output.exists():
        raise FileExistsError(output)
    if not np.isfinite(tolerance) or tolerance < 0:
        raise ValueError("tolerance must be finite and nonnegative")
    if per_target < 1 or not targets or any(pair < 1 or not np.isfinite(frequency)
                                             for pair, frequency in targets):
        raise ValueError("positive per-target count and targets are required")
    validation = json.loads((validation_pool / "manifest.json").read_text(encoding="utf8"))
    if file_sha256(validation_pool / "pool.npz") != validation["pool_sha256"]:
        raise ValueError("validation pool identity mismatch")
    with np.load(validation_pool / "pool.npz") as data:
        validation_index = data["split"] == "validation"
        held_out = set(zip(data["source"][validation_index].astype(str),
                           data["source_row"][validation_index].astype(int)))
        validation_masks = data["binary_mask"][validation_index]
    rng = np.random.default_rng(seed)
    used, masks, signatures, selections = set(), [], {}, []
    for mask in validation_masks:
        signature = symmetry_signature(mask)
        signatures.setdefault(signature, []).append(len(masks))
        masks.append(mask)
    if excluded_verified is not None:
        with h5py.File(excluded_verified, 'r') as h:
            for group in h.values():
                mask = group['binary_mask'][:]
                signatures.setdefault(symmetry_signature(mask), []).append(len(masks))
                masks.append(mask)
    exclusions = []
    for path in excluded_manifests or []:
        prior = json.loads(path.read_text(encoding="utf8"))
        exclusions.append({"path": path.as_posix(), "sha256": file_sha256(path)})
        for row in prior['candidates']:
            if 'source' in row and 'source_row' in row:
                used.add((row['source'], int(row['source_row'])))
            mask_path = path.parent / f"candidate_{int(row['index']):04d}.npy"
            mask = np.load(mask_path, allow_pickle=False)
            if hashlib.sha256(np.ascontiguousarray(mask).tobytes()).hexdigest() != row['mask_sha256']:
                raise ValueError('excluded candidate identity mismatch')
            signatures.setdefault(symmetry_signature(mask), []).append(len(masks))
            masks.append(mask)
    with h5py.File(inventory, "r") as h:
        for pair, frequency in targets:
            candidates = []
            for source, group in h["sources"].items():
                if pair >= group["lower"].shape[1] + 1:
                    raise ValueError("target band is absent from inventory")
                lower, upper = group["lower"][:, pair - 1], group["upper"][:, pair - 1]
                margin = np.minimum(frequency - lower, upper - frequency)
                for index in np.flatnonzero((lower < upper) & (margin > -tolerance)):
                    source_row = int(group["source_row"][index])
                    if (source, source_row) not in held_out:
                        candidates.append((source, int(index), source_row))
            rng.shuffle(candidates)
            rows, selected_masks = [], []
            for source, index, source_row in candidates:
                if (source, source_row) in used:
                    continue
                group = h["sources"][source]
                mask = (group["material_grid"][index] >= .5).astype(np.uint8)
                signature = symmetry_signature(mask)
                if not mask.any() or mask.all() or any(periodic_d4_equivalent(mask, masks[j])
                                                        for j in signatures.get(signature, [])):
                    continue
                signatures.setdefault(signature, []).append(len(masks))
                masks.append(mask)
                used.add((source, source_row))
                rows.append({"index": len(rows), "sample_id": group["sample_id"].asstr()[index],
                             "source": source, "source_row": source_row, "split": "development",
                             "mask_key": hash_raster_content(mask, material_kind="binary"),
                             "mask_sha256": hashlib.sha256(mask.tobytes()).hexdigest()})
                selected_masks.append(mask)
                if len(rows) == per_target:
                    break
            if len(rows) != per_target:
                raise ValueError(f"insufficient distinct masks for B{pair} / {frequency}")
            selections.append((pair, frequency, rows, selected_masks))
    output.mkdir(parents=True)
    summary = {"inventory_sha256": file_sha256(inventory), "validation_pool_sha256": validation["pool_sha256"],
               "seed": seed, "frequency_tolerance": tolerance, "excluded_manifests": exclusions,
               "excluded_verified_sha256": file_sha256(excluded_verified) if excluded_verified else None,
               "groups": []}
    for pair, frequency, rows, selected_masks in selections:
        name = f"b{pair}_{frequency:.3f}".replace(".", "_")
        folder = output / name
        folder.mkdir()
        for i, mask in enumerate(selected_masks):
            np.save(folder / f"candidate_{i:04d}.npy", mask, allow_pickle=False)
        manifest = {"lower_band": pair, "frequency": frequency, "candidates": rows,
                    "inventory_sha256": summary["inventory_sha256"]}
        (folder / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
        summary["groups"].append({"directory": name, "lower_band": pair, "frequency": frequency,
                                  "count": len(rows), "manifest_sha256": file_sha256(folder / "manifest.json")})
    (output / "manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
    return summary


def stock_main():
    import argparse

    parser = argparse.ArgumentParser(description='Select archived positive-gap masks for a traceable development replay.')
    parser.add_argument('--inventory', type=Path, required=True)
    parser.add_argument('--validation-pool', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--target', action='append', required=True, help='one-based pair:frequency')
    parser.add_argument('--per-target', type=int, required=True)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--exclude-manifest', type=Path, action='append', default=[])
    parser.add_argument('--exclude-verified', type=Path)
    parser.add_argument('--tolerance', type=float, default=0.)
    args = parser.parse_args()
    targets = [(int(item.split(':')[0]), float(item.split(':')[1])) for item in args.target]
    result = prepare_stock_replay(args.inventory, args.validation_pool, args.output, targets=targets,
                     per_target=args.per_target, seed=args.seed, excluded_manifests=args.exclude_manifest,
                     excluded_verified=args.exclude_verified, tolerance=args.tolerance)
    print(json.dumps({'groups': result['groups']}))
