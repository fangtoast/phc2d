"""Train and sample an unconditional periodic DDPM for the inverse pilot.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from phc2d.inverse.generative.diffusion import DiffusionModel, DiffusionSampler, NoiseScheduler, diffusion_loss


def _load_data(path: Path, family: str | None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    with np.load(path, allow_pickle=False) as data:
        key = "binary_mask" if "binary_mask" in data else "masks"
        masks = np.asarray(data[key])
        if masks.ndim != 3 or not np.isin(masks, (0, 1)).all():
            raise ValueError("dataset must contain binary masks of shape [N,H,W]")
        if "idx_train" in data:
            train = np.asarray(data["idx_train"], dtype=np.int64)
            val = np.asarray(data["idx_val"], dtype=np.int64)
        else:
            split = data["split"].astype(str)
            train = np.flatnonzero(split == "train")
            val = np.flatnonzero(np.isin(split, ("val", "validation")))
        if family:
            family_key = "family_id" if "family_id" in data else "family"
            names = data[family_key].astype(str)
            train = train[names[train] == family]
            val = val[names[val] == family]
    if not len(train) or not len(val):
        raise ValueError("training and validation splits must both be nonempty")
    if np.intersect1d(train, val).size:
        raise ValueError("training and validation splits overlap")
    return masks, train, val


def _components(config: dict[str, Any], device: Any) -> tuple[Any, Any]:
    import torch

    model = DiffusionModel({"model_name": "periodic_conditional_ddpm_grid", "model_params": config["model"]}).to(device)
    scheduler = NoiseScheduler(device=device, torch=torch, **config["diffusion"])
    return model, scheduler


def train(config_path: Path, data_path: Path, output: Path, family: str | None = None, *, resume: bool = False) -> Path:
    import torch
    from torch.utils.data import DataLoader, TensorDataset

    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    masks, train_indices, val_indices = _load_data(data_path, family)
    if tuple(masks.shape[1:]) != tuple(config["model"]["input_shape"][1:]):
        raise ValueError("dataset shape does not match model input shape")
    output.mkdir(parents=True, exist_ok=resume)
    seed = int(config["training"]["seed"])
    torch.manual_seed(seed)
    device = torch.device(config["training"].get("device", "cuda" if torch.cuda.is_available() else "cpu"))
    model, scheduler = _components(config, device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=float(config["training"]["learning_rate"]))
    generator = torch.Generator().manual_seed(seed)
    tensors = torch.from_numpy(masks.astype(np.float32) * 2.0 - 1.0).unsqueeze(1)
    train_loader = DataLoader(TensorDataset(tensors[train_indices]), batch_size=int(config["training"]["batch_size"]), shuffle=True, generator=generator)
    val_loader = DataLoader(TensorDataset(tensors[val_indices]), batch_size=int(config["training"]["batch_size"]))
    best = float("inf")
    rows = []
    data_hash = hashlib.sha256(data_path.read_bytes()).hexdigest()
    start_epoch = 0
    if resume:
        saved = torch.load(output / "checkpoint_last.pt", map_location=device, weights_only=False)
        if saved["config"] != config or saved["dataset_sha256"] != data_hash or saved["family"] != family:
            raise ValueError("resume config, data, or family does not match checkpoint")
        model.module.load_state_dict(saved["state_dict"])
        optimizer.load_state_dict(saved["optimizer_state"])
        torch.set_rng_state(saved["torch_rng_state"].cpu())
        generator.set_state(saved["loader_rng_state"].cpu())
        if device.type == "cuda" and saved["cuda_rng_state"] is not None:
            torch.cuda.set_rng_state_all(saved["cuda_rng_state"])
        start_epoch = int(saved["epoch"])
        rows = saved["history"]
        if len(rows) != start_epoch:
            raise ValueError("history and checkpoint epoch do not match")
        best = min(float(row["val_loss"]) for row in rows)
    (output / "config.resolved.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    (output / "run.meta.json").write_text(json.dumps({"dataset_sha256": data_hash, "dataset_path": str(data_path), "family": family, "seed": seed, "device": str(device)}, indent=2), encoding="utf-8")
    for epoch in range(start_epoch, int(config["training"]["epochs"])):
        model.module.train()
        total, count = 0.0, 0
        for (batch,) in train_loader:
            batch = batch.to(device)
            t = torch.randint(scheduler.num_train_timesteps, (len(batch),), device=device)
            noisy, noise = scheduler.q_sample(batch, t)
            condition = torch.zeros((len(batch), int(config["model"]["condition_dim"])), device=device)
            loss = diffusion_loss(model(noisy, t, condition), noise)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            total += float(loss.detach()) * len(batch)
            count += len(batch)
        model.module.eval()
        validation_rng = torch.Generator(device=str(device)).manual_seed(seed + 1)
        val_total, val_count = 0.0, 0
        with torch.no_grad():
            for (batch,) in val_loader:
                batch = batch.to(device)
                t = torch.randint(scheduler.num_train_timesteps, (len(batch),), device=device, generator=validation_rng)
                noise = torch.randn(batch.shape, device=device, generator=validation_rng)
                noisy, _ = scheduler.q_sample(batch, t, noise)
                condition = torch.zeros((len(batch), int(config["model"]["condition_dim"])), device=device)
                loss = diffusion_loss(model(noisy, t, condition), noise)
                val_total += float(loss) * len(batch)
                val_count += len(batch)
        validation_loss = val_total / val_count
        rows.append({"epoch": epoch + 1, "train_loss": total / count, "val_loss": validation_loss})
        payload = {"state_dict": model.module.state_dict(), "optimizer_state": optimizer.state_dict(), "config": config, "epoch": epoch + 1, "validation_loss": validation_loss, "history": rows, "dataset_sha256": data_hash, "family": family, "torch_rng_state": torch.get_rng_state(), "loader_rng_state": generator.get_state(), "cuda_rng_state": torch.cuda.get_rng_state_all() if torch.cuda.is_available() else None, "scheduler_implementation": "cosine_alpha_bar_v1" if config["diffusion"].get("schedule", "linear") == "cosine" else "linear_beta_v1"}
        if validation_loss < best:
            best = validation_loss
            torch.save(payload, output / "checkpoint_best.tmp")
            (output / "checkpoint_best.tmp").replace(output / "checkpoint_best.pt")
        torch.save(payload, output / "checkpoint_last.tmp")
        (output / "checkpoint_last.tmp").replace(output / "checkpoint_last.pt")
        with (output / "history.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=["epoch", "train_loss", "val_loss"])
            writer.writeheader()
            writer.writerows(rows)
        print(json.dumps(rows[-1]), flush=True)
    (output / "metrics.json").write_text(json.dumps({"best_validation_loss": best, "epochs_completed": len(rows)}, indent=2), encoding="utf-8")
    return output / "checkpoint_best.pt"


def sample(checkpoint: Path, output: Path, count: int, seed: int, device_name: str | None, *, batch_size: int = 8,
           clip_x0: bool = False, variance_type: str = "fixed_large") -> None:
    import torch

    device = torch.device(device_name or ("cuda" if torch.cuda.is_available() else "cpu"))
    saved = torch.load(checkpoint, map_location=device, weights_only=False)
    config = saved["config"]
    model, scheduler = _components(config, device)
    model.module.load_state_dict(saved["state_dict"])
    model.module.eval()
    condition = torch.zeros((1, int(config["model"]["condition_dim"])), device=device)
    if count <= 0 or batch_size <= 0:
        raise ValueError("count and batch_size must be positive")
    checkpoint_hash = hashlib.sha256(checkpoint.read_bytes()).hexdigest()
    sampler_version = "ddpm_x0clip_v1" if clip_x0 else "ddpm_epsilon_legacy_v1"
    schedule_version = "cosine_alpha_bar_v1" if config["diffusion"].get("schedule", "linear") == "cosine" else "linear_beta_v1"
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(output)
    parts = output.with_name(output.name + ".parts")
    identity = {"checkpoint_sha256": checkpoint_hash, "count": count, "seed": seed,
                "batch_size": batch_size, "input_shape": list(config["model"]["input_shape"]),
                "clip_x0": clip_x0, "clip_interval": [-1.0, 1.0] if clip_x0 else None,
                "variance_type": variance_type, "sampler_version": sampler_version,
                "sampling_scheduler_implementation": schedule_version,
                "checkpoint_scheduler_implementation": saved.get("scheduler_implementation", "unrecorded")}
    if parts.exists():
        identity_file = parts / "identity.json"
        saved_identity = json.loads(identity_file.read_text(encoding="utf-8")) if identity_file.exists() else {}
        saved_identity.setdefault("clip_x0", False)
        saved_identity.setdefault("variance_type", "fixed_large")
        saved_identity.setdefault("clip_interval", None)
        saved_identity.setdefault("sampler_version", "ddpm_epsilon_legacy_v1")
        saved_identity.setdefault("sampling_scheduler_implementation", schedule_version)
        saved_identity.setdefault("checkpoint_scheduler_implementation", "unrecorded")
        if saved_identity != identity:
            raise ValueError("sample resume identity does not match existing parts")
    else:
        parts.mkdir()
        (parts / "identity.json").write_text(json.dumps(identity, indent=2), encoding="utf-8")
    batches = []
    with torch.no_grad():
        for batch_index, start in enumerate(range(0, count, batch_size)):
            batch_path = parts / f"batch_{batch_index:05d}.npy"
            expected_shape = (min(batch_size, count - start), *config["model"]["input_shape"][1:])
            if batch_path.exists():
                batch = np.load(batch_path, allow_pickle=False)
                if batch.shape != expected_shape or not np.isfinite(batch).all():
                    raise ValueError(f"invalid saved sample batch: {batch_path}")
            else:
                samples = DiffusionSampler(scheduler).sample(
                    model=model, condition=condition, num_samples=expected_shape[0],
                    seed=seed + batch_index, device=device, clip_x0=clip_x0, variance_type=variance_type,
                )
                batch = samples.cpu().numpy()[:, 0]
                temporary = batch_path.with_suffix(".tmp")
                with temporary.open("wb") as stream:
                    np.save(stream, batch)
                temporary.replace(batch_path)
            batches.append(batch)
    raw = np.concatenate(batches, axis=0)
    temporary = output.with_name(output.name + ".tmp")
    with temporary.open("wb") as stream:
        np.savez_compressed(stream, raw=raw, binary_mask=(raw > 0).astype(np.uint8), seed=seed,
                            batch_size=batch_size, batch_seed=seed + np.arange(count) // batch_size,
                            checkpoint_sha256=checkpoint_hash, clip_x0=clip_x0, variance_type=variance_type,
                            clip_interval=np.asarray([-1.0, 1.0] if clip_x0 else [], dtype=np.float32),
                            sampler_version=sampler_version, sampling_scheduler_implementation=schedule_version,
                            checkpoint_scheduler_implementation=saved.get("scheduler_implementation", "unrecorded"))
    temporary.replace(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    training = commands.add_parser("train")
    training.add_argument("--config", type=Path, required=True)
    training.add_argument("--data", type=Path, required=True)
    training.add_argument("--output", type=Path, required=True)
    training.add_argument("--family")
    training.add_argument("--resume", action="store_true")
    sampling = commands.add_parser("sample")
    sampling.add_argument("--checkpoint", type=Path, required=True)
    sampling.add_argument("--output", type=Path, required=True)
    sampling.add_argument("--count", type=int, default=128)
    sampling.add_argument("--seed", type=int, default=17)
    sampling.add_argument("--device")
    sampling.add_argument("--batch-size", type=int, default=8)
    sampling.add_argument("--clip-x0", action="store_true")
    sampling.add_argument("--variance-type", choices=("fixed_large", "posterior"), default="fixed_large")
    args = parser.parse_args()
    if args.command == "train":
        train(args.config, args.data, args.output, args.family, resume=args.resume)
    else:
        sample(args.checkpoint, args.output, args.count, args.seed, args.device, batch_size=args.batch_size,
               clip_x0=args.clip_x0, variance_type=args.variance_type)


if __name__ == "__main__":
    main()
