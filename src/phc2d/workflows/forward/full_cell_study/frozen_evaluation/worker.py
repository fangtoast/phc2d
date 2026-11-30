"""Evaluate and checkpoint one shard of the frozen scale study."""

from __future__ import annotations

import hashlib
import math
import os
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from phc2d.artifacts.evidence_paths import relative_evidence_path as _relative
from phc2d.artifacts.evidence_paths import resolve_evidence_path as _resolve
from phc2d.artifacts.forward_tables import read_csv_rows as _read_csv
from phc2d.data.full_cell_mixed import file_sha256 as _sha256_file
from phc2d.forward.checkpoints import read_full_cell_weights
from phc2d.forward.datasets import FullCellH5Dataset
from phc2d.models import build_model
from phc2d.training import DeviceConfig, resolve_device
from phc2d.workflows.forward.full_cell_study.cross_evaluation import THRESHOLDS
from phc2d.workflows.forward.full_cell_study.frozen_evaluation.evidence import (
    _write_csv,
    _write_json,
)


def _evaluate_samples(model: Any, loader: Any, *, device: Any, mean: Any, std: Any, torch: Any) -> tuple[dict[str, float], np.ndarray, np.ndarray, np.ndarray]:
    model.eval()
    sample_mre: list[np.ndarray] = []
    sample_mae: list[np.ndarray] = []
    sample_mse: list[np.ndarray] = []
    normalized_squared = 0.0
    count = 0
    started = time.perf_counter()
    with torch.no_grad():
        for xb, yb in loader:
            xb = xb.to(device, non_blocking=True)
            yb = yb.to(device, non_blocking=True)
            prediction_norm = model(xb)
            normalized_squared += float(torch.sum((prediction_norm - yb) ** 2).detach().cpu())
            prediction = prediction_norm * std + mean
            target = yb * std + mean
            difference = prediction - target
            sample_mre.append(
                (100.0 * torch.mean(torch.abs(difference[..., 1:]) / torch.clamp(torch.abs(target[..., 1:]), min=1.0e-8), dim=(1, 2))).detach().cpu().numpy()
            )
            sample_mae.append(torch.mean(torch.abs(difference), dim=(1, 2)).detach().cpu().numpy())
            sample_mse.append(torch.mean(difference * difference, dim=(1, 2)).detach().cpu().numpy())
            count += int(target.numel())
    mre = np.concatenate(sample_mre).astype(np.float32, copy=False)
    mae = np.concatenate(sample_mae).astype(np.float32, copy=False)
    mse = np.concatenate(sample_mse).astype(np.float32, copy=False)
    metrics = {
        "bands_2_10_mre_pct": float(np.mean(mre)),
        "mae": float(np.mean(mae)),
        "rmse": float(np.sqrt(np.mean(mse))),
        "normalized_mse": normalized_squared / max(count, 1),
        "inference_time_s": time.perf_counter() - started,
        "sample_count": int(mre.size),
    }
    return metrics, mre, mae, mse


def run_evaluation_shard(
    *,
    campaign_dir: str | Path,
    shard_id: int,
    repository_root: str | Path = ".",
    device: str = "cuda:0",
) -> Path:
    root = Path(repository_root).resolve()
    campaign = _resolve(root, campaign_dir)
    resolved = yaml.safe_load((campaign / "config.resolved.yaml").read_text(encoding="utf-8"))
    plan = _read_csv(campaign / "evaluation_plan.csv")
    selected = [
        row
        for row in plan
        if row["planned_status"] == "planned" and int(row["shard_id"]) == int(shard_id)
    ]
    if not selected:
        raise RuntimeError(f"shard {shard_id} has no executable cells")
    out = campaign / "shards" / f"shard_{int(shard_id):02d}"
    out.mkdir(parents=True, exist_ok=True)
    _write_json(
        out / "shard_status.json",
        {
            "status": "running",
            "shard_id": int(shard_id),
            "planned_cells": len(selected),
            "completed_cells": 0,
            "failed_cells": 0,
            "heartbeat_at": time.time(),
        },
    )
    import h5py
    import torch
    from torch.utils.data import DataLoader

    device_info = resolve_device(
        DeviceConfig(
            device=device,
            require_accelerator=device.startswith("cuda"),
            precision="fp32",
            amp_enabled=False,
            tf32_enabled=False,
            num_workers=4,
            pin_memory=True,
        ),
        torch_module=torch,
    )
    dataset_paths = {
        "binary": _resolve(root, resolved["paths"]["binary_dataset"]),
        "graded": _resolve(root, resolved["paths"]["graded_dataset"]),
    }
    dataset_indices: dict[str, np.ndarray] = {}
    dataset_index_hashes: dict[str, str] = {}
    for lane, path in dataset_paths.items():
        if path.stat().st_size != int(resolved["dataset_size_bytes"][lane]):
            raise RuntimeError(f"dataset size changed after the plan hash gate: {path}")
        with h5py.File(path, "r") as handle:
            indices = np.asarray(handle["idx_test"], dtype=np.int64)
        dataset_indices[lane] = indices
        dataset_index_hashes[lane] = hashlib.sha256(indices.tobytes()).hexdigest()

    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in selected:
        grouped[row["source_id"]].append(row)
    result_rows: list[dict[str, Any]] = []
    sample_ids: list[str] = []
    sample_mre_rows: list[np.ndarray] = []
    sample_mae_rows: list[np.ndarray] = []
    sample_mse_rows: list[np.ndarray] = []
    started = time.perf_counter()
    try:
        for source_id in sorted(grouped):
            source_rows = sorted(grouped[source_id], key=lambda row: int(row["plan_index"]))
            first = source_rows[0]
            checkpoint_path = _resolve(root, first["checkpoint_path"])
            if _sha256_file(checkpoint_path) != first["checkpoint_sha256"]:
                raise RuntimeError(f"checkpoint SHA-256 changed: {checkpoint_path}")
            checkpoint = read_full_cell_weights(checkpoint_path, device=device_info.torch_device, torch=torch)
            if str(checkpoint.get("model_name")) != first["model"]:
                raise RuntimeError(f"checkpoint model identity mismatch: {checkpoint_path}")
            model = build_model(
                first["model"],
                input_shape=tuple(int(value) for value in checkpoint["input_shape"]),
                output_shape=tuple(int(value) for value in checkpoint["output_shape"]),
                **dict(checkpoint["model_params"]),
            ).to(device_info.torch_device)
            model.load_state_dict(checkpoint["state_dict"])
            mean = checkpoint["target_mean"].to(device_info.torch_device)
            std = checkpoint["target_std"].to(device_info.torch_device)
            for row in source_rows:
                lane = row["target_lane"]
                target = row["target_representation"]
                resolution = int(row["evaluation_resolution"])
                layout = "flat" if row["model"] in {"mlp", "res_mlp_wide"} else "image"
                dataset = FullCellH5Dataset(
                    dataset_paths[lane],
                    dataset_indices[lane],
                    grid_field=f"material_weight_grid_{resolution}",
                    layout=layout,
                    sampling="deterministic_threshold" if target.startswith("t0") else "continuous",
                    threshold=THRESHOLDS.get(target),
                    target_mean=mean.detach().cpu().numpy(),
                    target_std=std.detach().cpu().numpy(),
                )
                loader = DataLoader(dataset, batch_size=64, shuffle=False, num_workers=4, pin_memory=True)
                metrics, sample_mre, sample_mae, sample_mse = _evaluate_samples(
                    model,
                    loader,
                    device=device_info.torch_device,
                    mean=mean,
                    std=std,
                    torch=torch,
                )
                if not all(math.isfinite(float(metrics[key])) for key in ("bands_2_10_mre_pct", "mae", "rmse")):
                    raise RuntimeError(f"non-finite evaluation metrics: {row['evaluation_id']}")
                result_rows.append(
                    {
                        **row,
                        "status": "completed",
                        **metrics,
                        "test_indices_sha256": dataset_index_hashes[lane],
                        "source_normalization_reused": True,
                        "fine_tuned": False,
                        "selection_influence": False,
                    }
                )
                sample_ids.append(row["evaluation_id"])
                sample_mre_rows.append(sample_mre)
                sample_mae_rows.append(sample_mae)
                sample_mse_rows.append(sample_mse)
                _write_csv(out / "history.csv", result_rows)
                _write_json(
                    out / "shard_status.json",
                    {
                        "status": "running",
                        "shard_id": int(shard_id),
                        "planned_cells": len(selected),
                        "completed_cells": len(result_rows),
                        "failed_cells": 0,
                        "heartbeat_at": time.time(),
                    },
                )
        _write_csv(out / "evaluation_cells.csv", result_rows)
        npz_tmp = out / "sample_metrics.npz.tmp"
        with npz_tmp.open("wb") as handle:
            np.savez_compressed(
                handle,
                evaluation_ids=np.asarray(sample_ids),
                sample_mre_pct=np.stack(sample_mre_rows),
                sample_mae=np.stack(sample_mae_rows),
                sample_mse=np.stack(sample_mse_rows),
            )
        os.replace(npz_tmp, out / "sample_metrics.npz")
        wall_time = time.perf_counter() - started
        _write_json(
            out / "metrics.json",
            {
                "planned_cells": len(selected),
                "completed_cells": len(result_rows),
                "failed_cells": 0,
                "wall_time_total_s": wall_time,
                "inference_time_total_s": sum(float(row["inference_time_s"]) for row in result_rows),
                "throughput_cells_per_s": len(result_rows) / max(wall_time, 1.0e-12),
            },
        )
        _write_json(
            out / "results.json",
            {
                "status": "formal_evaluation_shard_success",
                "shard_id": int(shard_id),
                "completed_cells": len(result_rows),
                "failed_cells": 0,
                "plan_hash": resolved["plan_hash"],
            },
        )
        _write_json(
            out / "run.meta.json",
            {
                "script": "python -m phc2d.forward.full_cell_50k_evaluation run-shard",
                "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
                "slurm_array_task_id": os.environ.get("SLURM_ARRAY_TASK_ID"),
                "slurm_node": os.environ.get("SLURM_JOB_NODELIST"),
                "deployed_git_commit": os.environ.get("PHC2D_DEPLOYED_GIT_COMMIT"),
                **device_info.metadata(),
            },
        )
        (out / "config.resolved.yaml").write_text(
            yaml.safe_dump({"campaign": _relative(root, campaign), "shard_id": int(shard_id), "device": device}, sort_keys=False),
            encoding="utf-8",
        )
        _write_json(
            out / "shard_status.json",
            {
                "status": "complete",
                "shard_id": int(shard_id),
                "planned_cells": len(selected),
                "completed_cells": len(result_rows),
                "failed_cells": 0,
                "wall_time_total_s": wall_time,
                "heartbeat_at": time.time(),
            },
        )
    except Exception as error:
        _write_json(
            out / "shard_status.json",
            {
                "status": "failed",
                "shard_id": int(shard_id),
                "planned_cells": len(selected),
                "completed_cells": len(result_rows),
                "failed_cells": 1,
                "error": f"{type(error).__name__}: {error}",
                "heartbeat_at": time.time(),
            },
        )
        raise
    return out
