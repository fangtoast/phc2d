"""Train a conditional diffusion pilot from certified gap intervals.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_certified_intervals import certified_interval
from phc2d.data.verified_gap_conditions import sample as sample_conditions
from phc2d.inverse.generative.diffusion import DiffusionModel, DiffusionSampler, NoiseScheduler, diffusion_loss


def condition_arrays(records: list[dict], *, split: str, count: int, seed: int,
                     num_pairs: int, exclusions: dict[int, list[tuple[float, float]]]) -> tuple[np.ndarray, np.ndarray]:
    """Draw split-local certified conditions and encode pair plus frequency."""
    if num_pairs < 1:
        raise ValueError('num_pairs must be positive')
    indices = np.empty(count, dtype=np.int64)
    conditions = np.zeros((count, num_pairs + 4), dtype=np.float32)
    pending = np.arange(count)
    for attempt in range(32):
        if not len(pending):
            break
        draws = sample_conditions(records, split=split, count=len(pending), seed=seed + attempt * 1000003,
                                  excluded_intervals=exclusions)
        rejected = []
        for i, row in zip(pending, draws):
            pair = row['lower_band']
            if not 1 <= pair <= num_pairs:
                raise ValueError('sampled pair outside model conditions')
            frequency = float(np.float32(row['target_frequency']))
            lower, upper, uncertainty = certified_interval(records[row['record_index']], pair)
            if (not lower + uncertainty < frequency < upper - uncertainty
                    or any(low <= frequency <= high for low, high in exclusions.get(pair, []))):
                rejected.append(i)
                continue
            indices[i] = row['record_index']
            conditions[i, pair - 1] = 1
            conditions[i, num_pairs] = frequency
            conditions[i, num_pairs + 1] = 1
        pending = np.asarray(rejected, dtype=np.int64)
    if len(pending):
        raise ValueError('unable to draw float32 conditions inside certified intervals')
    return indices, conditions


def load_geometry(data: Path, *, source_manifest_sha256: str) -> tuple[np.ndarray, list[dict]]:
    """Verify the exported raster and its unchanged certified records."""
    manifest = json.loads((data / 'manifest.json').read_text(encoding='utf8'))
    records_path, geometry_path = data / 'certified_manifest.json', data / 'geometry.npz'
    if (manifest['source_manifest_sha256'] != source_manifest_sha256
            or file_sha256(records_path) != manifest['certified_manifest_sha256']
            or file_sha256(records_path) != source_manifest_sha256
            or file_sha256(geometry_path) != manifest['geometry_sha256']):
        raise ValueError('verified geometry identity mismatch')
    records = json.loads(records_path.read_text(encoding='utf8'))['records']
    with np.load(geometry_path, allow_pickle=False) as payload:
        masks = payload['binary_mask']
    if (masks.ndim != 3 or not records or len(masks) != len(records)
            or len(masks) != manifest['structures'] or list(masks.shape[1:]) != manifest['shape']
            or masks.dtype != np.uint8 or not np.isin(masks, (0, 1)).all()):
        raise ValueError('verified geometry shape or records mismatch')
    return masks, records


def train(data: Path, config_path: Path, output: Path, *, seed: int, device: str,
          resume: bool = False) -> dict:
    """Train from scratch using only certified development conditions."""
    import torch

    if output.exists() and not resume:
        raise FileExistsError(output)
    if resume and not (output / 'checkpoint_last.pt').is_file():
        raise ValueError('resume requires an existing last checkpoint')
    config = yaml.safe_load(config_path.read_text(encoding='utf8'))
    training = config['training']
    pairs = int(training['num_pairs'])
    masks, records = load_geometry(data, source_manifest_sha256=config['dataset_manifest_sha256'])
    model_config = dict(config['model'])
    if (model_config['condition_dim'] != pairs + 4
            or list(model_config['input_shape']) != [1, *masks.shape[1:]]):
        raise ValueError('model dimensions differ from verified data')
    exclusions = {int(k): [tuple(map(float, interval)) for interval in values]
                  for k, values in config['excluded_frequency_intervals'].items()}
    steps, batch = int(training['steps']), int(training['batch_size'])
    interval, val_count = int(training['validation_interval']), int(training['validation_count'])
    if min(steps, batch, interval, val_count) <= 0 or steps % interval:
        raise ValueError('invalid training or validation schedule')
    if resume:
        with np.load(output / 'condition_plan.npz', allow_pickle=False) as plan:
            train_idx, train_cond = plan['train_index'], plan['train_condition']
            val_idx, val_cond = plan['validation_index'], plan['validation_condition']
    else:
        train_idx, train_cond = condition_arrays(records, split='development', count=steps * batch,
                                                  seed=seed, num_pairs=pairs, exclusions=exclusions)
        val_idx, val_cond = condition_arrays(records, split='validation', count=val_count,
                                              seed=seed + 1, num_pairs=pairs, exclusions=exclusions)
        output.mkdir(parents=True)
        np.savez_compressed(output / 'condition_plan.npz', train_index=train_idx, train_condition=train_cond,
                            validation_index=val_idx, validation_condition=val_cond)
    if (train_idx.shape != (steps * batch,) or train_cond.shape != (steps * batch, pairs + 4)
            or val_idx.shape != (val_count,) or val_cond.shape != (val_count, pairs + 4)
            or set(np.flatnonzero(train_cond[:, :pairs].sum(axis=0))) != set(range(pairs))):
        raise ValueError('condition plan shape or band coverage invalid')
    torch.manual_seed(seed)
    torch_device = torch.device(device)
    model = DiffusionModel({'model_name': 'periodic_conditional_ddpm_grid',
                            'model_params': model_config}).to(torch_device)
    scheduler = NoiseScheduler(torch=torch, device=torch_device, **config['diffusion'])
    optimizer = torch.optim.AdamW(model.parameters(), lr=float(training['learning_rate']))
    rng = np.random.default_rng(seed + 2)
    history, best, started, start_step, previous_elapsed = [], float('inf'), time.monotonic(), 0, 0.0
    resolved = {'config': config, 'seed': seed, 'device': device,
                'geometry_sha256': file_sha256(data / 'geometry.npz'),
                'certified_manifest_sha256': file_sha256(data / 'certified_manifest.json'),
                'condition_plan_sha256': file_sha256(output / 'condition_plan.npz')}
    if resume:
        saved = torch.load(output / 'checkpoint_last.pt', map_location=torch_device, weights_only=False)
        if saved['resolved'] != resolved:
            raise ValueError('resume config, seed, device, data, or condition plan differs')
        model.module.load_state_dict(saved['state_dict'])
        optimizer.load_state_dict(saved['optimizer_state'])
        torch.set_rng_state(saved['torch_rng_state'].cpu())
        if torch_device.type == 'cuda':
            torch.cuda.set_rng_state_all([state.cpu() for state in saved['cuda_rng_state']])
        rng.bit_generator.state = saved['augmentation_rng_state']
        history, best, start_step = saved['history'], saved['best_validation_loss'], saved['step']
        if not history or history[-1]['step'] != start_step or not 0 < start_step <= steps:
            raise ValueError('checkpoint history or step is invalid')
        previous_elapsed = float(history[-1]['elapsed_s'])
    else:
        (output / 'config.resolved.yaml').write_text(yaml.safe_dump(resolved, sort_keys=False), encoding='utf8')
        (output / 'run.meta.json').write_text(json.dumps({'experiment_id': config['experiment_id'],
            'source_manifest_sha256': config['dataset_manifest_sha256'], 'geometry_sha256': resolved['geometry_sha256'],
            'condition_plan_sha256': resolved['condition_plan_sha256'], 'seed': seed, 'device': device}, indent=2),
            encoding='utf8')
    losses = []
    for step in range(start_step, steps):
        section = slice(step * batch, (step + 1) * batch)
        images = np.empty((batch, *masks.shape[1:]), dtype=np.uint8)
        for j, index in enumerate(train_idx[section]):
            image = masks[index]
            if rng.integers(2):
                image = np.fliplr(image)
            image = np.rot90(image, int(rng.integers(4)))
            images[j] = np.roll(image, (int(rng.integers(image.shape[0])),
                                        int(rng.integers(image.shape[1]))), axis=(0, 1))
        x = torch.as_tensor(images[:, None], dtype=torch.float32, device=torch_device) * 2 - 1
        cond = torch.as_tensor(train_cond[section], device=torch_device)
        model.module.train()
        t = torch.randint(scheduler.num_train_timesteps, (batch,), device=torch_device)
        noisy, noise = scheduler.q_sample(x, t)
        loss = diffusion_loss(model(noisy, t, cond), noise)
        if not torch.isfinite(loss):
            raise ValueError('nonfinite training loss')
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        optimizer.step()
        losses.append(float(loss.detach()))
        if (step + 1) % interval:
            continue
        model.module.eval()
        generator = torch.Generator(device=torch_device).manual_seed(seed + 3)
        val_losses = []
        with torch.no_grad():
            for start in range(0, val_count, batch):
                part = slice(start, min(start + batch, val_count))
                vx = torch.as_tensor(masks[val_idx[part], None], dtype=torch.float32, device=torch_device) * 2 - 1
                vc = torch.as_tensor(val_cond[part], device=torch_device)
                vt = torch.randint(scheduler.num_train_timesteps, (len(vx),), generator=generator, device=torch_device)
                noise = torch.randn(vx.shape, generator=generator, device=torch_device)
                noisy, _ = scheduler.q_sample(vx, vt, noise)
                val_losses.append(float(diffusion_loss(model(noisy, vt, vc), noise)))
        val_loss = float(np.mean(val_losses))
        if not np.isfinite(val_loss):
            raise ValueError('nonfinite validation loss')
        row = {'step': step + 1, 'train_loss': float(np.mean(losses)), 'validation_loss': val_loss,
               'elapsed_s': previous_elapsed + time.monotonic() - started}
        history.append(row)
        losses = []
        improved = val_loss < best
        best = min(best, val_loss)
        checkpoint = {'state_dict': model.module.state_dict(), 'resolved': resolved, 'step': step + 1,
                      'optimizer_state': optimizer.state_dict(), 'torch_rng_state': torch.get_rng_state(),
                      'cuda_rng_state': torch.cuda.get_rng_state_all() if torch_device.type == 'cuda' else None,
                      'augmentation_rng_state': rng.bit_generator.state, 'history': history,
                      'best_validation_loss': best}
        if improved:
            temporary = output / 'checkpoint_best.tmp'
            torch.save(checkpoint, temporary)
            temporary.replace(output / 'checkpoint_best.pt')
        temporary = output / 'checkpoint_last.tmp'
        torch.save(checkpoint, temporary)
        temporary.replace(output / 'checkpoint_last.pt')
        (output / 'history.json').write_text(json.dumps(history, indent=2), encoding='utf8')
        print(json.dumps(row), flush=True)
    result = {'steps': steps, 'best_validation_loss': best, 'elapsed_s': previous_elapsed + time.monotonic() - started,
              'checkpoint_best_sha256': file_sha256(output / 'checkpoint_best.pt'),
              'condition_plan_sha256': resolved['condition_plan_sha256'], 'seed': seed}
    (output / 'metrics.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def generate(checkpoint_path: Path, output: Path, *, conditions: list[dict], count: int,
             seed: int, device: str, batch_size: int, expected_config: dict | None = None) -> dict:
    """Generate every requested condition with identical noise seeds, without filtering."""
    import torch

    if output.exists():
        raise FileExistsError(output)
    if count < 1 or batch_size < 1 or not conditions:
        raise ValueError('invalid generation request')
    checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=False)
    config = checkpoint['resolved']['config']
    if expected_config is not None and config != expected_config:
        raise ValueError('sampling config differs from checkpoint config')
    pairs = int(config['training']['num_pairs'])
    model = DiffusionModel({'model_name': 'periodic_conditional_ddpm_grid',
                            'model_params': config['model']}).to(device)
    model.module.load_state_dict(checkpoint['state_dict'])
    model.module.eval()
    scheduler = NoiseScheduler(torch=torch, device=device, **config['diffusion'])
    output.mkdir(parents=True)
    reports = []
    with torch.no_grad():
        for i, request in enumerate(conditions):
            band, frequency = int(request['lower_band']), float(request['frequency'])
            if not 1 <= band <= pairs or not np.isfinite(frequency) or frequency < 0:
                raise ValueError('invalid generation condition')
            samples = []
            for start in range(0, count, batch_size):
                size = min(batch_size, count - start)
                condition = torch.zeros((size, pairs + 4), device=device)
                condition[:, band - 1] = 1
                condition[:, pairs] = frequency
                condition[:, pairs + 1] = 1
                values = DiffusionSampler(scheduler).sample(model=model, condition=condition,
                    num_samples=size, seed=seed + start, device=device, clip_x0=True,
                    variance_type='posterior')
                samples.append(values[:, 0].cpu().numpy())
            raw = np.concatenate(samples)
            if not np.isfinite(raw).all():
                raise ValueError('nonfinite generated output')
            path = output / f'condition_{i:02d}.npz'
            np.savez_compressed(path, raw=raw, binary_mask=(raw > 0).astype(np.uint8))
            reports.append({'condition': request, 'count': count, 'seed': seed,
                            'file': path.name, 'sha256': file_sha256(path)})
    result = {'checkpoint_sha256': file_sha256(checkpoint_path), 'seed': seed,
              'shared_noise_across_conditions': True, 'filtering': False, 'conditions': reports}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    fit = sub.add_parser('train')
    for name in ('data', 'config', 'output'):
        fit.add_argument(f'--{name}', type=Path, required=True)
    fit.add_argument('--seed', type=int, required=True)
    fit.add_argument('--device', default='cuda')
    fit.add_argument('--resume', action='store_true')
    gen = sub.add_parser('generate')
    for name in ('checkpoint', 'config', 'output'):
        gen.add_argument(f'--{name}', type=Path, required=True)
    gen.add_argument('--seed', type=int, required=True)
    gen.add_argument('--device', default='cuda')
    gen.add_argument('--batch-size', type=int, default=16)
    args = parser.parse_args()
    if args.command == 'train':
        print(json.dumps(train(args.data, args.config, args.output, seed=args.seed,
                               device=args.device, resume=args.resume)))
    else:
        config = yaml.safe_load(args.config.read_text(encoding='utf8'))
        print(json.dumps(generate(args.checkpoint, args.output, conditions=config['evaluation']['conditions'],
                                  count=config['evaluation']['raw_candidates_per_condition'], seed=args.seed,
                                  device=args.device, batch_size=args.batch_size, expected_config=config)))


if __name__ == '__main__':
    main()
