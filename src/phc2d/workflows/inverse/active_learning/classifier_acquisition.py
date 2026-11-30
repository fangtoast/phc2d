"""Freeze target-classifier and random acquisitions before physical queries."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.inverse.search.acquisition import select_by_probability as select
from phc2d.models.band.convnext import build_convnext_band_v1


def prepare(pool: Path, checkpoints: tuple[Path, ...], output: Path, *, seed: int,
            batch_size: int, device: str = 'cuda') -> dict:
    import torch
    import torch.nn.functional as functional

    if output.exists():
        raise FileExistsError(output)
    if not checkpoints or batch_size < 4 or batch_size % 4:
        raise ValueError('checkpoints and a batch size divisible by four required')
    source = json.loads((pool / 'manifest.json').read_text(encoding='utf8'))
    if file_sha256(pool / 'candidates.npz') != source['candidate_sha256']:
        raise ValueError('candidate pool hash mismatch')
    with np.load(pool / 'candidates.npz') as z:
        masks = z['binary_mask']
    if len(masks) < batch_size or len(source['candidates']) != len(masks):
        raise ValueError('insufficient candidates')
    x = functional.avg_pool2d(torch.from_numpy(masks.astype(np.float32)).unsqueeze(1), 2)
    predictions = []
    for checkpoint in checkpoints:
        model = build_convnext_band_v1(input_shape=(1, *x.shape[-2:]), output_shape=(1, 1),
            stage_dims=(24, 48, 96), stage_depths=(1, 1, 2), stem_stride=2, drop_path=0., dropout=0.)
        model.load_state_dict(torch.load(checkpoint, map_location='cpu', weights_only=True))
        model = model.to(device).eval(); pieces = []
        with torch.no_grad():
            for images in x.split(128):
                pieces.append(torch.sigmoid(model(images.to(device))).cpu().numpy().reshape(-1))
        predictions.append(np.concatenate(pieces))
    probabilities = np.stack(predictions)
    available = np.arange(len(masks))
    random = select(probabilities, available, strategy='random', batch_size=batch_size,
                    rng=np.random.default_rng(seed))
    target = select(probabilities, available, strategy='target', batch_size=batch_size,
                    rng=np.random.default_rng(seed + 1))
    union = np.union1d(random, target)
    output.mkdir(parents=True)
    np.savez_compressed(output / 'selected.npz', binary_mask=masks[union], pool_index=union)
    np.savez_compressed(output / 'predictions.npz', probabilities=probabilities)
    summary = {'pool_sha256': source['candidate_sha256'], 'pool_manifest_sha256': file_sha256(pool / 'manifest.json'),
               'checkpoint_sha256': [file_sha256(p) for p in checkpoints], 'seed': seed,
               'batch_size_per_arm': batch_size, 'random': random.tolist(), 'target': target.tolist(),
               'union_pool_indices': union.tolist(), 'selected_sha256': file_sha256(output / 'selected.npz'),
               'predictions_sha256': file_sha256(output / 'predictions.npz')}
    (output / 'selection.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pool', type=Path, required=True)
    parser.add_argument('--checkpoint', type=Path, action='append', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--batch-size', type=int, default=64)
    parser.add_argument('--device', default='cuda')
    args = parser.parse_args()
    result = prepare(args.pool, tuple(args.checkpoint), args.output, seed=args.seed,
                     batch_size=args.batch_size, device=args.device)
    print(json.dumps({'random': len(result['random']), 'target': len(result['target']),
                      'unique_queries': len(result['union_pool_indices'])}))


if __name__ == '__main__':
    main()
