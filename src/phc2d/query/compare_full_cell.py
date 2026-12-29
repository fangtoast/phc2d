"""Evaluate frozen fixed-grid, physical-k, and Bloch models on MPB references."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import yaml

from phc2d.query.comparison import adaptive_band_edges, gap_counts, PeriodicInterpolator

METHODS = ('fixed_bilinear', 'fixed_cubic', 'continuous_query', 'f_eigen',
           'mpb_coarse_bilinear', 'mpb_coarse_cubic')


def _sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def evaluate(data_path, roster_path, reference_path, fixed_dir, query_file, eigen_dir, output):
    import h5py
    import torch
    from phc2d.forward.checkpoints import full_cell_target_normalizer, load_full_cell_checkpoint
    from phc2d.models.query.fourier import build_fno2d_query
    from phc2d.models.registry import build_model

    output = Path(output)
    if output.exists():
        raise FileExistsError('refusing to overwrite comparison')
    if not torch.cuda.is_available():
        raise RuntimeError('CUDA required for paired timing')
    torch.set_num_threads(4)
    torch.backends.cuda.matmul.allow_tf32 = False
    device = torch.device('cuda')
    roster = json.loads(Path(roster_path).read_text(encoding='utf8'))
    reference_path = Path(reference_path)
    manifest = json.loads((reference_path / 'manifest.json').read_text(encoding='utf8'))
    if manifest['roster_sha256'] != _sha(roster_path):
        raise ValueError('independent roster differs from frozen reference')
    references = {int(r['cell']): r for r in json.loads((reference_path / 'results.json').read_text())}
    reference_resolution = int(manifest['config']['resolutions'][-1])
    if set(references) != {int(r['cell']) for r in roster['rows']}:
        raise ValueError('incomplete independent MPB references')
    kgrid = np.asarray(roster['k_points'], dtype=float)
    steps = np.diff(np.unique(kgrid[:, 0]))
    if not len(steps) or not np.allclose(steps, steps[0]):
        raise ValueError('invalid regular coarse grid')
    fixed_dir, eigen_dir = Path(fixed_dir), Path(eigen_dir)
    fixed_cfg, eigen_cfg = (yaml.safe_load((p / 'config.resolved.yaml').read_text()) for p in (fixed_dir, eigen_dir))
    data_hash = _sha(data_path)
    if data_hash != fixed_cfg['dataset']['expected_dataset_sha256'] or data_hash != eigen_cfg['dataset']['expected_dataset_sha256']:
        raise ValueError('dataset does not match both frozen models')
    with h5py.File(data_path, 'r') as f:
        if not np.allclose(f['k_points'][:], kgrid, atol=1e-9):
            raise ValueError('dataset k-grid differs from reference')
        images = {int(row['cell']): np.asarray(f[fixed_cfg['dataset']['grid_field']][row['cell']], dtype=np.float32)
                  for row in roster['rows']}
    fixed_payload = load_full_cell_checkpoint(fixed_dir / 'model.pt', device='cpu', torch=torch)
    shape = tuple(fixed_payload['output_shape'])
    fixed = build_model(fixed_cfg['model']['name'], input_shape=images[next(iter(images))].shape,
                        output_shape=shape, k_points=kgrid, **fixed_cfg['model']['params'])
    fixed.load_state_dict(fixed_payload['state_dict'], strict=True)
    fixed = fixed.eval().to(device)
    mean, std = full_cell_target_normalizer(fixed_payload)
    mean, std = torch.as_tensor(mean, device=device), torch.as_tensor(std, device=device)
    eigen_payload = load_full_cell_checkpoint(eigen_dir / 'model.pt', device='cpu', torch=torch)
    eigen = build_model(eigen_cfg['model']['name'], input_shape=images[next(iter(images))].shape,
                        output_shape=shape, k_points=kgrid, **eigen_cfg['model']['params'])
    eigen.load_state_dict(eigen_payload['state_dict'], strict=True)
    eigen = eigen.eval().to(device)
    qp = torch.load(query_file, map_location='cpu', weights_only=False)
    query = build_fno2d_query(**qp['model_args'])
    query.load_state_dict(qp['state_dict'], strict=True)
    query = query.eval().to(device)
    qm = torch.as_tensor(qp['target_mean'], device=device)
    qs = torch.as_tensor(qp['target_std'], device=device)

    def predictors(image):
        x = torch.as_tensor(image[None], device=device)
        def fixed_grid():
            return (fixed(x) * std + mean)[0].cpu().numpy()
        def direct(q):
            out = []
            for part in np.array_split(q, max(1, int(np.ceil(len(q) / 32)))):
                kt = torch.as_tensor(part, device=device, dtype=torch.float32)
                out.append((query(x.expand(len(kt), -1, -1), kt) * qs + qm).cpu().numpy())
            return np.concatenate(out)
        def physical(q):
            out = []
            for part in np.array_split(q, max(1, int(np.ceil(len(q) / 32)))):
                kt = torch.as_tensor(part, device=device, dtype=torch.float64)
                out.append(eigen.dispersion(x, k_points=kt)[0].cpu().numpy())
            return np.concatenate(out)
        return fixed_grid, direct, physical

    output.mkdir(parents=True)
    rows = []
    with torch.no_grad():
        # Shared warm-up, excluded from every measured per-structure search.
        fixed_grid, direct, physical = predictors(next(iter(images.values())))
        fixed_grid(); direct(kgrid[:2]); physical(kgrid[:2]); torch.cuda.synchronize()
        for entry in roster['rows']:
            cell = int(entry['cell'])
            ref = references[cell]
            band = int(ref['band'])
            with np.load(reference_path / str(cell) / f'{cell}_{reference_resolution}.npz') as r:
                reference_k, truth = r['k'], r['w']
            lo_idx, hi_idx = truth[:, band - 1].argmax(), truth[:, band].argmin()
            true_lower, true_upper = float(truth[lo_idx, band - 1]), float(truth[hi_idx, band])
            fixed_grid, direct, physical = predictors(images[cell])
            for name in METHODS:
                torch.cuda.synchronize(); started = time.perf_counter()
                if name.startswith('fixed_'):
                    grid_values = fixed_grid()
                    predict = PeriodicInterpolator(kgrid, grid_values, kind='bilinear' if name.endswith('bilinear') else 'cubic')
                elif name.startswith('mpb_coarse_'):
                    grid_values = np.asarray(entry['coarse_bands'])
                    predict = PeriodicInterpolator(kgrid, grid_values, kind='bilinear' if name.endswith('bilinear') else 'cubic')
                else:
                    predict = direct if name == 'continuous_query' else physical
                found = adaptive_band_edges(predict, kgrid, band, initial_step=float(steps[0]), levels=4)
                torch.cuda.synchronize(); elapsed = time.perf_counter() - started
                ref_pred = predict(reference_k)
                coarse_pred = predict(kgrid)
                coarse_truth = np.asarray(entry['coarse_bands'])
                coarse_mre = float(np.mean(np.abs(coarse_pred[:, 1:] - coarse_truth[:, 1:]) /
                                           np.maximum(np.abs(coarse_truth[:, 1:]), 1e-8)) * 100)
                n = truth.shape[1]
                mre = float(np.mean(np.abs(ref_pred[:, 1:n] - truth[:, 1:]) / np.maximum(np.abs(truth[:, 1:]), 1e-8)) * 100)
                rows.append({'cell': cell, 'method': name, 'band': band, 'category': ref['category'],
                    'reference_gap': true_upper - true_lower, 'reference_u': ref['u'],
                    'coarse_grid_b2_plus_mre_pct': coarse_mre, 'same_k_mre_pct': mre,
                    'same_k_last_band': n, 'lower_error': found['lower'] - true_lower,
                    'upper_error': found['upper'] - true_upper, 'gap_error': found['gap'] - (true_upper - true_lower),
                    'search_seconds': elapsed, **found})
            (output / 'partial.json').write_text(json.dumps(rows, indent=2), encoding='utf8')
    summary = {}
    for name in METHODS:
        items = [r for r in rows if r['method'] == name]
        narrow = [r for r in items if r['category'] != 'A' or 0 < r['reference_gap'] <= .005]
        summary[name] = {'n': len(items), 'same_k_mre_pct': float(np.mean([r['same_k_mre_pct'] for r in items])),
            'coarse_grid_b2_plus_mre_pct': float(np.mean([r['coarse_grid_b2_plus_mre_pct'] for r in items])),
            'mean_abs_lower_error': float(np.mean([abs(r['lower_error']) for r in items])),
            'mean_abs_upper_error': float(np.mean([abs(r['upper_error']) for r in items])),
            'mean_abs_gap_error': float(np.mean([abs(r['gap_error']) for r in items])),
            'median_search_seconds': float(np.median([r['search_seconds'] for r in items])),
            'narrow_and_closed': gap_counts([r['category'] for r in narrow], [r['gap'] for r in narrow])}
    result = {'status': 'single_seed_pilot', 'gpu': torch.cuda.get_device_name(),
        'timing_scope': 'one structure on GPU; input already transferred; includes adaptive search and output transfer',
        'reference_scope': 'r128 MPB reference-point MRE covers B2 through each case target upper band; '
                           'coarse-grid MRE covers B2-B10 on r64 labels; reference-point scores are diagnostic',
        'mpb_coarse_timing': 'interpolation only; excludes the cost of computing MPB coarse data',
        'roster_sha256': _sha(roster_path), 'dataset_sha256': data_hash, 'fixed_checkpoint_sha256': _sha(fixed_dir / 'model.pt'),
        'query_checkpoint_sha256': _sha(query_file), 'eigen_checkpoint_sha256': _sha(eigen_dir / 'model.pt'),
        'summary': summary}
    (output / 'rows.json').write_text(json.dumps(rows, indent=2), encoding='utf8')
    (output / 'results.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    parser = argparse.ArgumentParser()
    for name in ('data', 'roster', 'reference', 'fixed', 'query', 'eigen', 'output'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.data, args.roster, args.reference, args.fixed, args.query, args.eigen, args.output)))


if __name__ == '__main__':
    main()
