"""Geometry diagnostics for unfiltered periodic generative candidates.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.periodic_geometry import (periodic_component_sizes, periodic_d4_equivalent, periodic_d4_matches,
                                          periodic_d4_reference_index, periodic_winding_rank, symmetry_signature)
from phc2d.inverse.generative.spectral_laws import compute_spectral_features_numpy


def band_geometry_features(mask: np.ndarray) -> dict[str, float]:
    """Periodic square-cell descriptors. One denotes dielectric, zero denotes air."""
    a = np.asarray(mask)
    if (a.ndim != 2 or a.shape[0] != a.shape[1] or a.shape[0] < 5
            or not np.isin(a, (0, 1)).all()):
        raise ValueError("expected square binary mask resolving second harmonics")
    f = np.abs(np.fft.fft2(a)) / a.size
    components = periodic_component_sizes(a == 0)
    return {
        "air": float(np.mean(a == 0)),
        "void_components": len(components),
        "largest_void_share": max(components, default=0) / max(1, sum(components)),
        "boundary": sum(np.count_nonzero(a != np.roll(a, 1, j)) for j in (0, 1)) / a.shape[0],
        "s10": float((f[1, 0] + f[0, 1]) / 2),
        "s11": float((f[1, 1] + f[1, -1]) / 2),
        "s20": float((f[2, 0] + f[0, 2]) / 2),
        "anisotropy": float(abs(f[1, 0] - f[0, 1])),
    }


def extract_full_physlaw_features(mask: np.ndarray, *, damping: float = 1e-5) -> dict[str, float]:
    """Extract all five PhysLaw-Diff descriptor families for one periodic cell.

    Families:
      1. Material distribution (``air``, ``air_sq``)
      2. D4-symmetric Fourier shell amplitudes (``s10..s30``, ``aniso10``)
      3. Three-wave bispectrum raw real parts & damped normalized phases
      4. Periodic topology (``winding_rank_mat``, ``winding_rank_air``,
         ``winding_rank_diff``, component counts, largest void share)
      5. Geometric morphology (perimeter, equivalent hole radii, minimum
         periodic neck widths via Euclidean distance transform)
    """
    from scipy.ndimage import distance_transform_edt

    a = np.asarray(mask)
    if (a.ndim != 2 or a.shape[0] != a.shape[1] or a.shape[0] < 7
            or not np.isin(a, (0, 1)).all()):
        raise ValueError("expected square binary mask with side >= 7")
    binary = a.astype(np.uint8, copy=False)
    spectral = compute_spectral_features_numpy(binary, damping=damping)
    out = {k: float(v) for k, v in spectral.items()}

    void_sizes = periodic_component_sizes(binary == 0)
    mat_sizes = periodic_component_sizes(binary == 1)
    rank_mat = int(periodic_winding_rank(binary == 1))
    rank_air = int(periodic_winding_rank(binary == 0))
    out.update({
        "winding_rank_mat": float(rank_mat),
        "winding_rank_air": float(rank_air),
        "winding_rank_diff": float(rank_mat - rank_air),
        "void_components": float(len(void_sizes)),
        "mat_components": float(len(mat_sizes)),
        "largest_void_share": float(max(void_sizes, default=0) / max(1, sum(void_sizes))),
    })

    # Morphology features normalized by cell side so descriptors remain resolution-comparable.
    side = binary.shape[0]
    boundary = sum(np.count_nonzero(binary != np.roll(binary, 1, j)) for j in (0, 1)) / side
    radii = [float(np.sqrt(area / np.pi) / side) for area in void_sizes]
    tiled = np.tile(binary.astype(bool), (3, 3))
    if np.any(binary == 1) and np.any(binary == 0):
        dist_mat = distance_transform_edt(tiled, sampling=1.0 / side)[side:2 * side, side:2 * side]
        dist_air = distance_transform_edt(~tiled, sampling=1.0 / side)[side:2 * side, side:2 * side]
        mat_radius_max = float(dist_mat.max())
        air_radius_max = float(dist_air.max())
        mat_radius_mean = float(dist_mat[binary == 1].mean())
        air_radius_mean = float(dist_air[binary == 0].mean())
    else:
        mat_radius_max = air_radius_max = mat_radius_mean = air_radius_mean = 0.0
    out.update({
        "perimeter": float(boundary),
        "hole_radius_mean": float(np.mean(radii)) if radii else 0.0,
        "hole_radius_std": float(np.std(radii)) if radii else 0.0,
        "mat_radius_max": mat_radius_max,
        "air_radius_max": air_radius_max,
        "mat_radius_mean": mat_radius_mean,
        "air_radius_mean": air_radius_mean,
    })
    return out


def pixel_differences(left: np.ndarray, right: np.ndarray) -> dict[str, float]:
    """Compare binary masks in original coordinates and under torus translations."""
    a, b = np.asarray(left), np.asarray(right)
    if a.ndim != 2 or not a.size or a.shape != b.shape or not np.isin(a, (0, 1)).all() or not np.isin(b, (0, 1)).all():
        raise ValueError('expected matching binary grids')
    overlap = np.fft.ifft2(np.fft.fft2(a) * np.conj(np.fft.fft2(b))).real.max()
    aligned = (int(a.sum()) + int(b.sum()) - 2 * round(float(overlap))) / a.size
    return {'raw': float(np.mean(a != b)), 'periodic_translation_aligned': float(aligned)}


def patch_jumps(mask: np.ndarray, patch_size: int) -> dict[str, float]:
    """Measure edge jumps in the original coordinates, including the periodic seam."""
    array = np.asarray(mask)
    if array.ndim != 2 or not array.size or not np.isin(array, (0, 1)).all() or patch_size < 2 or any(s % patch_size for s in array.shape):
        raise ValueError('expected a binary grid divisible by patch size')
    jumps = [array != np.roll(array, 1, axis=axis) for axis in (0, 1)]
    boundary = [np.broadcast_to((np.arange(array.shape[0]) % patch_size == 0)[:, None], array.shape),
                np.broadcast_to((np.arange(array.shape[1]) % patch_size == 0)[None, :], array.shape)]
    outer = sum(int(j[b].sum()) for j, b in zip(jumps, boundary))
    inner = sum(int(j[~b].sum()) for j, b in zip(jumps, boundary))
    outer_count = sum(int(b.sum()) for b in boundary)
    total = 2 * array.size
    return {'boundary_jump_rate': outer / outer_count, 'interior_jump_rate': inner / (total - outer_count)}


def patch_batch_diagnostics(masks: np.ndarray, patch_size: int) -> dict:
    """Weight shapes equally while retaining every original patch-boundary position."""
    array = np.asarray(masks)
    if array.ndim != 3 or not len(array) or array.shape[1] != array.shape[2] or not np.isin(array, (0, 1)).all():
        raise ValueError('expected nonempty square binary masks')
    groups: list[list[int]] = []
    signature_groups: dict[bytes, list[int]] = {}
    rows = []
    for index, mask in enumerate(array):
        signature = symmetry_signature(mask)
        group = next((g for g in signature_groups.get(signature, [])
                      if periodic_d4_equivalent(mask, array[groups[g][0]])), None)
        if group is None:
            group = len(groups)
            groups.append([])
            signature_groups.setdefault(signature, []).append(group)
        groups[group].append(index)
        rows.append({**patch_jumps(mask, patch_size), 'shape_group': group})
    weighted = {}
    for metric in ('boundary_jump_rate', 'interior_jump_rate'):
        weighted[metric] = float(np.mean([np.mean([rows[i][metric] for i in group]) for group in groups]))
    return {'occurrences': len(rows), 'unique_shapes': len(groups), 'shape_weighted': weighted, 'rows': rows}


def _labels(mask: np.ndarray) -> np.ndarray:
    """Label 4-connected material components on a torus."""
    rows, cols = mask.shape
    labels = np.zeros(mask.shape, dtype=np.int32)
    index = 0
    for row, col in zip(*np.nonzero(mask)):
        if labels[row, col]:
            continue
        index += 1
        labels[row, col] = index
        stack = [(int(row), int(col))]
        while stack:
            r, c = stack.pop()
            for nr, nc in (((r + 1) % rows, c), ((r - 1) % rows, c), (r, (c + 1) % cols), (r, (c - 1) % cols)):
                if mask[nr, nc] and not labels[nr, nc]:
                    labels[nr, nc] = index
                    stack.append((nr, nc))
    return labels


def threshold_connectivity(probability: np.ndarray) -> dict:
    """Count threshold-sensitive toroidal components and surviving splits."""
    values = np.asarray(probability)
    if values.ndim != 2 or not values.size or not np.isfinite(values).all() or (values < 0).any() or (values > 1).any():
        raise ValueError('expected finite probability grid in [0, 1]')
    low, high = values > .45, values > .55
    low_labels, high_labels = _labels(low), _labels(high)
    split_ids = [i for i in range(1, int(low_labels.max()) + 1)
                 if len(set(high_labels[low_labels == i]) - {0}) > 1]
    void_large, void_small = _labels(~high), _labels(~low)
    void_split = sum(len(set(void_small[void_large == i]) - {0}) > 1
                     for i in range(1, int(void_large.max()) + 1))
    return {'uncertain_pixel_fraction': float(np.mean((values >= .45) & (values <= .55))),
            'material_component_sizes': {str(t): list(periodic_component_sizes(values > t)) for t in (.45, .5, .55)},
            'void_component_sizes': {str(t): list(periodic_component_sizes(values <= t)) for t in (.45, .5, .55)},
            'components_split_at_high_threshold': len(split_ids),
            'removed_pixels_in_split_components': int(np.isin(low_labels, split_ids)[low & ~high].sum()),
            'void_components_split_at_low_threshold': int(void_split)}


def _novel_unique_masks(candidates: np.ndarray, development: np.ndarray, *, max_fraction: float = .01,
                        reference_index: tuple[np.ndarray, np.ndarray] | None = None) -> dict:
    """Audit a target's confirmed hits for periodic-D4 uniqueness and novelty."""
    masks, references = np.asarray(candidates), np.asarray(development)
    if (masks.ndim != 3 or references.ndim != 3 or not len(masks) or not len(references)
            or masks.shape[1:] != references.shape[1:] or masks.shape[1] != masks.shape[2]
            or not np.isin(masks, (0, 1)).all() or not np.isin(references, (0, 1)).all()
            or not 0 <= max_fraction <= 1):
        raise ValueError('expected nonempty matching binary square grids and a valid threshold')
    counts, transformed = reference_index if reference_index is not None else periodic_d4_reference_index(references)
    if len(counts) != len(references) or len(transformed) != len(references):
        raise ValueError('reference index does not match development masks')
    candidate_counts, candidate_transformed = periodic_d4_reference_index(masks)
    max_pixels = int(np.floor(max_fraction * masks.shape[1] * masks.shape[2]))
    rows = []
    for index, mask in enumerate(masks):
        near_development = bool(periodic_d4_matches(mask, counts, transformed, max_pixels=max_pixels))
        duplicates = periodic_d4_matches(mask, candidate_counts, candidate_transformed,
                                         max_pixels=0, exclude_index=index)
        prior = min((r['reference_index'] for r in duplicates if r['reference_index'] < index), default=None)
        rows.append({'index': index, 'near_development': near_development, 'duplicate_of': prior,
                     'novel_unique': not near_development and prior is None})
    return {'max_pixels': max_pixels, 'rows': rows, 'novel_unique_count': sum(row['novel_unique'] for row in rows)}


def novel_unique_masks(candidates: np.ndarray, development: np.ndarray, *, max_fraction: float = .01) -> dict:
    """Audit confirmed hits for periodic-D4 uniqueness and development novelty."""
    return _novel_unique_masks(candidates, development, max_fraction=max_fraction)


def novelty_by_target(summary: dict, masks: np.ndarray, development: np.ndarray, *, max_fraction: float = .01,
                      workers: int = 1) -> list[dict]:
    """Count novel confirmed masks by model, training seed, band and target."""
    groups: dict[tuple, list[int]] = {}
    for row in summary['occurrences']:
        source, target = row['source_condition'], row['target']
        if source['lower_band'] != target['lower_band']:
            continue
        if row['frequency_condition'] and source['frequency'] != target['frequency']:
            continue
        key = (row['model_name'], row['training_seed'], row['frequency_condition'], target['lower_band'], target['frequency'])
        groups.setdefault(key, [])
        if row['status'] == 'confirmed_hit':
            groups[key].append(row['pool_index'])
    if workers < 1:
        raise ValueError('novelty workers must be positive')
    reference_index = periodic_d4_reference_index(development)
    def evaluate(item):
        (model, seed, frequency_condition, band, frequency), hits = item
        indices = sorted(set(hits))
        if any(index < 0 or index >= len(masks) for index in indices):
            raise ValueError('confirmed pool index is out of range')
        novel = (_novel_unique_masks(masks[indices], development, max_fraction=max_fraction,
                                     reference_index=reference_index)['novel_unique_count'] if indices else 0)
        return {'model_name': model, 'training_seed': seed, 'frequency_condition': frequency_condition,
                'lower_band': band, 'frequency': frequency,
                'confirmed_occurrences': len(hits), 'confirmed_exact_masks': len(indices),
                'novel_unique_confirmed_masks': novel}
    with ThreadPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(evaluate, sorted(groups.items(), key=lambda x: str(x[0]))))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('patch', 'threshold', 'pair', 'novelty'), required=True)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--peer', type=Path)
    parser.add_argument('--source-manifest', type=Path)
    parser.add_argument('--peer-manifest', type=Path)
    parser.add_argument('--patch-size', type=int)
    parser.add_argument('--summary', type=Path)
    parser.add_argument('--pool-manifest', type=Path)
    parser.add_argument('--data', type=Path)
    parser.add_argument('--dataset-manifest-sha256')
    parser.add_argument('--geometry-sha256')
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    with np.load(args.source, allow_pickle=False) as source:
        if args.mode == 'patch':
            if args.patch_size is None:
                parser.error('patch mode requires --patch-size')
            result = patch_batch_diagnostics(source['binary_mask'], args.patch_size)
        elif args.mode == 'threshold':
            result = {'rows': [threshold_connectivity(raw) for raw in source['raw']]}
        elif args.mode == 'novelty':
            if not all((args.summary, args.pool_manifest, args.data, args.dataset_manifest_sha256, args.geometry_sha256)):
                parser.error('novelty mode requires summary, pool manifest, data and both dataset hashes')
            from phc2d.inverse.generative.verified_diffusion import load_geometry
            summary = json.loads(args.summary.read_text(encoding='utf8'))
            meta = json.loads(args.pool_manifest.read_text(encoding='utf8'))
            if (summary['pool_manifest_sha256'] != file_sha256(args.pool_manifest)
                    or meta['candidate_sha256'] != file_sha256(args.source)
                    or file_sha256(args.data / 'geometry.npz') != args.geometry_sha256):
                raise ValueError('novelty input identity mismatch')
            development, records = load_geometry(args.data, source_manifest_sha256=args.dataset_manifest_sha256)
            development = development[np.array([row['split'] == 'development' for row in records])]
            result = {'groups': novelty_by_target(summary, source['binary_mask'], development, workers=args.workers),
                      'summary_sha256': file_sha256(args.summary), 'geometry_sha256': args.geometry_sha256}
        else:
            if args.peer is None or args.source_manifest is None or args.peer_manifest is None:
                parser.error('pair mode requires --peer and both sampling manifests')
            manifests = [json.loads(p.read_text(encoding='utf8')) for p in (args.source_manifest, args.peer_manifest)]
            if (manifests[0].get('noise_ids') is None or manifests[0]['noise_ids'] != manifests[1].get('noise_ids')
                    or manifests[0]['seed'] != manifests[1]['seed']
                    or manifests[0].get('batch_size') != manifests[1].get('batch_size')
                    or manifests[0].get('training_seed') != manifests[1].get('training_seed')):
                raise ValueError('paired sampling identities do not match')
            for path, manifest in zip((args.source, args.peer), manifests):
                matches = [entry for entry in manifest['conditions'] if entry['file'] == path.name]
                if len(matches) != 1 or matches[0]['sha256'] != file_sha256(path):
                    raise ValueError('paired sample hash mismatch')
            with np.load(args.peer, allow_pickle=False) as peer:
                a, b = source['binary_mask'], peer['binary_mask']
                if a.shape != b.shape or a.ndim != 3:
                    raise ValueError('paired batches must have matching shapes')
                result = {'rows': [pixel_differences(x, y) for x, y in zip(a, b)],
                          'peer_sha256': file_sha256(args.peer)}
    result['source_sha256'] = file_sha256(args.source)
    args.output.write_text(json.dumps(result, indent=2), encoding='utf8')


if __name__ == '__main__':
    main()
