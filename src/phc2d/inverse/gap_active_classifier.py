"""Compare target-hit classification and random selection on frozen labels."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.models.band_cnn import build_lifted_cnn
from phc2d.models.full_cell_convnext import build_convnext_band_v1


def select(probabilities, available, *, strategy, batch_size, rng):
    """Select without access to labels; retain random exploration for target."""
    probabilities = np.asarray(probabilities)
    available = np.asarray(available, dtype=np.int64)
    if probabilities.ndim != 2 or len(available) < batch_size or batch_size < 1:
        raise ValueError('invalid acquisition inputs')
    if strategy == 'random':
        return rng.choice(available, size=batch_size, replace=False)
    mean, uncertainty = probabilities.mean(axis=0), probabilities.std(axis=0)
    if strategy == 'uncertainty':
        return available[np.argsort(-uncertainty[available], kind='stable')[:batch_size]]
    if strategy != 'target' or batch_size % 4:
        raise ValueError('invalid target acquisition batch')
    promising = available[np.argsort(-mean[available], kind='stable')[:batch_size // 2]]
    rest = available[~np.isin(available, promising)]
    uncertain = rest[np.argsort(-uncertainty[rest], kind='stable')[:batch_size // 4]]
    rest = rest[~np.isin(rest, uncertain)]
    return np.concatenate((promising, uncertain, rng.choice(rest, size=batch_size // 4, replace=False)))


def run(data: Path, output: Path, *, strategy: str, seed: int, band: int, frequency: float | None,
        rounds: int = 3, batch_size: int = 64, epochs: int = 15, positive_weight: float = 10.,
        device: str = 'cuda', model_kind: str = 'convnext', target_mode: str = 'frequency') -> dict:
    import torch
    import torch.nn.functional as functional

    if output.exists():
        raise FileExistsError(output)
    if model_kind not in ('lifted_cnn', 'convnext'):
        raise ValueError('unsupported predictor model')
    manifest = json.loads((data / 'manifest.json').read_text(encoding='utf8'))
    if file_sha256(data / 'pool.npz') != manifest['pool_sha256']:
        raise ValueError('pool hash mismatch')
    with np.load(data / 'pool.npz') as pool:
        masks, lower, upper, split = pool['binary_mask'], pool['lower'], pool['upper'], pool['split']
        groups = pool['group']
    if (band < 1 or band > lower.shape[1] or positive_weight <= 0
            or target_mode not in ('frequency', 'positive_gap')
            or (target_mode == 'frequency' and (frequency is None or not np.isfinite(frequency)))):
        raise ValueError('invalid target')
    group_splits = {}
    for group, part in zip(groups, split):
        if group in group_splits and group_splits[group] != part:
            raise ValueError('lineage group crosses classifier splits')
        group_splits[group] = part
    initial, available = np.flatnonzero(split == 'initial'), np.flatnonzero(split == 'pool')
    validation = np.flatnonzero(split == 'validation')
    if not len(initial) or not len(validation) or len(available) < rounds * batch_size:
        raise ValueError('insufficient disjoint pool')
    if target_mode == 'positive_gap':
        truth = (lower[:, band - 1] < upper[:, band - 1]).astype(np.float32)
    else:
        truth = ((lower[:, band - 1] < frequency) & (frequency < upper[:, band - 1])).astype(np.float32)
    x = functional.avg_pool2d(torch.from_numpy(masks.astype(np.float32)).unsqueeze(1), 2)
    y = torch.from_numpy(truth).unsqueeze(1)
    rng = np.random.default_rng(seed)
    chosen, history = initial.copy(), []
    output.mkdir(parents=True)
    for round_index in range(rounds):
        predictions = []
        for member in range(3):
            torch.manual_seed(seed + member)
            if model_kind == 'lifted_cnn':
                model = build_lifted_cnn(input_shape=(1, *x.shape[-2:]), output_shape=(1,), channels=32)
                for layer in model.modules():
                    if isinstance(layer, torch.nn.Conv2d):
                        layer.padding_mode = 'circular'
            else:
                model = build_convnext_band_v1(input_shape=(1, *x.shape[-2:]), output_shape=(1, 1),
                    stage_dims=(24, 48, 96), stage_depths=(1, 1, 2), stem_stride=2,
                    drop_path=0., dropout=0.)
            model = model.to(device)
            optimizer = torch.optim.AdamW(model.parameters(), lr=.001, weight_decay=.00001)
            generator = torch.Generator().manual_seed(seed + round_index * 100 + member)
            loader = torch.utils.data.DataLoader(torch.utils.data.TensorDataset(x[chosen], y[chosen]),
                                                batch_size=64, shuffle=True, generator=generator)
            model.train()
            for _ in range(epochs):
                for images, target in loader:
                    optimizer.zero_grad(set_to_none=True)
                    logits = model(images.to(device)).reshape(-1, 1)
                    loss = functional.binary_cross_entropy_with_logits(logits, target.to(device),
                        pos_weight=torch.tensor(positive_weight, device=device))
                    loss.backward(); optimizer.step()
            model.eval(); chunks = []
            with torch.no_grad():
                for images in x.split(128):
                    chunks.append(torch.sigmoid(model(images.to(device))).cpu().numpy().reshape(-1))
            predictions.append(np.concatenate(chunks))
            torch.save(model.state_dict(), output / f'round_{round_index + 1:02d}_member_{member}.pt')
        predictions = np.stack(predictions)
        np.savez_compressed(output / f'round_{round_index + 1:02d}_predictions.npz',
                            probabilities=predictions, available=available)
        selected = select(predictions, available, strategy=strategy, batch_size=batch_size, rng=rng)
        p = predictions.mean(axis=0)[validation] >= .5
        t = truth[validation].astype(bool)
        row = {'round': round_index + 1, 'training_count_before': len(chosen),
               'selected_pool_indices': selected.tolist(), 'coarse_hits': int(truth[selected].sum()),
               'validation_true_positive': int((p & t).sum()), 'validation_false_positive': int((p & ~t).sum()),
               'validation_actual_positive': int(t.sum()), 'validation_groups': int(len(set(groups[validation])))}
        history.append(row); chosen = np.concatenate((chosen, selected)); available = available[~np.isin(available, selected)]
        print(json.dumps(row), flush=True)
    result = {'strategy': strategy, 'seed': seed, 'rounds': rounds, 'batch_size': batch_size,
              'epochs': epochs, 'targets': [[band, frequency]], 'positive_weight': positive_weight,
              'pool_sha256': manifest['pool_sha256'], 'history': history,
              'label_scope': manifest['geometry'], 'classifier': 'target_hit' if target_mode == 'frequency' else 'positive_gap',
              'target_mode': target_mode, 'model_kind': model_kind}
    (output / 'results.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('data', 'output'):
        parser.add_argument(f'--{name}', type=Path, required=True)
    parser.add_argument('--strategy', choices=('random', 'uncertainty', 'target'), required=True)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--band', type=int, required=True)
    parser.add_argument('--frequency', type=float)
    parser.add_argument('--target-mode', choices=('frequency', 'positive_gap'), default='frequency')
    parser.add_argument('--rounds', type=int, default=3)
    parser.add_argument('--batch-size', type=int, default=64)
    parser.add_argument('--epochs', type=int, default=15)
    parser.add_argument('--positive-weight', type=float, default=10.)
    parser.add_argument('--device', default='cuda')
    parser.add_argument('--model-kind', choices=('lifted_cnn', 'convnext'), default='convnext')
    args = parser.parse_args()
    run(args.data, args.output, strategy=args.strategy, seed=args.seed, band=args.band,
        frequency=args.frequency, rounds=args.rounds, batch_size=args.batch_size,
        epochs=args.epochs, positive_weight=args.positive_weight, device=args.device,
        model_kind=args.model_kind, target_mode=args.target_mode)


if __name__ == '__main__':
    main()
