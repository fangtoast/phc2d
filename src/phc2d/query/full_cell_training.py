"""Train a physical-k query model on full-cell HDF5 band data.

Unlike the historical wedge-query runner, this workflow preserves full-cell
area-fraction grids and samples structure/k pairs without materializing a copy
of the image for every wavevector. Heavy dependencies are imported lazily.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import yaml


def read_training_data(path: Path, field: str, expected_sha256: str):
    import h5py

    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(chunk)
    if digest.hexdigest() != expected_sha256:
        raise ValueError('dataset sha256 mismatch')
    with h5py.File(path, 'r') as f:
        train, val, test = (np.asarray(f['idx_' + s][:], dtype=np.int64) for s in ('train', 'val', 'test'))
        if any(len(np.intersect1d(a, b)) for a, b in ((train, val), (train, test), (val, test))):
            raise ValueError('structure splits overlap')
        k = np.asarray(f['k_points'][:], dtype=np.float32)
        if k.ndim != 2 or k.shape[1] != 2 or not np.isfinite(k).all():
            raise ValueError('expected finite two-dimensional physical wavevectors')
        # Only train and validation values are loaded. Test labels remain sealed.
        train_x = np.asarray(f[field][train], dtype=np.float32)
        val_x = np.asarray(f[field][val], dtype=np.float32)
        train_y = np.asarray(f['Wh'][train], dtype=np.float32)
        val_y = np.asarray(f['Wh'][val], dtype=np.float32)
    if train_y.ndim != 3 or train_y.shape[1] != len(k) or val_y.shape[1:] != train_y.shape[1:]:
        raise ValueError('inconsistent frequency and wavevector shapes')
    if not all(np.isfinite(a).all() for a in (train_x, val_x, train_y, val_y)):
        raise ValueError('nonfinite input or label')
    return train_x, train_y, val_x, val_y, k


def train(config: dict, output: Path) -> dict:
    import torch
    from phc2d.models.query.fourier import build_fno2d_query

    if output.exists():
        raise FileExistsError('refusing to overwrite a run')
    data = config['dataset']
    settings = config['query_training']
    torch.manual_seed(int(settings['seed']))
    rng = np.random.default_rng(int(settings['seed']))
    torch.set_num_threads(int(settings['cpu_threads']))
    if not torch.cuda.is_available():
        raise RuntimeError('CUDA is required for this training')
    device = torch.device('cuda')
    x, y, vx, vy, k = read_training_data(Path(data['path']), data['grid_field'], data['sha256'])
    n_bands = y.shape[-1]
    model_args = dict(input_shape=x.shape[1:], output_shape=(n_bands,), k_dim=2, **settings['model'])
    model = build_fno2d_query(**model_args).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=float(settings['learning_rate']))
    mean = y.mean(axis=(0, 1))
    std = np.maximum(y.std(axis=(0, 1)), 1e-6)
    mean_t, std_t = (torch.as_tensor(a, device=device) for a in (mean, std))
    kt = torch.as_tensor(k, device=device)
    val_count = min(int(settings['validation_structures']), len(vx))
    batch = int(settings['batch_size'])
    max_seconds = float(settings['max_train_seconds'])
    output.mkdir(parents=True)
    (output / 'config.resolved.yaml').write_text(yaml.safe_dump(config), encoding='utf8')
    start, best, history = time.monotonic(), float('inf'), []
    for epoch in range(1, int(settings['epochs']) + 1):
        model.train()
        losses = []
        for indices in np.array_split(rng.permutation(len(x)), int(np.ceil(len(x) / batch))):
            ki = rng.integers(0, len(k), size=len(indices))
            xb = torch.as_tensor(x[indices], device=device)
            target = torch.as_tensor(y[indices, ki], device=device)
            kvals = kt[torch.as_tensor(ki, device=device)]
            optimizer.zero_grad(set_to_none=True)
            pred = model(xb, kvals)
            loss = ((pred - (target - mean_t) / std_t) ** 2).mean()
            loss.backward()
            if not torch.isfinite(loss) or not all(p.grad is None or torch.isfinite(p.grad).all() for p in model.parameters()):
                raise FloatingPointError('nonfinite loss or gradients')
            optimizer.step()
            losses.append(float(loss.detach()))
        if epoch % int(settings['validate_every']) == 0 or epoch == 1:
            model.eval()
            errors = []
            with torch.no_grad():
                for ki in range(len(k)):
                    for pos in range(0, val_count, batch):
                        xb = torch.as_tensor(vx[pos:pos + batch], device=device)
                        pred = model(xb, kt[ki].expand(len(xb), -1)) * std_t + mean_t
                        truth = torch.as_tensor(vy[pos:pos + batch, ki], device=device)
                        errors.append(((pred[:, 1:] - truth[:, 1:]).abs() / truth[:, 1:].abs().clamp_min(1e-8)).cpu().numpy())
            mre = float(np.concatenate(errors).mean() * 100)
            row = {'epoch': epoch, 'train_loss': float(np.mean(losses)), 'val_b2_plus_mre_pct': mre,
                   'elapsed_seconds': time.monotonic() - start}
            history.append(row)
            (output / 'history.json').write_text(json.dumps(history, indent=2), encoding='utf8')
            if mre < best:
                best = mre
                torch.save({'state_dict': model.state_dict(), 'model_args': model_args,
                            'target_mean': mean, 'target_std': std, 'epoch': epoch,
                            'selection_mre_pct': mre}, output / 'model.pt')
        if time.monotonic() - start >= max_seconds:
            break
    result = {'experiment_id': config['experiment_id'], 'stage': 'single_seed_pilot',
              'epochs_completed': epoch, 'best_val_mre_pct': best, 'validation_structures': val_count,
              'train_seconds': time.monotonic() - start, 'gpu': torch.cuda.get_device_name(),
              'train_structures': len(x), 'training_k_count': len(k),
              'query_samples_per_structure_per_epoch': 1,
              'dataset_sha256': data['sha256'], 'test_labels_loaded': False}
    (output / 'results.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    (output / 'metrics.json').write_text(json.dumps({'selection_mre_pct': best}, indent=2), encoding='utf8')
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(train(yaml.safe_load(args.config.read_text(encoding='utf8')), args.output)))


if __name__ == '__main__':
    main()
