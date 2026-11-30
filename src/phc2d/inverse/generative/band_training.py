"""Two-stage diffusion training with bounded, recorded GPU runtime.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import yaml

from phc2d.inverse.generative.diffusion import DiffusionModel, DiffusionSampler, NoiseScheduler, diffusion_loss
from phc2d.data.periodic_geometry import periodic_d4_equivalent, symmetry_signature
from phc2d.data.multiband_targets import target_support


def geometry_metrics(masks: np.ndarray) -> dict:
    """Compute binary fill/component and exact toroidal D4 uniqueness gates."""
    from phc2d.data.periodic_geometry import periodic_component_sizes

    valid, representatives, signatures = 0, [], {}
    for index, mask in enumerate(masks):
        fraction = float(mask.mean())
        components = periodic_component_sizes(mask.astype(bool))
        void_components = periodic_component_sizes(~mask.astype(bool))
        if .05 <= fraction <= .95 and all(size >= 4 for size in components + void_components):
            valid += 1
        key = symmetry_signature(mask)
        candidates = signatures.setdefault(key, [])
        if not any(periodic_d4_equivalent(mask, masks[j]) for j in candidates):
            candidates.append(index)
            representatives.append(mask)
    count = len(masks)
    return {"valid_fraction": valid / count, "unique_fraction": len(representatives) / count}


def benchmark_gpu(output: Path, *, device: str, batch_size: int, steps: int = 12) -> dict:
    """Measure actual update throughput before committing the training budget."""
    import torch
    model = DiffusionModel({"model_params": {"input_shape": [1, 64, 64],
        "condition_dim": 13, "base_channels": 32, "depth": 3,
        "time_embedding_dim": 128, "use_attention": False}}).to(device)
    scheduler = NoiseScheduler(torch=torch, device=device, num_train_timesteps=300, schedule="cosine")
    optimizer = torch.optim.AdamW(model.parameters(), lr=2e-4)
    x = torch.randn((batch_size, 1, 64, 64), device=device)
    c = torch.zeros((batch_size, 13), device=device)
    torch.cuda.synchronize(device)
    started = time.monotonic()
    for _ in range(steps):
        t = torch.randint(300, (batch_size,), device=device)
        noisy, noise = scheduler.q_sample(x, t)
        loss = diffusion_loss(model(noisy, t, c), noise)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        optimizer.step()
    torch.cuda.synchronize(device)
    elapsed = time.monotonic() - started
    result = {"device": torch.cuda.get_device_name(device), "steps": steps, "batch_size": batch_size,
              "gpu_elapsed_s": elapsed, "seconds_per_update": elapsed / steps,
              "samples_per_second": batch_size * steps / elapsed}
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def _validation_loss(model, scheduler, masks, indices, *, device, batch_size, seed):
    import torch
    rng = torch.Generator(device=device).manual_seed(seed)
    model.module.eval()
    losses = []
    with torch.no_grad():
        for start in range(0, len(indices), batch_size):
            batch = indices[start:start + batch_size]
            x = torch.as_tensor(masks[batch, None], dtype=torch.float32, device=device) * 2 - 1
            t = torch.randint(scheduler.num_train_timesteps, (len(batch),), generator=rng, device=device)
            noise = torch.randn(x.shape, generator=rng, device=device)
            noisy, _ = scheduler.q_sample(x, t, noise)
            condition = torch.zeros((len(batch), model.module.condition_dim), device=device)
            losses.append(float(diffusion_loss(model(noisy, t, condition), noise)))
    return float(np.mean(losses))


def _sample_prior(model, scheduler, *, device, seed, batch_size, count, deadline=None):
    import torch
    model.module.eval()
    samples = []
    with torch.no_grad():
        for start in range(0, count, batch_size):
            if deadline is not None and time.monotonic() >= deadline:
                raise TimeoutError("GPU budget exhausted during prior sampling")
            size = min(batch_size, count - start)
            condition = torch.zeros((size, model.module.condition_dim), device=device)
            x = DiffusionSampler(scheduler).sample(model=model, condition=condition,
                num_samples=size, seed=seed + start, device=device,
                clip_x0=True, variance_type="posterior")
            samples.append((x[:, 0].cpu().numpy() > 0).astype(np.uint8))
    return np.concatenate(samples)



def finetune(data_dir: Path, prior_checkpoint: Path, target_path: Path, output: Path, *,
             device: str, gpu_seconds: float, seed: int = 20261118,
             max_epochs: int = 200, batch_size: int = 32,
             fixed_band4_frequency: float = .57, learning_rate: float = 2e-4,
             initial_conditional_checkpoint: Path | None = None,
             target_sampling_probability: float = 0.0,
             focus_pairs: list[int] | None = None,
             focus_probability: float = 0.0):
    """Train multi-band conditional DDPM from a gated prior checkpoint."""
    import torch
    from phc2d.inverse.generative.band_conditions import BalancedGapPool

    with np.load(data_dir / "geometry.npz") as data:
        masks, bands, split = data["binary_mask"], data["bands"], data["split"]
        bounds = ((data["gap_lower"], data["gap_upper"]) if "gap_lower" in data else None)
    num_bands = bands.shape[-1]
    num_pairs = num_bands - 1
    target_manifest = json.loads(target_path.read_text(encoding="utf8"))
    if target_manifest.get("status") != "frozen":
        raise ValueError("target manifest must be frozen before conditional training")
    dataset_sha256 = hashlib.sha256((data_dir / "geometry.npz").read_bytes()).hexdigest()
    if target_manifest.get("dataset_sha256") != dataset_sha256:
        raise ValueError("target manifest and dataset identity differ")
    dataset_manifest = json.loads((data_dir / "manifest.json").read_text(encoding="utf8"))
    if not dataset_manifest.get("solver_identity_sha256"):
        raise ValueError("target-neighborhood hard-pixel rescan has not been applied")
    audit_path = data_dir / "isolation_audit.json"
    audit = json.loads(audit_path.read_text(encoding="utf8"))
    if not audit.get("passed") or audit.get("dataset_sha256") != dataset_sha256:
        raise ValueError("dataset isolation audit is missing or does not pass")
    targets = target_manifest["target_frequencies"]
    groups = np.asarray([row.get("group") if str(row.get("group", "")).startswith("legacy_seed:")
                         else f"sample:{row['sample_id']}" for row in dataset_manifest["rows"]])
    support = target_support(bands, split, targets, margin=float(target_manifest["edge_margin"]),
        min_train=int(target_manifest["minimum_train_structures"]),
        min_val=int(target_manifest["minimum_validation_structures"]), edge_bounds=bounds)
    if not all(row["support_gate"] for row in support):
        raise ValueError("target support gate failed: " + json.dumps(support))
    if targets[3] != fixed_band4_frequency:
        raise ValueError("B4-B5 target differs from the experiment configuration")
    if not 0 <= target_sampling_probability <= 1:
        raise ValueError("target sampling probability must be between zero and one")
    focus_pairs = list(focus_pairs or [])
    if any(pair < 1 or pair > num_pairs for pair in focus_pairs) or not 0 <= focus_probability <= 1:
        raise ValueError("invalid focus pair configuration")
    prior = torch.load(prior_checkpoint, map_location=device, weights_only=False)
    prior_metrics = json.loads((prior_checkpoint.parent / "metrics.json").read_text(encoding="utf8"))
    if prior_metrics["status"] != "geometry_gate_pass":
        raise ValueError("pretraining geometry gate has not passed")
    initial = prior
    if initial_conditional_checkpoint is not None:
        initial = torch.load(initial_conditional_checkpoint, map_location=device, weights_only=False)
        previous = initial["config"]
        if (previous.get("dataset_sha256") != dataset_sha256
                or previous.get("target_sha256") != hashlib.sha256(target_path.read_bytes()).hexdigest()
                or previous.get("model") != prior["config"]["model"]):
            raise ValueError("conditional checkpoint does not match dataset, targets and architecture")
    if output.exists():
        raise FileExistsError(output)
    output.mkdir(parents=True)
    config = {"seed": seed, "device": device, "batch_size": batch_size, "steps_per_epoch": 70,
              "minimum_epochs": 100, "max_epochs": max_epochs, "gpu_seconds_limit": gpu_seconds,
              "prior_sha256": hashlib.sha256(prior_checkpoint.read_bytes()).hexdigest(),
              "target_sha256": hashlib.sha256(target_path.read_bytes()).hexdigest(),
              "dataset_sha256": dataset_sha256,
              "num_train_timesteps": prior["config"]["num_train_timesteps"],
              "learning_rate": learning_rate, "optimizer": "AdamW",
              "initial_conditional_sha256": (hashlib.sha256(initial_conditional_checkpoint.read_bytes()).hexdigest()
                                             if initial_conditional_checkpoint else None),
              "target_sampling_probability": target_sampling_probability,
              "focus_pairs": focus_pairs,
              "focus_probability": focus_probability,
              "noise_schedule": prior["config"].get("noise_schedule", "cosine"),
              "augmentation": "periodic_translation_and_D4",
              "model": prior["config"]["model"], "target_support": support}
    (output / "config.resolved.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf8")
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    model = DiffusionModel({"model_params": config["model"]}).to(device)
    model.module.load_state_dict(initial["state_dict"])
    scheduler = NoiseScheduler(torch=torch, device=device,
                               num_train_timesteps=config["num_train_timesteps"],
                               schedule=config["noise_schedule"])
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate)
    pool = BalancedGapPool(bands, np.flatnonzero(split == "train"), groups=groups, edge_bounds=bounds)
    validation = BalancedGapPool(bands, np.flatnonzero(split == "val"), groups=groups, edge_bounds=bounds)
    if set(pool.bins) != set(range(1, num_bands)) or set(validation.bins) != set(range(1, num_bands)):
        raise ValueError("all adjacent band pairs require train and validation gaps")
    started, best = time.monotonic(), float("inf")
    history, status = [], "running"
    if target_sampling_probability:
        fixed_indices, fixed_conditions = validation.sample_targets(
            num_pairs * batch_size, np.random.default_rng(seed + 1), targets,
            margin=float(target_manifest["edge_margin"]))
    else:
        fixed_indices, fixed_conditions = validation.sample(num_pairs * batch_size, np.random.default_rng(seed + 1))
    deadline = started + gpu_seconds
    for epoch in range(1, max_epochs + 1):
        model.module.train()
        losses = []
        for _ in range(70):
            if time.monotonic() - started >= gpu_seconds:
                status = "gpu_budget_exhausted"
                break
            selected, condition = pool.sample(batch_size, rng)
            if target_sampling_probability:
                focus = rng.random(batch_size) < target_sampling_probability
                focused_indices, focused_conditions = pool.sample_targets(
                    int(focus.sum()), rng, targets, margin=float(target_manifest["edge_margin"]))
                selected[focus], condition[focus] = focused_indices, focused_conditions
            if focus_pairs and focus_probability:
                focus = rng.random(batch_size) < focus_probability
                focused_indices, focused_conditions = pool.sample_targets_for_pairs(
                    int(focus.sum()), rng, targets, focus_pairs,
                    margin=float(target_manifest["edge_margin"]))
                selected[focus], condition[focus] = focused_indices, focused_conditions
            # Train optional frequency and minimum-gap fields as well as both together.
            lower = (bands[selected, :, :-1].max(axis=1) if bounds is None else bounds[0][selected])
            upper = (bands[selected, :, 1:].min(axis=1) if bounds is None else bounds[1][selected])
            for i, sample_condition in enumerate(condition):
                pair = int(np.argmax(sample_condition[:num_pairs]))
                width = upper[i, pair] - lower[i, pair]
                if rng.random() < .1:
                    sample_condition[num_pairs:num_pairs + 2] = 0
                if rng.random() < .5:
                    sample_condition[num_pairs + 2] = max(0., float(width)) * rng.uniform(.1, .8)
                    sample_condition[num_pairs + 3] = 1
            images = np.empty((batch_size, *masks.shape[1:]), dtype=np.uint8)
            for i, index in enumerate(selected):
                image = masks[index]
                if rng.integers(2):
                    image = np.fliplr(image)
                images[i] = np.roll(np.rot90(image, int(rng.integers(4))),
                                    (int(rng.integers(masks.shape[1])), int(rng.integers(masks.shape[2]))),
                                    axis=(0, 1))
            x = torch.as_tensor(images[:, None], dtype=torch.float32, device=device) * 2 - 1
            c = torch.as_tensor(condition, device=device)
            t = torch.randint(scheduler.num_train_timesteps, (batch_size,), device=device)
            noisy, noise = scheduler.q_sample(x, t)
            loss = diffusion_loss(model(noisy, t, c), noise)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            losses.append(float(loss.detach()))
        if status != "running":
            break
        row = {"epoch": epoch, "train_loss": float(np.mean(losses)),
               "elapsed_s": time.monotonic() - started}
        if epoch >= 100 and epoch % 20 == 0:
            gen = torch.Generator(device=device).manual_seed(seed + 2)
            per_pair: dict[int, list[float]] = {pair: [] for pair in range(1, num_bands)}
            model.module.eval()
            with torch.no_grad():
                for start in range(0, len(fixed_indices), batch_size):
                    selected = fixed_indices[start:start + batch_size]
                    c = torch.as_tensor(fixed_conditions[start:start + batch_size], device=device)
                    x = torch.as_tensor(masks[selected, None], dtype=torch.float32, device=device) * 2 - 1
                    t = torch.randint(scheduler.num_train_timesteps, (len(x),), generator=gen, device=device)
                    noise = torch.randn(x.shape, generator=gen, device=device)
                    noisy, _ = scheduler.q_sample(x, t, noise)
                    errors = ((model(noisy, t, c) - noise) ** 2).mean(dim=(1, 2, 3)).cpu().numpy()
                    for condition, error in zip(c.cpu().numpy(), errors):
                        per_pair[int(np.argmax(condition[:num_pairs])) + 1].append(float(error))
            if any(not errors for errors in per_pair.values()):
                raise ValueError("fixed validation conditions do not cover every band pair")
            row["val_by_band"] = {str(pair): float(np.mean(errors)) for pair, errors in per_pair.items()}
            row["balanced_val_loss"] = float(np.mean(list(row["val_by_band"].values())))
            generated_quality = {}
            with torch.no_grad():
                for pair, target in enumerate(targets):
                    if time.monotonic() >= deadline:
                        status = "gpu_budget_exhausted"
                        break
                    c = torch.zeros((16, num_bands + 3), device=device)
                    c[:, pair] = 1.
                    c[:, num_pairs] = float(target)
                    c[:, num_pairs + 1] = 1.
                    samples = DiffusionSampler(scheduler).sample(model=model, condition=c,
                        num_samples=16, seed=seed + 100 + pair, device=device,
                        clip_x0=True, variance_type="posterior")
                    binary = (samples[:, 0].cpu().numpy() > 0).astype(np.uint8)
                    generated_quality[str(pair + 1)] = geometry_metrics(binary)
            if status != "running":
                break
            row["generated_quality_by_band"] = generated_quality
            quality_penalty = np.mean([2 - q["valid_fraction"] - q["unique_fraction"]
                                       for q in generated_quality.values()])
            row["balanced_validation_score"] = row["balanced_val_loss"] + float(quality_penalty)
            if row["balanced_validation_score"] < best:
                best = row["balanced_validation_score"]
                torch.save({"state_dict": model.module.state_dict(), "config": config,
                            "epoch": epoch}, output / "checkpoint_best.pt")
        history.append(row)
        torch.save({"state_dict": model.module.state_dict(), "optimizer_state": optimizer.state_dict(),
                    "epoch": epoch, "config": config}, output / "checkpoint_last.pt")
        (output / "history.json").write_text(json.dumps(history, indent=2), encoding="utf8")
        print(json.dumps(row), flush=True)
    if status == "running":
        status = "conditional_training_complete" if len(history) >= 100 else "conditional_minimum_not_met"
    metrics = {"status": status, "epochs_completed": len(history),
               "gpu_elapsed_s": time.monotonic() - started,
               "best_balanced_validation_score": best if np.isfinite(best) else None}
    (output / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf8")
    return metrics


def pretrain(data_dir: Path, output: Path, *, device: str, seed: int = 20261117,
             max_epochs: int = 60, batch_size: int = 32, gpu_seconds: float = 14400,
             num_train_timesteps: int = 300, learning_rate: float = 2e-4,
             noise_schedule: str = "cosine"):
    """Train unconditional prior; stop only on declared gate or resource cap."""
    import torch
    manifest_path = data_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf8"))
    with np.load(data_dir / "geometry.npz") as data:
        masks = data["binary_mask"]
        split = data["split"]
        original = data["original_index"]
        num_bands = data["bands"].shape[-1]
    train = np.flatnonzero(split == "train")
    val = np.flatnonzero(split == "val")
    if not len(train) or not len(val):
        raise ValueError("train and validation must both be nonempty")
    families = np.asarray([manifest["rows"][int(i)]["family"] for i in original])
    family_indices = [train[families[train] == f] for f in np.unique(families[train])]
    if output.exists():
        raise FileExistsError(output)
    output.mkdir(parents=True)
    config = {"seed": seed, "device": device, "batch_size": batch_size, "max_epochs": max_epochs,
              "gpu_seconds_limit": gpu_seconds, "minimum_epochs": 30, "num_train_timesteps": num_train_timesteps,
              "learning_rate": learning_rate, "optimizer": "AdamW", "noise_schedule": noise_schedule,
              "augmentation": "periodic_translation_and_D4",
              "model": {"input_shape": [1, *masks.shape[1:]], "condition_dim": num_bands + 3, "base_channels": 32,
                        "depth": 3, "time_embedding_dim": 128, "use_attention": False},
              "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest()}
    (output / "config.resolved.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf8")
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = DiffusionModel({"model_params": config["model"]}).to(device)
    scheduler = NoiseScheduler(torch=torch, device=device, num_train_timesteps=num_train_timesteps,
                               schedule=noise_schedule)
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate)
    started = time.monotonic()
    history, val_history = [], []
    best = float("inf")
    status = "running"
    for epoch in range(1, max_epochs + 1):
        model.module.train()
        losses = []
        for start in range(0, len(train), batch_size):
            if time.monotonic() - started >= gpu_seconds:
                status = "gpu_budget_exhausted"
                break
            size = min(batch_size, len(train) - start)
            family = rng.integers(len(family_indices), size=size)
            selected = np.array([rng.choice(family_indices[f]) for f in family])
            x = np.empty((size, *masks.shape[1:]), dtype=np.uint8)
            for i, sample in enumerate(selected):
                image = masks[sample]
                if rng.integers(2):
                    image = np.fliplr(image)
                image = np.rot90(image, int(rng.integers(4)))
                x[i] = np.roll(image, (int(rng.integers(masks.shape[1])),
                                       int(rng.integers(masks.shape[2]))), axis=(0, 1))
            x = torch.as_tensor(x[:, None], dtype=torch.float32, device=device) * 2 - 1
            t = torch.randint(scheduler.num_train_timesteps, (size,), device=device)
            noisy, noise = scheduler.q_sample(x, t)
            condition = torch.zeros((size, model.module.condition_dim), device=device)
            loss = diffusion_loss(model(noisy, t, condition), noise)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            losses.append(float(loss.detach()))
        if status != "running":
            break
        val_loss = _validation_loss(model, scheduler, masks, val, device=device,
                                    batch_size=batch_size, seed=seed + 1)
        row = {"epoch": epoch, "train_loss": float(np.mean(losses)), "val_loss": val_loss,
               "elapsed_s": time.monotonic() - started}
        if epoch % 5 == 0:
            try:
                sample = _sample_prior(model, scheduler, device=device, seed=seed + 2,
                                       batch_size=batch_size, count=128,
                                       deadline=started + gpu_seconds)
            except TimeoutError:
                status = "gpu_budget_exhausted"
                break
            metrics = geometry_metrics(sample)
            row.update(metrics)
            np.savez_compressed(output / f"epoch_{epoch:03d}_samples.npz", binary_mask=sample)
            val_history.append(val_loss)
            gate = metrics["valid_fraction"] >= .9 and metrics["unique_fraction"] >= .9
            if gate and val_loss < best:
                best = val_loss
                torch.save({"state_dict": model.module.state_dict(), "config": config,
                            "epoch": epoch, "val_loss": val_loss}, output / "checkpoint_best.pt")
            if (epoch >= 30 and gate and len(val_history) >= 3
                    and all((val_history[i - 1] - val_history[i]) / val_history[i - 1] < .01
                            for i in (-2, -1))):
                status = "geometry_gate_pass"
        history.append(row)
        torch.save({"state_dict": model.module.state_dict(), "optimizer_state": optimizer.state_dict(),
                    "epoch": epoch, "config": config}, output / "checkpoint_last.pt")
        (output / "history.json").write_text(json.dumps(history, indent=2), encoding="utf8")
        print(json.dumps(row), flush=True)
        if status != "running":
            break
    if status == "running":
        status = "geometry_gate_not_met"
    metrics = {"status": status, "epochs_completed": len(history),
               "gpu_elapsed_s": time.monotonic() - started,
               "best_val_loss_with_geometry_gate": best if np.isfinite(best) else None}
    (output / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf8")
    return metrics


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("throughput", "prior", "conditional"), default="prior")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--gpu-seconds", type=float)
    parser.add_argument("--prior-checkpoint", type=Path)
    parser.add_argument("--targets", type=Path)
    parser.add_argument("--initial-conditional-checkpoint", type=Path)
    parser.add_argument("--target-sampling-probability", type=float, default=0.)
    parser.add_argument("--focus-pairs", type=int, nargs="+")
    parser.add_argument("--focus-probability", type=float, default=0.)
    args = parser.parse_args()
    config = yaml.safe_load(args.config.read_text(encoding="utf8"))
    limit = config["gpu_seconds_total"] if args.gpu_seconds is None else args.gpu_seconds
    if not 0 < limit <= config["gpu_seconds_total"]:
        parser.error("GPU seconds must be positive and no greater than the experiment limit")
    if args.stage == "throughput":
        result = benchmark_gpu(args.output, device=config["device"], batch_size=config["batch_size"])
    elif args.stage == "prior":
        result = pretrain(args.data, args.output, device=config["device"], gpu_seconds=limit,
                          seed=config["seed"], max_epochs=config["pretrain_max_epochs"],
                          batch_size=config["batch_size"], num_train_timesteps=config["diffusion_steps"],
                          learning_rate=config["learning_rate"], noise_schedule=config["noise_schedule"])
    else:
        if args.prior_checkpoint is None or args.targets is None:
            parser.error("conditional stage requires --prior-checkpoint and --targets")
        prior_metrics = json.loads((args.prior_checkpoint.parent / "metrics.json").read_text(encoding="utf8"))
        ledger_path = args.prior_checkpoint.parent.parent / "resource_ledger.json"
        if not ledger_path.exists():
            parser.error("the run resource ledger is required for conditional training")
        ledger = json.loads(ledger_path.read_text(encoding="utf8"))
        prior_spend = float(ledger["gpu_consumed_preflight_and_invalid_prior_upper_bound_s"])
        remaining = (config["gpu_seconds_total"] - prior_spend
                     - float(ledger.get("gpu_setup_overhead_reserve_s", 0))
                     - float(prior_metrics["gpu_elapsed_s"])
                     - float(ledger.get("additional_gpu_seconds", 0)))
        if remaining <= 0 or limit > remaining:
            parser.error(f"remaining GPU budget is {remaining:.2f} seconds; pass a lower --gpu-seconds")
        result = finetune(args.data, args.prior_checkpoint, args.targets, args.output,
                          device=config["device"], gpu_seconds=limit, seed=config["seed"] + 1,
                          max_epochs=config["conditional_max_epochs"], batch_size=config["batch_size"],
                          fixed_band4_frequency=config["target_band_4_5_frequency"],
                          learning_rate=config["learning_rate"],
                          initial_conditional_checkpoint=args.initial_conditional_checkpoint,
                          target_sampling_probability=args.target_sampling_probability,
                          focus_pairs=args.focus_pairs,
                          focus_probability=args.focus_probability)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
