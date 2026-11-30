"""Sample EXP-INV-024 checkpoints with matched noise and optional PWE guidance.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.data.parametric_geometry import build_parametric_hole_spec
from phc2d.inverse.generative.diffusion import DiffusionSampler, NoiseScheduler
from phc2d.models import build_model
from phc2d.physics.bloch_edges import BlochEdgeOperator
from phc2d.physics.guided_objective import make_x0_pwe_guidance, target_band_objective


def _build_model(saved: dict[str, Any], device: Any) -> tuple[Any, str]:
    model_cfg = dict(saved["config"]["model"])
    model_name = str(model_cfg.pop("name"))
    if model_name == "parametric_diffusion_dit":
        from phc2d.models.generative.transformer import ParametricDiffusionDiT

        model = ParametricDiffusionDiT(**model_cfg)
    else:
        model = build_model(model_name, **model_cfg)
    model.load_state_dict(saved["state_dict"])
    model.to(device).eval()
    for parameter in model.parameters():
        parameter.requires_grad_(False)
    return model, model_name


def _condition(pair: int, count: int, *, device: Any) -> Any:
    import torch

    # The formal weak condition is lower-band index, TE polarization,
    # maximize-gap objective, and nominal D1 prior.
    row = torch.tensor([float(pair) / 10.0, 1.0, 0.0, 0.0], dtype=torch.float32, device=device)
    return row.unsqueeze(0).expand(int(count), -1).clone()


def _render_slot_vector(vector: np.ndarray, index: int) -> np.ndarray:
    values = np.asarray(vector, dtype=np.float32).reshape(2, 7)
    holes: list[dict[str, Any]] = []
    for slot in values:
        decoded = (slot + 1.0) * 0.5
        if float(decoded[0]) < 0.5:
            continue
        shape = "ellipse" if float(decoded[1]) >= 0.5 else "circle"
        holes.append({
            "shape": shape,
            "center_x": float(np.clip(slot[2], -0.20, 0.20)),
            "center_y": float(np.clip(slot[3], -0.20, 0.20)),
            "air_fraction": float(np.clip(decoded[4], 0.04, 0.22)),
            "aspect_ratio": float(np.clip(1.0 + 2.0 * decoded[5], 1.0, 3.0)),
            "angle_deg": float(np.clip(slot[6] * 45.0, -45.0, 45.0)),
        })
    if not holes:
        holes = [{"shape": "circle", "center_x": 0.0, "center_y": 0.0,
                  "air_fraction": 0.12, "aspect_ratio": 1.0, "angle_deg": 0.0}]
    if len(holes) == 1:
        family = "single_ellipse" if holes[0]["shape"] == "ellipse" else "single_circle"
    else:
        family = "ellipse_circle_double" if holes[0]["shape"] == "ellipse" else "double_circle"
    try:
        spec = build_parametric_hole_spec(
            f"generated_{index:05d}", family=family, holes=holes,
            metadata={"source": "EXP-INV-024", "decoded_from_slot_vector": True},
        )
    except ValueError:
        first = holes[0]
        fallback = {**first, "shape": "circle", "aspect_ratio": 1.0, "angle_deg": 0.0,
                    "center_x": float(np.clip(first["center_x"], -0.05, 0.05)),
                    "center_y": float(np.clip(first["center_y"], -0.05, 0.05))}
        spec = build_parametric_hole_spec(
            f"generated_{index:05d}", family="single_circle", holes=[fallback],
            metadata={"source": "EXP-INV-024", "decoded_from_slot_vector": True,
                      "fallback_render": True},
        )
    return spec.rasterize((64, 64)).astype(np.uint8)


def _soft_render_slot_vectors(vector: Any, *, resolution: int = 64) -> Any:
    """Differentiably rasterize normalized slot vectors to material fractions."""

    import torch

    axis = torch.linspace(-0.5, 0.5, resolution, device=vector.device, dtype=vector.dtype)
    yy, xx = torch.meshgrid(axis, axis, indexing="ij")
    material = torch.ones((vector.shape[0], resolution, resolution), device=vector.device, dtype=vector.dtype)
    for slot_index in range(2):
        slot = vector[:, slot_index * 7:(slot_index + 1) * 7]
        present = torch.sigmoid(8.0 * slot[:, 0])[:, None, None]
        center_x = 0.20 * torch.tanh(slot[:, 2])[:, None, None]
        center_y = 0.20 * torch.tanh(slot[:, 3])[:, None, None]
        area = (0.04 + 0.18 * torch.sigmoid(slot[:, 4]))[:, None, None]
        aspect = (1.0 + 2.0 * torch.sigmoid(slot[:, 5]))[:, None, None]
        angle = (torch.pi / 4.0 * torch.tanh(slot[:, 6]))[:, None, None]
        semi_minor = torch.sqrt(area / (torch.pi * aspect))
        semi_major = semi_minor * aspect
        dx = xx[None] - center_x
        dy = yy[None] - center_y
        cos_angle, sin_angle = angle.cos(), angle.sin()
        rotated_x = cos_angle * dx + sin_angle * dy
        rotated_y = -sin_angle * dx + cos_angle * dy
        level = 1.0 - (rotated_x / semi_major).square() - (rotated_y / semi_minor).square()
        air = present * torch.sigmoid(30.0 * level)
        material = material * (1.0 - air)
    return material


def _make_parametric_pwe_guidance(
    operator: Any,
    *,
    target_center: float,
    target_gap: float,
    step_size: float,
    gradient_clip: float = 1.0,
) -> Any:
    import torch

    def callback(x0: Any, timestep: Any) -> Any:
        del timestep
        variable = x0.detach().clone().requires_grad_(True)
        fraction = _soft_render_slot_vectors(variable)
        edges = operator.evaluate(fraction)[0]
        loss, _ = target_band_objective(
            edges, target_center=target_center, target_gap=target_gap,
        )
        gradient = torch.autograd.grad(loss.sum(), variable)[0]
        norm = gradient.flatten(1).norm(dim=1, keepdim=True).clamp_min(1.0e-12)
        scale = torch.clamp(norm, max=float(gradient_clip))
        normalized = gradient / norm * scale
        return torch.clamp(variable - float(step_size) * normalized, -1.0, 1.0).detach()

    return callback


def sample_checkpoint(
    checkpoint: str | Path,
    output: str | Path,
    *,
    pairs: tuple[int, ...] = (2, 3, 4),
    target_frequencies: tuple[float, ...] = (0.47, 0.52, 0.57),
    count: int = 16,
    batch_size: int = 8,
    seed: int = 20261120,
    device_name: str = "cuda",
    guidance: str = "plain",
    target_gap: float = 0.0,
    pwe_step_size: float = 0.01,
    save_trajectory: bool = False,
) -> dict[str, Any]:
    import torch

    if len(pairs) != len(target_frequencies) or not pairs:
        raise ValueError("pairs and target_frequencies must have the same non-zero length")
    if guidance not in {"plain", "pwe"}:
        raise ValueError("guidance must be plain or pwe")
    checkpoint_path = Path(checkpoint)
    output_path = Path(output)
    if output_path.exists():
        existing = {item.name for item in output_path.iterdir()}
        if existing - {"run.log"}:
            raise FileExistsError(output_path)
        if (output_path / "run.log").exists():
            (output_path / "run.log").unlink()
    device = torch.device(device_name)
    saved = torch.load(checkpoint_path, map_location=device, weights_only=False)
    model, model_name = _build_model(saved, device)
    scheduler_cfg = dict(saved["config"]["diffusion"])
    scheduler = NoiseScheduler(torch=torch, device=device, **scheduler_cfg)
    sampler = DiffusionSampler(scheduler)
    output_path.mkdir(parents=True, exist_ok=True)
    identity = {
        "schema": "exp_inv_024_generation_v1",
        "checkpoint_sha256": hashlib.sha256(checkpoint_path.read_bytes()).hexdigest(),
        "model_name": model_name,
        "pairs": list(pairs),
        "target_frequencies": list(target_frequencies),
        "count_per_pair": int(count),
        "batch_size": int(batch_size),
        "seed": int(seed),
        "guidance": guidance,
        "save_trajectory": bool(save_trajectory),
    }
    (output_path / "identity.json").write_text(json.dumps(identity, indent=2) + "\n", encoding="utf-8")
    summary: list[dict[str, Any]] = []
    points, _ = build_full_bz_grid(9)
    for pair, target in zip(pairs, target_frequencies):
        generated: list[np.ndarray] = []
        for start in range(0, int(count), int(batch_size)):
            size = min(int(batch_size), int(count) - start)
            condition = _condition(int(pair), size, device=device)
            callback = None
            trajectory: list[np.ndarray] = []
            if save_trajectory and start == 0:
                capture = {int(scheduler.num_train_timesteps * fraction)
                           for fraction in (1.0, 0.8, 0.6, 0.4, 0.2, 0.0)}

                def capture_callback(step: int, value: Any) -> None:
                    if int(step) in capture:
                        trajectory.append(value[0].detach().cpu().numpy().copy())

                trajectory_callback = capture_callback
            else:
                trajectory_callback = None
            if guidance == "pwe":
                operator = BlochEdgeOperator((64, 64), points, cutoff=3, lower_band=int(pair))
                if model_name == "periodic_conditional_ddpm_grid":
                    callback = make_x0_pwe_guidance(
                        operator, target_center=float(target), target_gap=float(target_gap),
                        step_size=float(pwe_step_size),
                    )
                else:
                    callback = _make_parametric_pwe_guidance(
                        operator, target_center=float(target), target_gap=float(target_gap),
                        step_size=float(pwe_step_size),
                    )
            samples = sampler.sample(
                model=model, condition=condition, num_samples=size,
                seed=int(seed) + int(pair) * 10000 + start,
                device=device, clip_x0=True, variance_type="posterior",
                trajectory_callback=trajectory_callback,
                guidance_callback=callback,
            )
            raw = samples.detach().cpu().numpy()
            if model_name == "parametric_diffusion_dit":
                masks = np.stack([_render_slot_vector(item, start + i) for i, item in enumerate(raw)])
                generated.append(raw)
            else:
                masks = (raw[:, 0] > 0.0).astype(np.uint8)
            pair_dir = output_path / f"b{pair}_b{pair + 1}"
            pair_dir.mkdir(exist_ok=True)
            mask_path = pair_dir / "samples.npz"
            if start == 0:
                np.savez_compressed(mask_path, binary_mask=masks, raw=raw,
                                    lower_band=int(pair), target_frequency=float(target),
                                    seed=int(seed))
            else:
                with np.load(mask_path) as previous:
                    old_masks, old_raw = previous["binary_mask"], previous["raw"]
                np.savez_compressed(mask_path, binary_mask=np.concatenate([old_masks, masks]),
                                    raw=np.concatenate([old_raw, raw]), lower_band=int(pair),
                                    target_frequency=float(target), seed=int(seed))
            if trajectory:
                np.savez_compressed(pair_dir / "trajectory.npz",
                                    frames=np.stack(trajectory), lower_band=int(pair),
                                    target_frequency=float(target), seed=int(seed))
        summary.append({"lower_band": int(pair), "target_frequency": float(target),
                        "count": int(count), "seed": int(seed), "guidance": guidance})
    result = {"status": "sampling_complete", **identity, "pairs": summary}
    (output_path / "metrics.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pairs", type=int, nargs="+", default=(2, 3, 4))
    parser.add_argument("--target-frequencies", type=float, nargs="+", default=(0.47, 0.52, 0.57))
    parser.add_argument("--count", type=int, default=16)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--seed", type=int, default=20261120)
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--guidance", choices=("plain", "pwe"), default="plain")
    parser.add_argument("--target-gap", type=float, default=0.0)
    parser.add_argument("--pwe-step-size", type=float, default=0.01)
    parser.add_argument("--save-trajectory", action="store_true")
    args = parser.parse_args()
    print(json.dumps(sample_checkpoint(
        args.checkpoint, args.output, pairs=tuple(args.pairs),
        target_frequencies=tuple(args.target_frequencies), count=args.count,
        batch_size=args.batch_size, seed=args.seed, device_name=args.device,
        guidance=args.guidance, target_gap=args.target_gap,
        pwe_step_size=args.pwe_step_size, save_trajectory=args.save_trajectory,
    ), indent=2))


if __name__ == "__main__":
    main()
