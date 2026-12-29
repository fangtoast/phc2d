"""Train a conditional diffusion pilot from certified gap intervals.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.gap_certified_intervals import certified_interval
from phc2d.data.verified_gap_conditions import sample as sample_conditions
from phc2d.inverse.generative.diffusion import DiffusionModel, DiffusionSampler, NoiseScheduler, diffusion_loss, vae_loss


def _model(config: dict, device: str) -> object:
    name = config.get('model_name', 'periodic_conditional_ddpm_grid')
    if name == 'conditional_vae_grid':
        from phc2d.models import build_model
        return SimpleNamespace(module=build_model(name, **config['model']).to(device))
    return DiffusionModel({'model_name': name, 'model_params': config['model']}).to(device)


def _check_geometry_config(data: Path, config: dict) -> None:
    expected = config.get('geometry_sha256')
    if expected is not None and file_sha256(data / 'geometry.npz') != expected:
        raise ValueError('configured geometry hash mismatch')


def daughter_replacements(path: Path, expected_sha256: str, indices: np.ndarray,
                          conditions: np.ndarray, masks: np.ndarray, records: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    """Map B4 draws to verified same-parent cells without changing their conditions."""
    if file_sha256(path) != expected_sha256:
        raise ValueError('daughter archive hash mismatch')
    with np.load(path, allow_pickle=False) as archive:
        daughters, parents = archive['binary_mask'], archive['parent_index']
        lower, upper = archive['lower'], archive['upper']
    n = len(parents)
    if (daughters.shape != (n, *masks.shape[1:]) or daughters.dtype != np.uint8
            or not np.isin(daughters, (0, 1)).all() or lower.shape != (n,) or upper.shape != (n,)
            or not np.issubdtype(parents.dtype, np.integer) or (parents < 0).any()
            or (parents >= len(records)).any() or not np.isfinite(lower).all()
            or not np.isfinite(upper).all() or not (lower < upper).all()
            or any(records[int(i)]['split'] != 'development' or 4 not in records[int(i)]['valid_pairs'] for i in parents)):
        raise ValueError('invalid certified daughter archive')
    frequency_column = conditions.shape[1] - 4
    if frequency_column < 4 or conditions.shape[0] != len(indices):
        raise ValueError('invalid condition encoding')
    choice = np.full(len(indices), -1, dtype=np.int32)
    for number, parent in enumerate(parents):
        eligible = ((indices == parent) & (conditions[:, 3] == 1)
                    & (conditions[:, frequency_column] > lower[number])
                    & (conditions[:, frequency_column] < upper[number]))
        choice[(choice < 0) & eligible] = number
    return daughters, choice


def weighted_diffusion_loss(prediction: object, noise: object, condition: object,
                            *, pair: int, weight: float, num_pairs: int) -> object:
    """Weight one band's per-example denoising loss without resampling lineages."""
    if not 1 <= pair <= num_pairs or not np.isfinite(weight) or weight <= 0:
        raise ValueError('invalid band loss weight')
    per_example = diffusion_loss(prediction, noise, reduction='none').flatten(1).mean(1)
    weights = 1 + (weight - 1) * condition[:, pair - 1]
    return (per_example * weights).mean() / (1 + (weight - 1) / num_pairs)


def evaluation_requests(config: dict, request_set: str) -> list[dict]:
    """Select a frozen request roster without changing the checkpoint config."""
    evaluation = config['evaluation']
    if request_set == 'first':
        return evaluation['conditions']
    if request_set == 'main':
        return evaluation['main_requests']
    if request_set == 'reserved':
        return evaluation['reserved_requests']
    if request_set == 'all':
        return evaluation['main_requests'] + evaluation['reserved_requests']
    raise ValueError('unknown request set')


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


def create_condition_plan(data: Path, config_path: Path, output: Path, *, seed: int) -> str:
    """Create a CPU-side plan with the data and sampling contract embedded."""
    if output.exists():
        raise FileExistsError(output)
    config = yaml.safe_load(config_path.read_text(encoding='utf8'))
    _check_geometry_config(data, config)
    _, records = load_geometry(data, source_manifest_sha256=config['dataset_manifest_sha256'])
    training = config['training']
    pairs = int(training['num_pairs'])
    exclusions = {int(k): [tuple(map(float, interval)) for interval in values]
                  for k, values in config['excluded_frequency_intervals'].items()}
    count = int(training['steps']) * int(training['batch_size'])
    train_idx = np.empty(count, dtype=np.int64)
    train_cond = np.empty((count, pairs + 4), dtype=np.float32)
    for start in range(0, count, 50000):
        stop = min(start + 50000, count)
        train_idx[start:stop], train_cond[start:stop] = condition_arrays(
            records, split='development', count=stop - start, seed=seed + (start // 50000) * 1000000009,
            num_pairs=pairs, exclusions=exclusions)
    val_idx, val_cond = condition_arrays(records, split='validation', count=int(training['validation_count']),
        seed=seed + 1, num_pairs=pairs, exclusions=exclusions)
    contract = _plan_contract(config, seed, file_sha256(data / 'geometry.npz'))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('xb') as handle:
        np.savez_compressed(handle, train_index=train_idx, train_condition=train_cond,
                            validation_index=val_idx, validation_condition=val_cond,
                            contract=np.array(json.dumps(contract, sort_keys=True)))
    return file_sha256(output)


def _plan_contract(config: dict, seed: int, geometry_sha256: str) -> dict:
    training = config['training']
    contract = {'dataset_manifest_sha256': config['dataset_manifest_sha256'], 'geometry_sha256': geometry_sha256,
            'seed': seed, 'excluded_frequency_intervals': config['excluded_frequency_intervals'],
            **{key: training[key] for key in ('num_pairs', 'steps', 'batch_size', 'validation_count')}}
    return json.loads(json.dumps(contract, sort_keys=True))


def audit_condition_plan(data: Path, config_path: Path, plan_path: Path, *, seed: int, expected_sha256: str) -> dict:
    """Audit every frozen condition against split, certified intervals and holdouts."""
    config = yaml.safe_load(config_path.read_text(encoding='utf8'))
    _check_geometry_config(data, config)
    _, records = load_geometry(data, source_manifest_sha256=config['dataset_manifest_sha256'])
    digest = file_sha256(plan_path)
    if digest != expected_sha256:
        raise ValueError('condition plan hash mismatch')
    training, pairs = config['training'], int(config['training']['num_pairs'])
    bounds = np.full((len(records), pairs, 2), np.nan)
    splits = np.array([row['split'] for row in records])
    for index, row in enumerate(records):
        for band in row['valid_pairs']:
            if 1 <= band <= pairs:
                lower, upper, uncertainty = certified_interval(row, band)
                bounds[index, band - 1] = (lower + uncertainty, upper - uncertainty)
    exclusions = {int(k): [tuple(map(float, interval)) for interval in values]
                  for k, values in config['excluded_frequency_intervals'].items()}
    result = {'condition_plan_sha256': digest, 'seed': seed, 'splits': {}}
    with np.load(plan_path, allow_pickle=False) as plan:
        if json.loads(str(plan['contract'])) != _plan_contract(config, seed, file_sha256(data / 'geometry.npz')):
            raise ValueError('condition plan contract mismatch')
        for prefix, split, count in (('train', 'development', int(training['steps']) * int(training['batch_size'])),
                                     ('validation', 'validation', int(training['validation_count']))):
            indices, values = plan[f'{prefix}_index'], plan[f'{prefix}_condition']
            if indices.shape != (count,) or values.shape != (count, pairs + 4):
                raise ValueError('condition plan shape mismatch')
            coverage = np.zeros(pairs, dtype=np.int64)
            for start in range(0, count, 50000):
                ix, conditions = indices[start:start + 50000], values[start:start + 50000]
                if (not np.issubdtype(ix.dtype, np.integer) or (ix < 0).any() or (ix >= len(records)).any()
                        or not np.isfinite(conditions).all() or not np.isin(conditions[:, :pairs], (0, 1)).all()
                        or not np.all(conditions[:, :pairs].sum(axis=1) == 1)
                        or not np.all(conditions[:, pairs + 1] == 1)
                        or not np.all(conditions[:, pairs + 2:] == 0) or not np.all(splits[ix] == split)):
                    raise ValueError('condition plan split or encoding invalid')
                band = conditions[:, :pairs].argmax(axis=1)
                frequency = conditions[:, pairs].astype(np.float64)
                low, high = bounds[ix, band, 0], bounds[ix, band, 1]
                if not np.all((low < frequency) & (frequency < high)):
                    raise ValueError('condition lies outside its certified interval')
                for lower_band, intervals in exclusions.items():
                    for low_excluded, high_excluded in intervals:
                        if np.any((band == lower_band - 1) & (frequency >= low_excluded) & (frequency <= high_excluded)):
                            raise ValueError('condition enters a held-out frequency interval')
                coverage += np.bincount(band, minlength=pairs)
            result['splits'][prefix] = {'count': count, 'pair_counts': coverage.tolist()}
    if any(value == 0 for value in result['splits']['train']['pair_counts']):
        raise ValueError('condition plan does not cover every band pair')
    return result


def _flow_objective(config):
    objective = config['training'].get('objective', 'ddpm')
    if objective not in ('ddpm', 'flow_matching'):
        raise ValueError('unknown training objective')
    if objective == 'flow_matching' and (config.get('model_name') == 'conditional_vae_grid'
                                         or config['training'].get('band_loss_weight')):
        raise ValueError('flow requires an unweighted velocity model')
    return objective == 'flow_matching'


def _velocity_loss(model, clean, condition, time_scale, generator=None):
    import torch
    from phc2d.inverse.generative.flow_matching import linear_probability_path, flow_matching_loss

    t = torch.rand(len(clean), generator=generator, device=clean.device)
    noise = torch.randn(clean.shape, generator=generator, device=clean.device, dtype=clean.dtype)
    state, velocity = linear_probability_path(noise, clean, t)
    return flow_matching_loss(model(state, t * time_scale, condition), velocity)


def train(data: Path, config_path: Path, output: Path, *, seed: int, device: str,
          resume: bool = False, condition_plan: Path | None = None, condition_plan_sha256: str | None = None,
          initialize_from: Path | None = None, initialize_sha256: str | None = None) -> dict:
    """Train with certified development conditions, optionally initializing model weights."""
    import torch

    if output.exists() and not resume:
        raise FileExistsError(output)
    if resume and not (output / 'checkpoint_last.pt').is_file():
        raise ValueError('resume requires an existing last checkpoint')
    config = yaml.safe_load(config_path.read_text(encoding='utf8'))
    if (initialize_from is None) != (initialize_sha256 is None):
        raise ValueError('initial checkpoint path and SHA-256 must be provided together')
    if initialize_from is not None and file_sha256(initialize_from) != initialize_sha256:
        raise ValueError('initial checkpoint hash mismatch')
    _check_geometry_config(data, config)
    training = config['training']
    if training.get('precision', 'fp32') != 'fp32':
        raise ValueError('verified training currently supports fp32 precision only')
    is_flow = _flow_objective(config)
    expected_objective = ('fixed_noise_velocity_mse' if is_flow else
                          'vae_mean_latent_bce_logits_plus_final_kl' if config.get('model_name') == 'conditional_vae_grid'
                          else 'fixed_noise_diffusion_mse')
    if training.get('validation_objective', expected_objective) != expected_objective:
        raise ValueError('unsupported validation objective')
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
    elif condition_plan is not None:
        if not condition_plan_sha256 or file_sha256(condition_plan) != condition_plan_sha256:
            raise ValueError('external condition plan hash mismatch')
        with np.load(condition_plan, allow_pickle=False) as plan:
            if json.loads(str(plan['contract'])) != _plan_contract(config, seed, file_sha256(data / 'geometry.npz')):
                raise ValueError('external condition plan contract mismatch')
            train_idx, train_cond = plan['train_index'], plan['train_condition']
            val_idx, val_cond = plan['validation_index'], plan['validation_condition']
        output.mkdir(parents=True)
        shutil.copyfile(condition_plan, output / 'condition_plan.npz')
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
    daughters = replacements = None
    daughter_cfg = training.get('daughter_augmentation')
    if daughter_cfg:
        daughters, replacements = daughter_replacements(
            Path(daughter_cfg['path']), daughter_cfg['sha256'], train_idx, train_cond, masks, records)
        if not np.any(replacements >= 0):
            raise ValueError('daughter augmentation has no eligible training rows')
    torch.manual_seed(seed)
    torch_device = torch.device(device)
    model = _model(config, device)
    is_vae = config.get('model_name') == 'conditional_vae_grid'
    if is_vae and training.get('band_loss_weight'):
        raise ValueError('band loss weighting requires diffusion training')
    scheduler = None if is_vae or is_flow else NoiseScheduler(torch=torch, device=torch_device, **config['diffusion'])
    optimizer = torch.optim.AdamW(model.module.parameters(), lr=float(training['learning_rate']))
    rng = np.random.default_rng(seed + 2)
    history, best, started, start_step, previous_elapsed = [], float('inf'), time.monotonic(), 0, 0.0
    resolved = {'config': config, 'seed': seed, 'device': device,
                'code_commit': os.environ.get('PHC2D_DEPLOYED_GIT_COMMIT'),
                'geometry_sha256': file_sha256(data / 'geometry.npz'),
                'certified_manifest_sha256': file_sha256(data / 'certified_manifest.json'),
                'condition_plan_sha256': file_sha256(output / 'condition_plan.npz')}
    if initialize_from is not None:
        resolved['initial_checkpoint_sha256'] = initialize_sha256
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
        if initialize_from is not None:
            initial = torch.load(initialize_from, map_location=torch_device, weights_only=False)
            source = initial['resolved']
            source_config = source['config']
            if (_flow_objective(source_config) != is_flow or source['seed'] != seed
                    or any(source_config.get(key) != config.get(key) for key in ('model_name', 'model', 'diffusion'))
                    or any(source_config['training'].get(key) != training.get(key)
                           for key in ('num_pairs', 'frequency_condition'))):
                raise ValueError('initial checkpoint model, conditioning, or seed differs')
            model.module.load_state_dict(initial['state_dict'])
        (output / 'config.resolved.yaml').write_text(yaml.safe_dump(resolved, sort_keys=False), encoding='utf8')
        (output / 'run.meta.json').write_text(json.dumps({'experiment_id': config['experiment_id'],
            'code_commit': resolved['code_commit'],
            'source_manifest_sha256': config['dataset_manifest_sha256'], 'geometry_sha256': resolved['geometry_sha256'],
            'condition_plan_sha256': resolved['condition_plan_sha256'], 'seed': seed, 'device': device}, indent=2),
            encoding='utf8')
    losses = []
    for step in range(start_step, steps):
        section = slice(step * batch, (step + 1) * batch)
        images = np.empty((batch, *masks.shape[1:]), dtype=np.uint8)
        for j, index in enumerate(train_idx[section]):
            replacement = -1 if replacements is None else replacements[step * batch + j]
            image = masks[index] if replacement < 0 else daughters[replacement]
            if rng.integers(2):
                image = np.fliplr(image)
            image = np.rot90(image, int(rng.integers(4)))
            images[j] = np.roll(image, (int(rng.integers(image.shape[0])),
                                        int(rng.integers(image.shape[1]))), axis=(0, 1))
        x = torch.as_tensor(images[:, None], dtype=torch.float32, device=torch_device) * 2 - 1
        cond = torch.as_tensor(train_cond[section], device=torch_device)
        if not training.get('frequency_condition', True):
            cond = cond.clone()
            cond[:, pairs:pairs + 2] = 0
        model.module.train()
        if is_flow:
            loss = _velocity_loss(model, x, cond, config['diffusion']['num_train_timesteps'])
        elif is_vae:
            logits, mu, logvar = model.module((x + 1) / 2, cond, logits=True)
            beta = float(training.get('kl_weight', .01)) * min((step + 1) / int(training.get('kl_warmup_steps', 1000)), 1)
            loss = vae_loss(logits, (x + 1) / 2, mu, logvar, beta=beta, from_logits=True)[0]
        else:
            t = torch.randint(scheduler.num_train_timesteps, (batch,), device=torch_device)
            noisy, noise = scheduler.q_sample(x, t)
            prediction = model(noisy, t, cond)
            weight_cfg = training.get('band_loss_weight')
            loss = (diffusion_loss(prediction, noise) if not weight_cfg else
                    weighted_diffusion_loss(prediction, noise, cond, pair=int(weight_cfg['band']),
                                            weight=float(weight_cfg['weight']), num_pairs=pairs))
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
                if not training.get('frequency_condition', True):
                    vc = vc.clone()
                    vc[:, pairs:pairs + 2] = 0
                if is_flow:
                    scale = config['diffusion']['num_train_timesteps']
                    val_losses.append(float(_velocity_loss(model, vx, vc, scale, generator)))
                elif is_vae:
                    logits, mu, logvar = model.module((vx + 1) / 2, vc, sample=False, logits=True)
                    val_losses.append(float(vae_loss(logits, (vx + 1) / 2, mu, logvar,
                        beta=float(training.get('kl_weight', .01)), from_logits=True)[0]))
                else:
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
        if step + 1 in training.get('retain_steps', []):
            temporary = output / f'checkpoint_step_{step + 1}.tmp'
            torch.save(checkpoint, temporary)
            temporary.replace(output / f'checkpoint_step_{step + 1}.pt')
        (output / 'history.json').write_text(json.dumps(history, indent=2), encoding='utf8')
        print(json.dumps(row), flush=True)
    result = {'steps': steps, 'best_validation_loss': best, 'elapsed_s': previous_elapsed + time.monotonic() - started,
              'checkpoint_best_sha256': file_sha256(output / 'checkpoint_best.pt'),
              'condition_plan_sha256': resolved['condition_plan_sha256'], 'seed': seed}
    if torch_device.type == 'cuda':
        result['peak_cuda_allocated_bytes'] = int(torch.cuda.max_memory_allocated(torch_device))
    (output / 'metrics.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def generate(checkpoint_path: Path, output: Path, *, conditions: list[dict], count: int,
             seed: int, device: str, batch_size: int, expected_config: dict | None = None,
             noise_offset: int = 0, variance_type: str = 'posterior',
             guidance_callback=None, guidance_identity: dict | None = None) -> dict:
    """Generate every requested condition with identical noise seeds, without filtering."""
    import torch

    if output.exists():
        raise FileExistsError(output)
    if count < 1 or batch_size < 1 or not conditions or noise_offset < 0 or noise_offset % batch_size:
        raise ValueError('invalid generation request')
    if (guidance_callback is None) != (guidance_identity is None):
        raise ValueError('guidance callback and identity must be provided together')
    if guidance_callback is not None and len(conditions) != 1:
        raise ValueError('guided generation requires exactly one request')
    checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=False)
    saved_commit = checkpoint['resolved'].get('code_commit')
    current_commit = os.environ.get('PHC2D_DEPLOYED_GIT_COMMIT')
    if saved_commit and current_commit and saved_commit != current_commit:
        raise ValueError('sampling code commit differs from training checkpoint')
    config = checkpoint['resolved']['config']
    if expected_config is not None and config != expected_config:
        raise ValueError('sampling config differs from checkpoint config')
    pairs = int(config['training']['num_pairs'])
    frequency_conditioned = config['training'].get('frequency_condition', True)
    for request in conditions:
        band = int(request['lower_band'])
        frequency = request.get('frequency')
        if (not 1 <= band <= pairs or (frequency is None and frequency_conditioned)
                or (frequency is not None and (not np.isfinite(float(frequency)) or float(frequency) < 0))):
            raise ValueError('invalid generation condition')
    model = _model(config, device)
    is_vae = config.get('model_name') == 'conditional_vae_grid'
    is_flow = _flow_objective(config)
    if (is_vae or is_flow) and guidance_callback is not None:
        raise ValueError('x0 guidance requires a diffusion checkpoint')
    if variance_type not in {'posterior', 'posterior_mean'} or ((is_vae or is_flow) and variance_type != 'posterior'):
        raise ValueError('unsupported sampling variance for checkpoint model')
    model.module.load_state_dict(checkpoint['state_dict'])
    model.module.eval()
    scheduler = None if is_vae or is_flow else NoiseScheduler(torch=torch, device=device, **config['diffusion'])
    output.mkdir(parents=True)
    reports = []
    with torch.no_grad():
        for i, request in enumerate(conditions):
            band = int(request['lower_band'])
            samples = []
            for start in range(0, count, batch_size):
                size = min(batch_size, count - start)
                condition = torch.zeros((size, pairs + 4), device=device)
                condition[:, band - 1] = 1
                if frequency_conditioned:
                    condition[:, pairs] = float(request['frequency'])
                    condition[:, pairs + 1] = 1
                if is_flow:
                    from phc2d.inverse.generative.flow_matching import euler_sample
                    scale = config['diffusion']['num_train_timesteps']
                    values = euler_sample(
                        lambda x, t, c: model(x, t * scale, c),
                        shape=(size, *config['model']['input_shape']), condition=condition,
                        steps=config['flow_steps'], seed=seed + noise_offset + start, device=device)
                elif is_vae:
                    generator = torch.Generator(device=device).manual_seed(seed + noise_offset + start)
                    latent = torch.randn((size, model.module.latent_dim), generator=generator, device=device)
                    values = model.module.decode(latent, condition)
                else:
                    values = DiffusionSampler(scheduler).sample(model=model, condition=condition,
                        num_samples=size, seed=seed + noise_offset + start, device=device, clip_x0=True,
                        variance_type=variance_type, guidance_callback=guidance_callback)
                samples.append(values[:, 0].cpu().numpy())
            raw = np.concatenate(samples)
            if not np.isfinite(raw).all():
                raise ValueError('nonfinite generated output')
            path = output / f'condition_{i:02d}.npz'
            np.savez_compressed(path, raw=raw, binary_mask=(raw > (.5 if is_vae else 0)).astype(np.uint8))
            reports.append({'condition': request, 'count': count, 'seed': seed,
                            'file': path.name, 'sha256': file_sha256(path)})
    result = {'checkpoint_sha256': file_sha256(checkpoint_path), 'seed': seed,
              'training_seed': checkpoint['resolved']['seed'],
              'code_commit': checkpoint['resolved'].get('code_commit'),
              'noise_offset': noise_offset, 'batch_size': batch_size,
              'noise_ids': list(range(noise_offset, noise_offset + count)),
              'shared_noise_across_conditions': True, 'filtering': False, 'conditions': reports}
    if is_flow:
        result.update(objective='flow_matching', flow_steps=config['flow_steps'])
    elif not is_vae:
        result['variance_type'] = variance_type
    if guidance_identity is not None:
        result['guidance'] = guidance_identity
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
    fit.add_argument('--condition-plan', type=Path)
    fit.add_argument('--condition-plan-sha256')
    plan = sub.add_parser('plan')
    for name in ('data', 'config', 'output'):
        plan.add_argument(f'--{name}', type=Path, required=True)
    plan.add_argument('--seed', type=int, required=True)
    audit = sub.add_parser('audit-plan')
    for name in ('data', 'config', 'plan', 'output'):
        audit.add_argument(f'--{name}', type=Path, required=True)
    audit.add_argument('--seed', type=int, required=True)
    audit.add_argument('--sha256', required=True)
    gen = sub.add_parser('generate')
    for name in ('checkpoint', 'config', 'output'):
        gen.add_argument(f'--{name}', type=Path, required=True)
    gen.add_argument('--seed', type=int, required=True)
    gen.add_argument('--device', default='cuda')
    gen.add_argument('--batch-size', type=int, default=16)
    gen.add_argument('--noise-offset', type=int, default=0)
    gen.add_argument('--request-set', choices=('first', 'main', 'reserved', 'all'), default='first')
    args = parser.parse_args()
    if args.command == 'plan':
        print(json.dumps({'condition_plan_sha256': create_condition_plan(args.data, args.config, args.output, seed=args.seed)}))
    elif args.command == 'audit-plan':
        result = audit_condition_plan(args.data, args.config, args.plan, seed=args.seed, expected_sha256=args.sha256)
        if args.output.exists():
            raise FileExistsError(args.output)
        args.output.write_text(json.dumps(result, indent=2), encoding='utf8')
        print(json.dumps(result))
    elif args.command == 'train':
        print(json.dumps(train(args.data, args.config, args.output, seed=args.seed,
                               device=args.device, resume=args.resume, condition_plan=args.condition_plan,
                               condition_plan_sha256=args.condition_plan_sha256)))
    else:
        config = yaml.safe_load(args.config.read_text(encoding='utf8'))
        print(json.dumps(generate(args.checkpoint, args.output, conditions=evaluation_requests(config, args.request_set),
                                  count=config['evaluation']['raw_candidates_per_condition'], seed=args.seed,
                                  device=args.device, batch_size=args.batch_size, expected_config=config,
                                  noise_offset=args.noise_offset)))


if __name__ == '__main__':
    main()
