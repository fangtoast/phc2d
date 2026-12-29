"""Compare frozen hybrid eigenmodels with same-wavevector MPB references."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import yaml


def _sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def wavevector_metrics(reference, model, model_velocity, step, threshold=1e-4):
    """Compute edge, equivalent-boundary and nondegenerate slope diagnostics."""
    truth = np.asarray(reference, dtype=np.float64)
    pred = np.asarray(model, dtype=np.float64)
    velocity = np.asarray(model_velocity, dtype=np.float64)
    if truth.shape[0] not in (9, 14) or truth.shape[1:] != (11,) or pred.shape != (len(truth), 10) or velocity.shape != (len(truth), 10, 2):
        raise ValueError('unexpected reference or model dimensions')
    slope = np.stack(((truth[6] - truth[5]) / (2 * step), (truth[8] - truth[7]) / (2 * step)), axis=-1)
    stencil = truth[[4, 5, 6, 7, 8] + ([10, 11, 12, 13] if len(truth) == 14 else [])]
    spacing = np.diff(stencil, axis=-1) / np.maximum(np.maximum(np.abs(stencil[:, 1:]), np.abs(stencil[:, :-1])), 1e-12)
    eligible = np.zeros(10, dtype=bool)
    eligible[1:10] = ((spacing[:, :9] > threshold) & (spacing[:, 1:10] > threshold)).all(axis=0)
    eligible &= np.isfinite(velocity[4]).all(axis=-1)
    norm_truth = np.linalg.norm(slope[:10], axis=-1)
    norm_pred = np.linalg.norm(velocity[4], axis=-1)
    eligible &= (norm_truth > 1e-8) & (norm_pred > 1e-8)
    half_discrepancy = None
    time_reversal = None
    if len(truth) == 14:
        half_slope = np.stack(((truth[11] - truth[10]) / step, (truth[13] - truth[12]) / step), axis=-1)
        delta = np.linalg.norm(slope[:10] - half_slope[:10], axis=-1)
        half_discrepancy = delta.tolist()
        eligible &= delta <= np.maximum(1e-3, 0.05 * np.linalg.norm(half_slope[:10], axis=-1))
        odd_mask = np.isfinite(velocity[4]).all(axis=-1) & np.isfinite(velocity[9]).all(axis=-1)
        odd_errors = np.linalg.norm(velocity[4][odd_mask] + velocity[9][odd_mask], axis=-1)
        time_reversal = {'frequency_max_abs_diff': float(np.max(np.abs(pred[4] - pred[9]))),
                         'slope_odd_max_abs_diff': float(np.max(odd_errors)) if len(odd_errors) else None,
                         'mpb_frequency_max_abs_diff': float(np.max(np.abs(truth[4] - truth[9])))}
    cosine = np.sum(slope[:10][eligible] * velocity[4][eligible], axis=-1) / (norm_truth[eligible] * norm_pred[eligible])
    return {'edge_errors': (pred[:2] - truth[:2, :10]).tolist(),
            'boundary_max_abs_diff': float(np.max(np.abs(pred[2] - pred[3]))),
            'mpb_boundary_max_abs_diff': float(np.max(np.abs(truth[2] - truth[3]))),
            'interior_mpb_slopes': slope[:10].tolist(),
            'interior_model_slopes': np.where(np.isfinite(velocity[4]), velocity[4], None).tolist(),
            'direction_cosines': cosine.tolist(), 'eligible_bands': (np.flatnonzero(eligible) + 1).tolist(),
            'half_step_slope_difference': half_discrepancy, 'time_reversal': time_reversal}


def run(data_path: Path, references: Path, model_dirs: list[Path], output: Path,
        cutoffs: tuple[int, ...] = (32,)):
    import h5py
    import torch
    from phc2d.forward.checkpoints import load_full_cell_checkpoint
    from phc2d.models.registry import build_model

    if output.exists():
        raise FileExistsError(output)
    if not torch.cuda.is_available():
        raise RuntimeError('CUDA required')
    torch.set_num_threads(4)
    torch.backends.cuda.matmul.allow_tf32 = False
    digest = _sha256(data_path)
    if digest != '7d2c6bef128c7ee61e0c5ca0eb9561b95992ccf8e53f325274c4889752ea86b6':
        raise ValueError('dataset identity mismatch')
    rows = [r for r in json.loads(references.read_text(encoding='utf8')) if r['resolution'] == 128]
    with h5py.File(data_path) as f:
        kgrid = np.asarray(f['k_points'][:]); images = {r['cell']: np.asarray(f['material_area_fraction_grid_64'][r['cell']], dtype=np.float32) for r in rows}
    output.mkdir(parents=True)
    results = []
    for model_dir in model_dirs:
        config = yaml.safe_load((model_dir / 'config.resolved.yaml').read_text(encoding='utf8'))
        payload = load_full_cell_checkpoint(model_dir / 'model.pt', device='cpu', torch=torch)
        model_sha = _sha256(model_dir / 'model.pt')
        for cutoff in cutoffs:
            params = dict(config['model']['params'], max_g2=int(cutoff))
            model = build_model(config['model']['name'], input_shape=next(iter(images.values())).shape,
                                output_shape=tuple(payload['output_shape']), k_points=kgrid, **params)
            model.load_state_dict(payload['state_dict'], strict=True); model = model.eval().cuda()
            for row in rows:
                x = torch.as_tensor(images[row['cell']][None], device='cuda')
                k = torch.as_tensor(row['k_points'], dtype=torch.float64, device='cuda')
                try:
                    with torch.no_grad():
                        frequencies, velocities, _ = model.dispersion(x, k_points=k, fields=True)
                except ValueError as exc:
                    if 'Kinetic window is not enclosed by the reciprocal basis' not in str(exc):
                        raise
                    results.append({'model': config['experiment']['arm'], 'max_g2': int(cutoff),
                                    'checkpoint_sha256': model_sha, 'status': 'unsupported_cutoff',
                                    'reason': str(exc)})
                    break
                metrics = wavevector_metrics(row['frequencies'], frequencies[0].detach().cpu().numpy(),
                                             velocities[0].detach().cpu().numpy(), 1/288)
                band = int(row['band'])
                metrics.update(cell=row['cell'], band=band, model=config['experiment']['arm'], max_g2=int(cutoff),
                               checkpoint_sha256=model_sha, lower_edge_error=metrics['edge_errors'][0][band-1],
                               upper_edge_error=metrics['edge_errors'][1][band])
                results.append(metrics)
                (output / 'partial.json').write_text(json.dumps(results, allow_nan=False), encoding='utf8')
    (output / 'results.json').write_text(json.dumps(results, indent=2, allow_nan=False), encoding='utf8')
    return {'records': len(results), 'gpu': torch.cuda.get_device_name(), 'dataset_sha256': digest}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', required=True, type=Path)
    parser.add_argument('--references', required=True, type=Path)
    parser.add_argument('--models', nargs='+', required=True, type=Path)
    parser.add_argument('--cutoffs', nargs='+', type=int, default=[32])
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.data, args.references, args.models, args.output, tuple(args.cutoffs))), flush=True)


if __name__ == '__main__':
    main()
