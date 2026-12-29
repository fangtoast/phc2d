"""Generate frozen F-Eigen query supervision on training geometries."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import yaml


def _sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def relative_slope_mask(frequency, slopes, threshold=1e-4):
    """Mask zero modes, near-degeneracies and the unguarded highest band."""
    f = np.asarray(frequency, dtype=np.float64)
    s = np.asarray(slopes, dtype=np.float64)
    if f.ndim != 2 or s.shape != f.shape + (2,) or f.shape[1] < 2 or threshold < 0:
        raise ValueError('invalid frequencies or slopes')
    denom = np.maximum(np.maximum(np.abs(f[:, 1:]), np.abs(f[:, :-1])), 1e-12)
    spacing = np.diff(f, axis=-1) / denom
    simple = np.zeros_like(f, dtype=bool)
    simple[:, :-1] = spacing > threshold
    simple[:, 1:] &= spacing > threshold
    simple[:, -1] = False  # B11 is not available in the 10-band teacher.
    simple &= np.isfinite(f) & (f > 1e-8) & np.isfinite(s).all(axis=-1)
    return np.broadcast_to(simple[..., None], s.shape).copy()


def run(data_path: Path, roster_path: Path, model_dir: Path, output: Path, *,
        with_slopes: bool, points_per_structure: int, seed: int, limit: int | None = None):
    import h5py
    import torch
    from phc2d.forward.checkpoints import load_full_cell_checkpoint
    from phc2d.models.registry import build_model

    if output.exists():
        raise FileExistsError(output)
    if not torch.cuda.is_available():
        raise RuntimeError('CUDA is required')
    torch.set_num_threads(4); torch.backends.cuda.matmul.allow_tf32 = False
    roster = json.loads(roster_path.read_text(encoding='utf8'))
    data_sha = _sha(data_path)
    if roster['dataset_sha256'] != data_sha or roster['split'] != 'idx_train':
        raise ValueError('roster dataset or split mismatch')
    rows = roster['rows'] if limit is None else roster['rows'][:limit]
    if not rows or points_per_structure < len(rows[0]['k_points']):
        raise ValueError('invalid sample count or query budget')
    with h5py.File(data_path) as f:
        train = set(map(int, f['idx_train'][:]))
        if len({r['cell'] for r in rows}) != len(rows) or not all(int(r['cell']) in train for r in rows):
            raise ValueError('roster contains duplicate or non-training structures')
        kgrid = np.asarray(f['k_points'][:], dtype=np.float64)
        images = [np.asarray(f['material_area_fraction_grid_64'][int(row['cell'])], dtype=np.float32) for row in rows]
    config = yaml.safe_load((model_dir / 'config.resolved.yaml').read_text(encoding='utf8'))
    payload = load_full_cell_checkpoint(model_dir / 'model.pt', device='cpu', torch=torch)
    model = build_model(config['model']['name'], input_shape=images[0].shape,
                        output_shape=tuple(payload['output_shape']), k_points=kgrid, **config['model']['params'])
    model.load_state_dict(payload['state_dict'], strict=True); model = model.eval().cuda()
    rng = np.random.default_rng(seed)
    all_k, all_f, all_s, all_mask = [], [], [], []
    torch.cuda.synchronize(); started = time.perf_counter()
    for row, image in zip(rows, images, strict=True):
        base = np.asarray(row['k_points'], dtype=np.float64)
        extra = rng.uniform(-0.5, 0.5, size=(points_per_structure - len(base), 2))
        points = np.concatenate((base, extra), axis=0)
        x = torch.as_tensor(image[None], device='cuda'); k = torch.as_tensor(points, device='cuda')
        with torch.no_grad():
            result = model.dispersion(x, k_points=k, fields=with_slopes)
        if with_slopes:
            frequencies, slopes, _ = result
            f = frequencies[0].detach().cpu().numpy(); s = slopes[0].detach().cpu().numpy()
            mask = relative_slope_mask(f, s)
        else:
            f = result[0].detach().cpu().numpy(); s = np.zeros(f.shape + (2,)); mask = np.zeros_like(s, dtype=bool)
        if not np.isfinite(f).all():
            raise FloatingPointError('teacher returned nonfinite frequencies')
        all_k.append(points); all_f.append(f); all_s.append(s); all_mask.append(mask)
    torch.cuda.synchronize(); elapsed = time.perf_counter() - started
    output.mkdir(parents=True)
    bundle = output / 'labels.npz'
    freq = np.asarray(all_f)
    np.savez_compressed(bundle, cell_ids=np.asarray([r['cell'] for r in rows]), k_points=np.asarray(all_k),
                        frequency=freq, frequency_mask=np.isfinite(freq), slopes=np.asarray(all_s),
                        slope_mask=np.asarray(all_mask), dataset_sha256=np.asarray(data_sha))
    result = {'structures': len(rows), 'points_per_structure': points_per_structure,
              'with_slopes': with_slopes, 'teacher_arm': config['experiment']['arm'],
              'checkpoint_sha256': _sha(model_dir / 'model.pt'), 'dataset_sha256': data_sha,
              'roster_sha256': _sha(roster_path), 'labels_sha256': _sha(bundle),
              'elapsed_seconds': elapsed, 'gpu': torch.cuda.get_device_name(),
              'slope_valid_fraction': float(np.asarray(all_mask).mean())}
    (output / 'results.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', required=True, type=Path)
    parser.add_argument('--roster', required=True, type=Path)
    parser.add_argument('--model', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--points-per-structure', type=int, required=True)
    parser.add_argument('--seed', type=int, default=20261228)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--with-slopes', action='store_true')
    args = parser.parse_args()
    print(json.dumps(run(args.data, args.roster, args.model, args.output, with_slopes=args.with_slopes,
                         points_per_structure=args.points_per_structure, seed=args.seed, limit=args.limit)), flush=True)


if __name__ == '__main__':
    main()
