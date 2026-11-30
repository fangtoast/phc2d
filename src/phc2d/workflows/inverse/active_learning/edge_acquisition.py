"""Freeze multi-frequency band-edge acquisitions before physical queries.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.inverse.search.acquisition import select_by_edge as select_candidates
from phc2d.models.band.cnn import build_lifted_cnn
from phc2d.models.band.convnext import build_convnext_band_v1


def prepare(pool: Path, training_data: Path, model_run: Path, output: Path, *,
            band: int, frequencies: tuple[float, ...], seed: int, batch_size: int,
            round_index: int = 1, device: str = 'cuda') -> dict:
    """Use one frozen ensemble for all frequencies and a shared random baseline."""
    import torch
    import torch.nn.functional as functional

    if output.exists():
        raise FileExistsError(output)
    if not frequencies or len(set(frequencies)) != len(frequencies) or not np.isfinite(frequencies).all():
        raise ValueError('frequencies must be finite and unique')
    if batch_size < 4 or batch_size % 4 or round_index < 1:
        raise ValueError('batch size must be divisible by four and round positive')
    source = json.loads((pool / 'manifest.json').read_text(encoding='utf8'))
    train = json.loads((training_data / 'manifest.json').read_text(encoding='utf8'))
    run = json.loads((model_run / 'results.json').read_text(encoding='utf8'))
    if (file_sha256(pool / 'candidates.npz') != source['candidate_sha256']
            or file_sha256(training_data / 'pool.npz') != train['pool_sha256']
            or run['pool_sha256'] != train['pool_sha256'] or run['model_kind'] not in ('lifted_cnn', 'convnext')
            or round_index > run['rounds']):
        raise ValueError('pool, training data, or model identity mismatch')
    with np.load(pool / 'candidates.npz') as z:
        masks = z['binary_mask']
    with np.load(training_data / 'pool.npz') as z:
        shape, band_count = z['binary_mask'].shape[1:], z['lower'].shape[1]
        if z['upper'].shape != z['lower'].shape:
            raise ValueError('training band-edge shapes differ')
    if (masks.ndim != 3 or masks.shape[1:] != shape or len(masks) < batch_size
            or len(source['candidates']) != len(masks) or not 1 <= band <= band_count):
        raise ValueError('candidate shape, count, or band is invalid')
    x = functional.avg_pool2d(torch.from_numpy(masks.astype(np.float32)).unsqueeze(1), 2)
    checkpoints = [model_run / f'round_{round_index:02d}_member_{i}.pt' for i in range(3)]
    predictions = []
    for checkpoint in checkpoints:
        if run['model_kind'] == 'lifted_cnn':
            model = build_lifted_cnn(input_shape=(1, *x.shape[-2:]), output_shape=(band_count, 2), channels=32)
            for layer in model.modules():
                if isinstance(layer, torch.nn.Conv2d):
                    layer.padding_mode = 'circular'
        else:
            model = build_convnext_band_v1(input_shape=(1, *x.shape[-2:]), output_shape=(band_count, 2),
                stage_dims=(24, 48, 96), stage_depths=(1, 1, 2), stem_stride=2, drop_path=0., dropout=0.)
        model.load_state_dict(torch.load(checkpoint, map_location='cpu', weights_only=True))
        model = model.to(device).eval()
        with torch.no_grad():
            predictions.append(np.concatenate([model(images.to(device)).cpu().numpy() for images in x.split(128)]))
    predicted = np.stack(predictions)
    if not np.isfinite(predicted).all():
        raise ValueError('non-finite band-edge predictions')
    available = np.arange(len(masks))
    arms = {'random': select_candidates(predicted, available, strategy='random', batch_size=batch_size,
                                         rng=np.random.default_rng(seed), targets=[(band, frequencies[0])])}
    for i, frequency in enumerate(frequencies):
        arms[f'target_{i}'] = select_candidates(predicted, available, strategy='target', batch_size=batch_size,
            rng=np.random.default_rng(seed + 1), targets=[(band, frequency)])
    union = np.unique(np.concatenate(list(arms.values())))
    output.mkdir(parents=True)
    np.savez_compressed(output / 'selected.npz', binary_mask=masks[union], pool_index=union)
    np.savez_compressed(output / 'predictions.npz', predictions=predicted)
    result = {'query_only': True, 'pool_sha256': source['candidate_sha256'],
              'pool_manifest_sha256': file_sha256(pool / 'manifest.json'),
              'training_pool_sha256': train['pool_sha256'], 'model_results_sha256': file_sha256(model_run / 'results.json'),
              'checkpoint_sha256': [file_sha256(p) for p in checkpoints], 'round_index': round_index,
              'model_kind': run['model_kind'],
              'seed': seed, 'batch_size_per_arm': batch_size, 'band': band, 'frequencies': list(frequencies),
              'arms': {name: indices.tolist() for name, indices in arms.items()},
              'union_pool_indices': union.tolist(), 'selected_sha256': file_sha256(output / 'selected.npz'),
              'predictions_sha256': file_sha256(output / 'predictions.npz')}
    (output / 'selection.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('pool', 'training-data', 'model-run', 'output'):
        parser.add_argument(f'--{name}', type=Path, required=True)
    parser.add_argument('--band', type=int, required=True)
    parser.add_argument('--frequency', type=float, action='append', required=True)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--batch-size', type=int, default=64)
    parser.add_argument('--round', type=int, default=1)
    parser.add_argument('--device', default='cuda')
    args = parser.parse_args()
    result = prepare(args.pool, args.training_data, args.model_run, args.output, band=args.band,
                     frequencies=tuple(args.frequency), seed=args.seed, batch_size=args.batch_size,
                     round_index=args.round, device=args.device)
    print(json.dumps({'arms': {k: len(v) for k, v in result['arms'].items()},
                      'unique_queries': len(result['union_pool_indices'])}))


if __name__ == '__main__':
    main()
