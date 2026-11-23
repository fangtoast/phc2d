"""Sample supervised frequency conditions from measured positive band gaps.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import numpy as np


def sample_positive_gap_targets(bands, sample_ids, *, lower_band, bin_edges,
                                samples_per_bin, seed, interior_fraction=.1):
    """Draw conditions strictly inside sampled-BZ gaps in the supplied split only.

    Returns rows with source indices and conditions. Empty bins are reported; no
    interpolation between structures or negative examples is presented as truth.
    """
    w = np.asarray(bands)
    ids = np.asarray(sample_ids)
    edges = np.asarray(bin_edges, dtype=float)
    if w.ndim != 3 or len(ids) != len(w) or not 1 <= lower_band < w.shape[2]:
        raise ValueError('invalid bands, ids, or one-based lower band')
    if not np.isfinite(w).all() or np.any(np.diff(w, axis=2) < -1e-6):
        raise ValueError('bands must be finite and frequency sorted')
    if len(edges) < 2 or not np.all(np.diff(edges) > 0) or samples_per_bin < 1:
        raise ValueError('invalid frequency bins or sample count')
    if not 0 <= interior_fraction < .5:
        raise ValueError('interior_fraction must be in [0, .5)')
    lo = w[:, :, lower_band-1].max(axis=1).astype(float)
    hi = w[:, :, lower_band].min(axis=1).astype(float)
    width = hi-lo
    low = lo + interior_fraction*width
    high = hi - interior_fraction*width
    rng = np.random.default_rng(seed)
    rows, empty = [], []
    for j, (a,b) in enumerate(zip(edges[:-1], edges[1:])):
        valid = np.flatnonzero((width > 0) & (np.maximum(low,a) < np.minimum(high,b)))
        if not len(valid):
            empty.append(j)
            continue
        for index in rng.choice(valid, size=samples_per_bin, replace=True):
            left, right = max(low[index], a), min(high[index], b)
            rows.append({'source_index': int(index), 'sample_id': str(ids[index]),
                         'lower_band': lower_band, 'target_frequency': float(rng.uniform(left,right)),
                         'lower_edge':float(lo[index]), 'upper_edge':float(hi[index]),
                         'frequency_bin':j})
    return rows, empty


def export_training_targets(dataset, output, *, bin_edges, samples_per_bin, seed,
                            lower_band, fixed_frequency, interior_fraction=.1):
    """Export a reproducible train-only condition manifest from HDF5 labels."""
    import hashlib
    import json
    from pathlib import Path
    import h5py

    dataset, output = Path(dataset), Path(output)
    if output.exists():
        raise FileExistsError(output)
    digest = hashlib.sha256()
    with dataset.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            digest.update(block)
    with h5py.File(dataset, 'r') as f:
        indices = np.sort(f['idx_train'][:])
        bands = f['Wh'][indices]
        ids = f['sample_id'][indices].astype(str)
        families = f['family_id'][indices].astype(str)
    lo = bands[:, :, lower_band-1].max(axis=1)
    hi = bands[:, :, lower_band].min(axis=1)
    fixed = (lo < fixed_frequency) & (fixed_frequency < hi)
    rows, empty = sample_positive_gap_targets(bands, ids, lower_band=lower_band,
        bin_edges=bin_edges, samples_per_bin=samples_per_bin, seed=seed,
        interior_fraction=interior_fraction)
    for row in rows:
        local = row['source_index']
        row['source_index'] = int(indices[local])
        row['family_id'] = str(families[local])
    data = dict(schema='inv_gen_training_targets_v1', source=str(dataset),
        source_sha256=digest.hexdigest(), split='idx_train', seed=seed,
        lower_band=lower_band, bin_edges=list(bin_edges), samples_per_bin=samples_per_bin,
        fixed_frequency=fixed_frequency, interior_fraction=interior_fraction, fixed_eligible_indices=indices[fixed].tolist(),
        empty_bins=empty, records=rows)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x', encoding='utf-8') as f:
        json.dump(data, f, indent=2)


def main():
    import argparse
    from pathlib import Path
    import yaml
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', type=Path)
    parser.add_argument('--dataset', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--bins', type=float, nargs='+')
    parser.add_argument('--samples-per-bin', type=int)
    parser.add_argument('--seed', type=int)
    parser.add_argument('--lower-band', type=int)
    parser.add_argument('--fixed-frequency', type=float)
    args = parser.parse_args()
    cfg = yaml.safe_load(args.config.read_text(encoding='utf-8')) if args.config else {}
    dataset = args.dataset or cfg.get('source_dataset')
    bins = args.bins or cfg.get('frequency_bin_edges')
    count = args.samples_per_bin if args.samples_per_bin is not None else cfg.get('samples_per_nonempty_bin', 100)
    seed = args.seed if args.seed is not None else cfg.get('seed', 0)
    lower = args.lower_band if args.lower_band is not None else cfg.get('lower_band')
    fixed = args.fixed_frequency if args.fixed_frequency is not None else cfg.get('fixed_frequency')
    if dataset is None or bins is None or lower is None or fixed is None:
        parser.error('dataset, bins, lower-band, and fixed-frequency are required via config or arguments')
    if cfg.get('source_split', 'idx_train') != 'idx_train':
        parser.error('only idx_train may be exported as training targets')
    export_training_targets(dataset, args.output, bin_edges=bins,
        samples_per_bin=count, seed=seed, lower_band=lower, fixed_frequency=fixed,
        interior_fraction=cfg.get('interior_fraction', .1))

if __name__ == '__main__':
    main()
