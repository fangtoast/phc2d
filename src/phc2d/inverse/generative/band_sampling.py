"""Generate fixed-budget multi-band DDPM candidates and reverse trajectories.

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

from phc2d.inverse.generative.diffusion import DiffusionModel, DiffusionSampler, NoiseScheduler
from phc2d.data.target_specs import InverseTargetSpec
from phc2d.inverse.generative.band_conditions import encode_bandgap_target


def render_prior_progress(training: Path, destination: Path, *, examples: int = 8) -> None:
    """Compare the same fixed-noise prior samples across recorded epochs."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    paths = sorted(training.glob("epoch_*_samples.npz"))
    if len(paths) < 2:
        raise ValueError("at least two fixed-noise sampling checkpoints are required")
    fig, axes = plt.subplots(len(paths), examples, figsize=(examples * 1.35, len(paths) * 1.35),
                             squeeze=False)
    for row, path in enumerate(paths):
        with np.load(path) as data:
            masks = data["binary_mask"]
        if len(masks) < examples:
            raise ValueError("not enough samples for a consistent comparison")
        for col in range(examples):
            axes[row, col].imshow(masks[col], cmap="gray", vmin=0, vmax=1)
            axes[row, col].set_xticks([])
            axes[row, col].set_yticks([])
            if col == 0:
                axes[row, col].set_ylabel(f"epoch {int(path.stem.split('_')[1])}")
    fig.suptitle("Fixed-noise geometry prior samples")
    fig.tight_layout()
    destination.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destination, dpi=180)
    plt.close(fig)


def sample_conditioned_batch(model, scheduler, target: InverseTargetSpec | None, *,
                             num_bands: int, num_samples: int, seed: int, device: str,
                             trajectory_callback=None):
    """Sample a named band pair, with optional frequency and minimum gap."""
    import torch
    condition = torch.as_tensor(encode_bandgap_target(target, num_bands=num_bands),
                                dtype=torch.float32, device=device)
    condition = condition.unsqueeze(0).expand(num_samples, -1)
    return DiffusionSampler(scheduler).sample(model=model, condition=condition,
        num_samples=num_samples, seed=seed, device=device, clip_x0=True,
        variance_type="posterior", trajectory_callback=trajectory_callback)


def sample_candidates(checkpoint: Path, targets: Path, output: Path, *, device: str,
                      gpu_seconds: float, seed: int = 20261119, count: int = 64,
                      batch_size: int = 8, epsilon_air: float = 1.,
                      epsilon_material: float = 8.9,
                      pairs: list[int] | None = None,
                      pair_only: bool = False) -> dict:
    """Generate the same number of candidates for each frozen band target."""
    import torch
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    target_manifest = json.loads(targets.read_text(encoding="utf8"))
    if target_manifest.get("status") != "frozen":
        raise ValueError("the supported target manifest must be frozen before candidate sampling")
    target_values = target_manifest["target_frequencies"]
    if len(target_values) != 9 or target_values[3] != .57:
        raise ValueError("nine frozen target frequencies are required")
    if output.exists():
        raise FileExistsError(output)
    saved = torch.load(checkpoint, map_location=device, weights_only=False)
    if saved["config"].get("dataset_sha256") != target_manifest.get("dataset_sha256"):
        raise ValueError("checkpoint and frozen target dataset differ")
    model = DiffusionModel({"model_params": saved["config"]["model"]}).to(device)
    model.module.load_state_dict(saved["state_dict"])
    model.module.eval()
    scheduler = NoiseScheduler(torch=torch, device=device,
                               num_train_timesteps=saved["config"]["num_train_timesteps"],
                               schedule=saved["config"].get("noise_schedule", "cosine"))
    output.mkdir(parents=True)
    started = time.monotonic()
    identity = {"checkpoint_sha256": hashlib.sha256(checkpoint.read_bytes()).hexdigest(),
                "targets_sha256": hashlib.sha256(targets.read_bytes()).hexdigest(),
                "seed": seed, "count_per_pair": count, "batch_size": batch_size,
                "epsilon_air": epsilon_air, "epsilon_material": epsilon_material}
    (output / "identity.json").write_text(json.dumps(identity, indent=2), encoding="utf8")
    pair_indices = list(range(1, len(target_values) + 1)) if pairs is None else list(pairs)
    if not pair_indices or len(set(pair_indices)) != len(pair_indices) or any(
            pair < 1 or pair > len(target_values) for pair in pair_indices):
        raise ValueError("pairs must contain unique valid adjacent-band lower indices")
    completed = []
    status = "running"
    for pair in pair_indices:
        frequency = target_values[pair - 1]
        generated, frames, steps = [], [], []
        target = InverseTargetSpec(target_id=f"b{pair}_b{pair + 1}",
                                   objective_type=("maximize_complete_gap" if pair_only else "target_frequency_gap"),
                                   band_indices=(pair, pair + 1),
                                   target_frequency=(None if pair_only else frequency))
        capture = {round(scheduler.num_train_timesteps * i / 6) for i in range(7)}
        def callback(step, value):
            if step in capture:
                frames.append(value[0, 0].cpu().numpy().copy())
                steps.append(int(step))
        with torch.no_grad():
            for start in range(0, count, batch_size):
                if time.monotonic() - started >= gpu_seconds:
                    status = "gpu_budget_exhausted"
                    break
                size = min(batch_size, count - start)
                samples = sample_conditioned_batch(model, scheduler, target,
                    num_bands=len(target_values) + 1, num_samples=size,
                    seed=seed + pair * 10000 + start, device=device,
                    trajectory_callback=callback if start == 0 else None)
                generated.append(samples[:, 0].cpu().numpy())
        if status != "running":
            break
        raw = np.concatenate(generated)
        pair_dir = output / f"b{pair}_b{pair + 1}"
        pair_dir.mkdir()
        binary = (raw > 0).astype(np.uint8)
        np.savez_compressed(pair_dir / "samples.npz", raw=raw, binary_mask=binary,
            epsilon_grid=epsilon_air + (epsilon_material - epsilon_air) * binary,
            lower_band=pair,
            target_frequency=frequency, seed=seed + pair * 10000)
        np.savez_compressed(pair_dir / "trajectory.npz", frames=np.asarray(frames), timesteps=np.asarray(steps))
        fig, axes = plt.subplots(1, len(frames), figsize=(2 * len(frames), 2.5))
        for ax, frame, step in zip(axes, frames, steps):
            ax.imshow(frame, cmap="gray", vmin=-1, vmax=1)
            ax.set_title(f"t={step}")
            ax.axis("off")
        fig.suptitle(f"B{pair}–B{pair + 1}, target {frequency:.4f}")
        fig.tight_layout()
        fig.savefig(pair_dir / "trajectory.png", dpi=180)
        plt.close(fig)
        completed.append(pair)
    if status == "running":
        status = "sampling_complete"
    result = {"status": status, "completed_lower_bands": completed,
              "gpu_elapsed_s": time.monotonic() - started, **identity}
    (output / "metrics.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--targets", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--gpu-seconds", type=float)
    parser.add_argument("--resource-ledger", type=Path)
    parser.add_argument("--prior-metrics", type=Path)
    parser.add_argument("--prior-progress", type=Path)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--seed", type=int, default=20261119)
    parser.add_argument("--count", type=int, default=64)
    parser.add_argument("--pairs", type=int, nargs="+")
    parser.add_argument("--pair-only", action="store_true")
    args = parser.parse_args()
    if args.prior_progress:
        render_prior_progress(args.prior_progress, args.output)
        return
    if any(x is None for x in (args.checkpoint, args.targets, args.gpu_seconds,
                                args.resource_ledger, args.prior_metrics, args.config)):
        parser.error("sampling requires config, checkpoint, targets, GPU seconds, ledger, and prior metrics")
    import yaml
    config = yaml.safe_load(args.config.read_text(encoding="utf8"))
    ledger = json.loads(args.resource_ledger.read_text(encoding="utf8"))
    prior = json.loads(args.prior_metrics.read_text(encoding="utf8"))
    conditional = json.loads((args.checkpoint.parent / "metrics.json").read_text(encoding="utf8"))
    remaining = (float(ledger["gpu_budget_s"])
                 - float(ledger["gpu_consumed_preflight_and_invalid_prior_upper_bound_s"])
                 - float(ledger.get("gpu_setup_overhead_reserve_s", 0))
                 - float(prior["gpu_elapsed_s"]) - float(conditional["gpu_elapsed_s"])
                 - float(ledger.get("additional_gpu_seconds", 0)))
    if not 0 < args.gpu_seconds <= remaining:
        parser.error(f"remaining GPU budget is {remaining:.2f} seconds")
    print(json.dumps(sample_candidates(args.checkpoint, args.targets, args.output,
        device=args.device, gpu_seconds=args.gpu_seconds,
        epsilon_air=config["epsilon_air"], epsilon_material=config["epsilon_material"],
        seed=args.seed, count=args.count, pairs=args.pairs, pair_only=args.pair_only), indent=2), flush=True)


if __name__ == "__main__":
    main()
