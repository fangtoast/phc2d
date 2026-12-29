"""Matched fixed-grid and continuous-query Global–Local training."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import yaml

from phc2d.query.full_cell_training import read_training_data


def target_statistics(values):
    """Compute wavevector-independent frequency normalization for each band."""
    array = np.asarray(values, dtype=np.float32)
    if array.ndim != 3 or not np.isfinite(array).all():
        raise ValueError('expected finite structure, wavevector, band labels')
    return array.mean(axis=(0, 1)), np.maximum(array.std(axis=(0, 1)), 1e-6)


def weighted_microbatches(size: int, effective: int, micro: int):
    """Yield disjoint effective-batch slices with exact loss weights."""
    if min(size, effective, micro) <= 0 or micro > effective:
        raise ValueError('invalid batch sizes')
    for begin in range(0, size, effective):
        stop = min(begin + effective, size)
        yield [(slice(pos, min(pos + micro, stop)), (min(pos + micro, stop) - pos) / (stop - begin))
               for pos in range(begin, stop, micro)]


def backbone_fingerprint(state_dict):
    """Hash named tensors before the heads diverge between paired runs."""
    digest = hashlib.sha256()
    for name, value in sorted(state_dict.items()):
        if name.startswith('head.'):
            continue
        digest.update(name.encode('utf8'))
        digest.update(value.detach().cpu().contiguous().numpy().tobytes())
    return digest.hexdigest()


def train(config: dict, head: str, seed: int, output: Path, *, resume: bool = False):
    import torch
    from phc2d.models.band.factorized_operator import build_global_local_band_operator_v1
    from phc2d.query.derivative_supervision import load_supervision, masked_regression_loss, query_head_slopes

    if head not in ('dense', 'k_conditioned'):
        raise ValueError('unsupported comparison head')
    if not torch.cuda.is_available():
        raise RuntimeError('CUDA is required')
    if output.exists() and not resume:
        raise FileExistsError(output)
    if resume and not (output / 'last.pt').exists():
        raise FileNotFoundError('resume requires last.pt')
    data, settings = config['dataset'], config['training']
    torch.manual_seed(seed); np.random.seed(seed); random.seed(seed)
    torch.set_num_threads(int(settings['cpu_threads']))
    x, y, vx, vy, k = read_training_data(Path(data['path']), data['grid_field'], data['sha256'])
    mean, std = target_statistics(y)
    device = torch.device('cuda')
    x, y, vx, vy, kt, mt, st = [torch.as_tensor(a, device=device) for a in (x, y, vx, vy, k, mean, std)]
    extra = None
    if 'supervision' in config:
        import h5py
        sup = config['supervision']
        if head != 'k_conditioned':
            raise ValueError('additional off-grid supervision requires the continuous head')
        with h5py.File(data['path'], 'r') as f:
            train_ids = np.asarray(f['idx_train'][:], dtype=np.int64)
        extra = load_supervision(Path(sup['path']), train_ids, data['sha256'], sup['sha256'])
        extra = {name: torch.as_tensor(value, device=device) for name, value in extra.items()}
    model_args = dict(input_shape=tuple(x.shape[1:]), output_shape=tuple(y.shape[1:]),
                      head_kind=head, k_points=k, **config['model'])
    model = build_global_local_band_operator_v1(**model_args).to(device)
    initial_backbone_sha256 = backbone_fingerprint(model.state_dict())
    optimizer = torch.optim.AdamW(model.parameters(), lr=float(settings['learning_rate']),
                                  weight_decay=float(settings['weight_decay']))
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=int(settings['epochs']),
                                                          eta_min=float(settings['min_learning_rate']))
    rng = np.random.default_rng(seed)
    output.mkdir(parents=True, exist_ok=resume)
    resolved = dict(config, selected_head=head, seed=seed)
    resolved_path = output / 'config.resolved.yaml'
    if resume:
        if yaml.safe_load(resolved_path.read_text(encoding='utf8')) != resolved:
            raise ValueError('resume configuration mismatch')
    else:
        resolved_path.write_text(yaml.safe_dump(resolved), encoding='utf8')
        (output / 'initialization.json').write_text(json.dumps({'backbone_sha256': initial_backbone_sha256}), encoding='utf8')
    fields = ['epoch', 'train_loss', 'val_b2_b10_mre_pct', 'epoch_seconds', 'elapsed_seconds']
    best = float('inf'); history = []; start = time.monotonic()
    first_epoch = 1
    if resume:
        saved = torch.load(output / 'last.pt', map_location=device, weights_only=False)
        model.load_state_dict(saved['state_dict']); optimizer.load_state_dict(saved['optimizer_state_dict'])
        scheduler.load_state_dict(saved['scheduler_state_dict']); rng.bit_generator.state = saved['numpy_rng_state']
        torch.set_rng_state(saved['torch_rng_state'].cpu()); torch.cuda.set_rng_state(saved['cuda_rng_state'].cpu())
        with (output / 'history.csv').open(encoding='utf8', newline='') as stream:
            history = [row for row in csv.DictReader(stream) if int(row['epoch']) <= int(saved['epoch'])]
        if len(history) != int(saved['epoch']):
            raise ValueError('history is incomplete for checkpoint')
        best = min(float(row['val_b2_b10_mre_pct']) for row in history)
        first_epoch = int(saved['epoch']) + 1
        if first_epoch > int(settings['epochs']):
            raise ValueError('training already complete')
    for epoch in range(first_epoch, int(settings['epochs']) + 1):
        tick = time.monotonic(); model.train(); order = torch.as_tensor(rng.permutation(len(x)), device=device)
        epoch_loss = 0.0
        for parts in weighted_microbatches(len(x), int(settings['effective_batch_size']), int(settings['micro_batch_size'])):
            optimizer.zero_grad(set_to_none=True)
            for indices, weight in parts:
                take = order[indices]
                latent = model.encode_structure(x[take])
                pred = model.head(latent, None)
                loss = (pred - (y[take] - mt) / st).square().mean() * weight
                if extra is not None and bool(extra['present'][take].any()):
                    chosen = extra['present'][take]
                    sub = take[chosen]; extra_latent = latent[chosen]
                    points = extra['k_points'][sub]
                    previous = model.head.training
                    model.head.eval()
                    try:
                        predicted_freq = model.head(extra_latent, points) * st + mt
                        f_loss = masked_regression_loss(predicted_freq, extra['frequency'][sub],
                                                        extra['frequency_mask'][sub], st)
                        additional = float(sup['frequency_weight']) * f_loss
                        if float(sup['slope_weight']) > 0:
                            slopes = query_head_slopes(model.head, extra_latent, points, st, create_graph=True)
                            s_loss = masked_regression_loss(slopes, extra['slopes'][sub],
                                                            extra['slope_mask'][sub], st[:, None])
                            additional = additional + float(sup['slope_weight']) * s_loss
                        loss = loss + weight * additional
                    finally:
                        model.head.train(previous)
                loss.backward()
                epoch_loss += float(loss.detach()) * len(take) / weight
            if not bool(torch.isfinite(loss)) or not all(p.grad is None or bool(torch.isfinite(p.grad).all()) for p in model.parameters()):
                raise FloatingPointError('nonfinite loss or gradients')
            optimizer.step()
        scheduler.step(); model.eval(); abs_sum = 0.0; count = 0
        with torch.no_grad():
            for begin in range(0, len(vx), int(settings['validation_batch_size'])):
                pred = model(vx[begin:begin + int(settings['validation_batch_size'])]) * st + mt
                target = vy[begin:begin + int(settings['validation_batch_size'])]
                errors = (pred[..., 1:] - target[..., 1:]).abs() / target[..., 1:].abs().clamp_min(1e-8)
                abs_sum += float(errors.sum()); count += errors.numel()
        mre = 100 * abs_sum / count
        row = dict(epoch=epoch, train_loss=epoch_loss / len(x), val_b2_b10_mre_pct=mre,
                   epoch_seconds=time.monotonic() - tick, elapsed_seconds=time.monotonic() - start)
        history.append(row)
        with (output / 'history.csv').open('w', newline='', encoding='utf8') as stream:
            writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader(); writer.writerows(history)
        payload = {'state_dict': model.state_dict(), 'model_args': model_args, 'target_mean': mean,
                   'target_std': std, 'epoch': epoch, 'val_b2_b10_mre_pct': mre,
                   'optimizer_state_dict': optimizer.state_dict(), 'scheduler_state_dict': scheduler.state_dict(),
                   'numpy_rng_state': rng.bit_generator.state, 'torch_rng_state': torch.get_rng_state(),
                   'cuda_rng_state': torch.cuda.get_rng_state(), 'dataset_sha256': data['sha256']}
        temporary = output / 'last.pt.tmp'
        torch.save(payload, temporary); temporary.replace(output / 'last.pt')
        if mre < best:
            best = mre
            temporary = output / 'model.pt.tmp'
            torch.save(payload, temporary); temporary.replace(output / 'model.pt')
        print(json.dumps(row), flush=True)
        if time.monotonic() - start >= float(settings['max_seconds']):
            break
    result = {'experiment_id': config['experiment_id'], 'head': head, 'seed': seed,
              'epochs_completed': epoch, 'requested_epochs': int(settings['epochs']),
              'best_val_b2_b10_mre_pct': best, 'gpu': torch.cuda.get_device_name(),
              'train_structures': len(x), 'val_structures': len(vx), 'test_labels_loaded': False,
              'dataset_sha256': data['sha256'], 'initial_backbone_sha256': initial_backbone_sha256,
              'elapsed_seconds': time.monotonic() - start}
    (output / 'results.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', required=True, type=Path)
    parser.add_argument('--head', required=True, choices=('dense', 'k_conditioned'))
    parser.add_argument('--seed', required=True, type=int)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()
    result = train(yaml.safe_load(args.config.read_text(encoding='utf8')), args.head, args.seed, args.output, resume=args.resume)
    print(json.dumps(result), flush=True)
    if result['epochs_completed'] != result['requested_epochs']:
        sys.exit(2)


if __name__ == '__main__':
    main()
