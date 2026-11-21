"""Compare active search and random acquisition on frozen hidden MPB labels."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.models.band_cnn import build_lifted_cnn
from phc2d.models.full_cell_convnext import build_convnext_band_v1


def weighted_edge_loss(prediction, labels, *, targets, positive_weight: float = 1.,
                       target_band_weight: float = 1.):
    """Weight observed target hits and target-band errors without hidden labels."""
    import torch

    if positive_weight < 1 or target_band_weight < 1:
        raise ValueError('loss weights must be at least one')
    weights = torch.ones_like(labels[..., :1])
    for band in sorted({band for band, _ in targets}):
        hits = torch.zeros(labels.shape[0], dtype=torch.bool, device=labels.device)
        for _, frequency in (target for target in targets if target[0] == band):
            hits |= (labels[:, band - 1, 0] < frequency) & (frequency < labels[:, band - 1, 1])
        weights[:, band - 1, 0] = target_band_weight * torch.where(
            hits, positive_weight, 1.)
    return (((prediction - labels) ** 2) * weights).sum() / (weights.sum() * labels.shape[-1])


def select_candidates(predictions, available, *, strategy, batch_size, rng, targets):
    """Choose candidates using predictions and RNG, never hidden labels."""
    predictions = np.asarray(predictions)
    available = np.asarray(available, dtype=np.int64)
    if predictions.ndim != 4 or predictions.shape[-1] != 2 or len(available) < batch_size:
        raise ValueError("invalid ensemble predictions or candidate pool")
    if strategy == "random":
        return rng.choice(available, size=batch_size, replace=False)
    margins = np.stack([np.minimum(frequency - predictions[:, :, band - 1, 0],
                                   predictions[:, :, band - 1, 1] - frequency)
                        for band, frequency in targets], axis=-1)
    mean = margins.mean(axis=0).max(axis=-1)
    uncertainty = margins.std(axis=0).max(axis=-1)
    if strategy == "uncertainty":
        return available[np.argsort(-uncertainty[available], kind="stable")[:batch_size]]
    if strategy != "target" or batch_size % 4:
        raise ValueError("target strategy requires a batch size divisible by four")
    promising = available[np.argsort(-mean[available], kind="stable")[:batch_size // 2]]
    remaining = available[~np.isin(available, promising)]
    uncertain = remaining[np.argsort(-uncertainty[remaining], kind="stable")[:batch_size // 4]]
    remaining = remaining[~np.isin(remaining, uncertain)]
    exploration = rng.choice(remaining, size=batch_size // 4, replace=False)
    return np.concatenate([promising, uncertain, exploration])


def run(data: Path, output: Path, *, strategy: str, seed: int, rounds: int = 3,
        batch_size: int = 64, epochs: int = 15, device: str = "cuda",
        model_kind: str = "lifted_cnn", targets: list[tuple[int, float]] | None = None,
        positive_weight: float = 1., target_band_weight: float = 1.) -> dict:
    import torch
    import torch.nn.functional as functional

    if output.exists():
        raise FileExistsError(output)
    if model_kind not in ("lifted_cnn", "convnext"):
        raise ValueError("unsupported predictor model")
    manifest = json.loads((data / "manifest.json").read_text(encoding="utf8"))
    if file_sha256(data / "pool.npz") != manifest["pool_sha256"]:
        raise ValueError("pool hash mismatch")
    with np.load(data / "pool.npz") as p:
        masks = p["binary_mask"]
        labels = np.stack([p["lower"], p["upper"]], axis=-1).astype(np.float32)
        split = p["split"]
        source_rows = p["source_row"]
        sources = p["source"] if "source" in p else np.full(len(split), "F50")
    initial = np.flatnonzero(split == "initial")
    pool = np.flatnonzero(split == "pool")
    validation = np.flatnonzero(split == "validation")
    if len(pool) < rounds * batch_size or not len(initial) or not len(validation):
        raise ValueError("insufficient disjoint pool")
    rng = np.random.default_rng(seed)
    targets = targets if targets is not None else [(3, .46), (3, .49), (4, .57)]
    if not targets or any(band < 1 or band > labels.shape[1] or not np.isfinite(freq)
                          for band, freq in targets):
        raise ValueError("invalid acquisition targets")
    x = torch.from_numpy(masks.astype(np.float32)).unsqueeze(1)
    x = functional.avg_pool2d(x, 2)
    y = torch.from_numpy(labels)
    chosen = initial.copy()
    available = pool.copy()
    output.mkdir(parents=True)
    history = []
    for round_index in range(rounds):
        predictions = []
        for member in range(3):
            torch.manual_seed(seed + member)
            if model_kind == "lifted_cnn":
                model = build_lifted_cnn(input_shape=(1, *x.shape[-2:]),
                                         output_shape=labels.shape[1:], channels=32)
                for layer in model.modules():
                    if isinstance(layer, torch.nn.Conv2d):
                        layer.padding_mode = "circular"
            else:
                model = build_convnext_band_v1(input_shape=(1, *x.shape[-2:]),
                    output_shape=labels.shape[1:], stage_dims=(24, 48, 96), stage_depths=(1, 1, 2),
                    stem_stride=2, drop_path=0., dropout=0.)
            model = model.to(device)
            optimizer = torch.optim.AdamW(model.parameters(), lr=.001, weight_decay=.00001)
            generator = torch.Generator().manual_seed(seed + round_index * 100 + member)
            loader = torch.utils.data.DataLoader(torch.utils.data.TensorDataset(x[chosen], y[chosen]),
                                                batch_size=64, shuffle=True, generator=generator)
            model.train()
            for _ in range(epochs):
                for images, edges in loader:
                    optimizer.zero_grad(set_to_none=True)
                    predicted, truth = model(images.to(device)), edges.to(device)
                    loss = weighted_edge_loss(predicted, truth, targets=targets,
                                              positive_weight=positive_weight, target_band_weight=target_band_weight)
                    loss.backward()
                    optimizer.step()
            model.eval()
            chunks = []
            with torch.no_grad():
                for images in x.split(128):
                    chunks.append(model(images.to(device)).cpu().numpy())
            predictions.append(np.concatenate(chunks))
            torch.save(model.state_dict(), output / f"round_{round_index + 1:02d}_member_{member}.pt")
        predictions = np.stack(predictions)
        np.savez_compressed(output / f"round_{round_index + 1:02d}_predictions.npz",
                            predictions=predictions, available=available)
        selected = select_candidates(predictions, available, strategy=strategy,
                                     batch_size=batch_size, rng=rng, targets=targets)
        validation_mae = np.abs(predictions.mean(axis=0)[validation] - labels[validation]).mean(axis=0)
        hits = {f"b{band}_{frequency:.2f}": int(np.sum(
                    (labels[selected, band - 1, 0] < frequency)
                    & (frequency < labels[selected, band - 1, 1])))
                for band, frequency in targets}
        record = {"round": round_index + 1, "training_count_before": len(chosen),
                  "selected_pool_indices": selected.tolist(), "selected_source_rows": source_rows[selected].tolist(),
                  "selected_sources": sources[selected].tolist(),
                  "target_hits_81_point": hits, "validation_edge_mae": validation_mae.tolist()}
        history.append(record)
        chosen = np.concatenate([chosen, selected])
        available = available[~np.isin(available, selected)]
        (output / "history.json").write_text(json.dumps(history, indent=2), encoding="utf8")
        print(json.dumps(record), flush=True)
    result = {"strategy": strategy, "seed": seed, "rounds": rounds, "batch_size": batch_size,
              "model_kind": model_kind,
              "epochs": epochs, "targets": targets, "positive_weight": positive_weight,
              "target_band_weight": target_band_weight, "pool_sha256": manifest["pool_sha256"], "history": history,
              "label_scope": manifest["geometry"]}
    (output / "results.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--strategy", choices=("random", "uncertainty", "target"), required=True)
    parser.add_argument("--seed", type=int, default=20261121)
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--model-kind", choices=("lifted_cnn", "convnext"), default="lifted_cnn")
    parser.add_argument("--target", action="append", help="one-based pair:frequency; repeat for multiple targets")
    parser.add_argument("--positive-weight", type=float, default=1.)
    parser.add_argument("--target-band-weight", type=float, default=1.)
    args = parser.parse_args()
    targets = [(int(item.split(':')[0]), float(item.split(':')[1])) for item in args.target] if args.target else None
    run(args.data, args.output, strategy=args.strategy, seed=args.seed, rounds=args.rounds,
        batch_size=args.batch_size, epochs=args.epochs, device=args.device, model_kind=args.model_kind,
        targets=targets, positive_weight=args.positive_weight, target_band_weight=args.target_band_weight)


if __name__ == "__main__":
    main()
