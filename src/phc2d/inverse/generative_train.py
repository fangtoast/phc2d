"""Config-driven weak-condition diffusion pretraining for INV-GEN-001."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import yaml

from phc2d.inverse.diffusion import NoiseScheduler, diffusion_loss
from phc2d.models import build_model


def _torch() -> Any:
    try:
        import torch
        from torch.utils.data import DataLoader, TensorDataset
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise ImportError("generative training requires the train optional dependency") from exc
    return torch, DataLoader, TensorDataset


def _load_training_arrays(path: str | Path, *, input_kind: str, split: str,
                          band_pairs: tuple[int, ...] = ()) -> tuple[np.ndarray, np.ndarray]:
    with np.load(path, allow_pickle=False) as data:
        indices = np.asarray(data[f"idx_{split}"], dtype=np.int64)
        if input_kind == "image":
            values = np.asarray(data["binary_mask"], dtype=np.float32)[indices, None]
        elif input_kind == "parametric":
            values = np.asarray(data["slot_vector"], dtype=np.float32)[indices]
        else:
            raise ValueError("input_kind must be image or parametric")
        layers = np.asarray(data.get("prior_layer", np.full(len(data["binary_mask"]), "D1")))[indices]
    layer_code = (layers == "D2").astype(np.float32)
    if not band_pairs:
        condition = np.stack([
            np.zeros_like(layer_code), np.ones_like(layer_code),
            np.zeros_like(layer_code), layer_code,
        ], axis=1)
        return values, condition
    if any(int(pair) < 1 for pair in band_pairs):
        raise ValueError("band_pairs must contain positive lower-band indices")
    base_layer_code = layer_code
    values = np.concatenate([values] * len(band_pairs), axis=0)
    pair_code = np.concatenate([
        np.full(len(indices), float(pair) / 10.0, dtype=np.float32)
        for pair in band_pairs
    ])
    condition = np.stack([
        pair_code,
        np.ones_like(pair_code),
        np.zeros_like(pair_code),
        np.concatenate([base_layer_code] * len(band_pairs)),
    ], axis=1)
    return values, condition


def train_from_config(config: Mapping[str, Any]) -> dict[str, Any]:
    torch, DataLoader, TensorDataset = _torch()
    data_cfg = dict(config["data"])
    model_cfg = dict(config["model"])
    training_cfg = dict(config["training"])
    condition_cfg = dict(config.get("condition", {}))
    output_cfg = dict(config["output"])
    device = torch.device(str(training_cfg.get("device", "cuda" if torch.cuda.is_available() else "cpu")))
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but is unavailable")
    torch.manual_seed(int(training_cfg.get("seed", 0)))
    np.random.seed(int(training_cfg.get("seed", 0)))
    input_kind = str(data_cfg.get("input_kind", "image"))
    band_pairs = tuple(int(pair) for pair in condition_cfg.get("band_pairs", ()))
    values, condition = _load_training_arrays(
        data_cfg["path"], input_kind=input_kind, split="train", band_pairs=band_pairs,
    )
    validation_values, validation_condition = _load_training_arrays(
        data_cfg["path"], input_kind=input_kind, split="val", band_pairs=band_pairs,
    )
    if input_kind == "image":
        values = values * 2.0 - 1.0
        validation_values = validation_values * 2.0 - 1.0
        model_cfg.setdefault("input_shape", tuple(values.shape[1:]))
    else:
        values = values * 2.0 - 1.0
        validation_values = validation_values * 2.0 - 1.0
        model_cfg.setdefault("parameter_dim", int(values.shape[1]))
    model_cfg.setdefault("condition_dim", int(condition.shape[1]))
    model_name = str(model_cfg.pop("name"))
    if model_name == "parametric_diffusion_dit":
        from phc2d.models.diffusion_transformer import ParametricDiffusionDiT

        model = ParametricDiffusionDiT(**model_cfg).to(device)
    else:
        model = build_model(model_name, **model_cfg).to(device)
    scheduler = NoiseScheduler(torch=torch, device=device, **dict(config["diffusion"]))
    optimizer = torch.optim.AdamW(model.parameters(), lr=float(training_cfg.get("learning_rate", 1.0e-4)),
                                  weight_decay=float(training_cfg.get("weight_decay", 1.0e-5)))
    batch_size = int(training_cfg.get("batch_size", 32))
    workers = int(training_cfg.get("num_workers", 0))
    loader_kwargs = {
        "batch_size": batch_size,
        "shuffle": True,
        "num_workers": workers,
        "pin_memory": bool(training_cfg.get("pin_memory", True)),
        "drop_last": False,
    }
    if workers > 0:
        loader_kwargs["persistent_workers"] = True
    train_loader = DataLoader(TensorDataset(torch.from_numpy(values), torch.from_numpy(condition)), **loader_kwargs)
    val_loader = DataLoader(TensorDataset(torch.from_numpy(validation_values), torch.from_numpy(validation_condition)),
                            batch_size=batch_size, shuffle=False, num_workers=workers,
                            pin_memory=bool(training_cfg.get("pin_memory", True)))
    epochs = int(training_cfg.get("epochs", 1))
    history: list[dict[str, Any]] = []
    started = time.perf_counter()
    for epoch in range(epochs):
        model.train()
        train_losses: list[float] = []
        for batch, cond in train_loader:
            batch = batch.to(device, non_blocking=True)
            cond = cond.to(device, non_blocking=True)
            timestep = torch.randint(scheduler.num_train_timesteps, (len(batch),), device=device)
            noisy, noise = scheduler.q_sample(batch, timestep)
            predicted = model(noisy, timestep, cond)
            loss = diffusion_loss(predicted, noise)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            train_losses.append(float(loss.detach().cpu()))
        model.eval()
        validation_losses: list[float] = []
        with torch.no_grad():
            for batch, cond in val_loader:
                batch = batch.to(device, non_blocking=True)
                cond = cond.to(device, non_blocking=True)
                timestep = torch.randint(scheduler.num_train_timesteps, (len(batch),), device=device)
                noisy, noise = scheduler.q_sample(batch, timestep)
                validation_losses.append(float(diffusion_loss(model(noisy, timestep, cond), noise).cpu()))
        history.append({"epoch": float(epoch + 1), "train_loss": float(np.mean(train_losses)),
                        "validation_loss": (float(np.mean(validation_losses)) if validation_losses else None)})
    output = Path(output_cfg["directory"])
    output.mkdir(parents=True, exist_ok=True)
    checkpoint = output / "checkpoint.pt"
    torch.save({"state_dict": model.state_dict(), "config": dict(config), "model_config": model_cfg}, checkpoint)
    metrics = {
        "status": "completed",
        "train_count": int(len(values)),
        "validation_count": int(len(validation_values)),
        "epochs": epochs,
        "wall_time_s": float(time.perf_counter() - started),
        "parameter_count": int(sum(parameter.numel() for parameter in model.parameters())),
        "device": str(device),
        "peak_gpu_memory_mb": float(torch.cuda.max_memory_allocated(device) / 2**20) if device.type == "cuda" else 0.0,
    }
    (output / "history.json").write_text(json.dumps(history, indent=2), encoding="utf-8")
    (output / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return {"checkpoint": str(checkpoint), "metrics": metrics}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    args = parser.parse_args()
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    output_override = __import__("os").environ.get("PHC2D_INV_GEN_OUTPUT")
    if output_override:
        config.setdefault("output", {})["directory"] = output_override
    print(json.dumps(train_from_config(config), indent=2))


if __name__ == "__main__":
    main()
