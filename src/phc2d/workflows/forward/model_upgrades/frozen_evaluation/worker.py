"""Run a frozen shard and persist per-sample and per-band evidence."""

from __future__ import annotations

import os
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from phc2d.artifacts.evidence_paths import relative_evidence_path as _relative
from phc2d.artifacts.evidence_paths import resolve_evidence_path as _resolve
from phc2d.artifacts.forward_tables import read_csv_rows as _read_csv
from phc2d.data.full_cell_mixed import file_sha256 as _sha256
from phc2d.forward.checkpoints import load_full_cell_checkpoint as _checkpoint_payload
from phc2d.models import build_model, get_model_spec
from phc2d.training import DeviceConfig, resolve_device
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.evidence import (
    _write_csv,
    _write_json,
)
from phc2d.workflows.forward.model_upgrades.frozen_evaluation.prediction import _evaluate_cell


def run_evaluation_shard(
    campaign_dir: str | Path,
    *,
    shard_id: int,
    repository_root: str | Path = ".",
) -> Path:
    """Evaluate all frozen cells assigned to one single-GPU shard."""

    root = Path(repository_root).resolve()
    campaign = _resolve(root, campaign_dir)
    config = yaml.safe_load((campaign / "config.resolved.yaml").read_text(encoding="utf-8"))
    plan = _read_csv(campaign / "evaluation_plan.csv")
    selected = [
        row for row in plan
        if row["planned_status"] == "planned" and int(row["shard_id"]) == int(shard_id)
    ]
    if not selected:
        raise RuntimeError(f"evaluation shard {shard_id} has no planned cells")
    out = campaign / "shards" / f"shard_{int(shard_id):02d}"
    out.mkdir(parents=True, exist_ok=False)
    import torch

    device_info = resolve_device(
        DeviceConfig(
            device="cuda:0",
            require_accelerator=True,
            precision="fp32",
            amp_enabled=False,
            tf32_enabled=False,
            num_workers=4,
            pin_memory=True,
        ),
        torch_module=torch,
    )
    torch.cuda.reset_peak_memory_stats(device_info.torch_device)
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in selected:
        grouped[row["source_id"]].append(row)
    result_rows: list[dict[str, Any]] = []
    band_rows: list[dict[str, Any]] = []
    evaluation_ids: list[str] = []
    dataset_indices: list[np.ndarray] = []
    sample_mre: list[np.ndarray] = []
    started = time.perf_counter()
    for source_id in sorted(grouped):
        rows = sorted(grouped[source_id], key=lambda row: int(row["evaluation_index"]))
        first = rows[0]
        checkpoint = _resolve(root, first["checkpoint_path"])
        if _sha256(checkpoint) != first["checkpoint_sha256"]:
            raise RuntimeError(f"checkpoint changed after evaluation freeze: {checkpoint}")
        payload = _checkpoint_payload(checkpoint, device=device_info.torch_device, torch=torch)
        if str(payload.get("model_name")) != first["model"]:
            raise RuntimeError(f"checkpoint model identity mismatch: {source_id}")
        spec = get_model_spec(first["model"])
        model_kwargs = dict(payload["model_params"])
        if spec.accepts_k_points:
            model_kwargs["k_points"] = payload.get("k_points")
        model = build_model(
            spec.name,
            input_shape=tuple(payload["input_shape"]),
            output_shape=tuple(payload["output_shape"]),
            **model_kwargs,
        ).to(device_info.torch_device)
        model.load_state_dict(payload["state_dict"])
        parameter_count = int(sum(parameter.numel() for parameter in model.parameters()))
        for row in rows:
            metrics, per_band, indices, values = _evaluate_cell(
                model=model,
                model_spec=spec,
                payload=payload,
                row=row,
                dataset_contract=dict(config["datasets"])[row["target_lane"]],
                root=root,
                device_info=device_info,
                torch=torch,
            )
            result_rows.append(
                {
                    **row,
                    **metrics,
                    "status": "completed",
                    "fine_tuned": False,
                    "parameter_count": parameter_count,
                }
            )
            band_rows.extend(per_band)
            evaluation_ids.append(row["evaluation_id"])
            dataset_indices.append(indices)
            sample_mre.append(values)
            _write_csv(out / "history.csv", result_rows)
    _write_csv(out / "evaluation_cells.csv", result_rows)
    _write_csv(out / "per_band_metrics.csv", band_rows)
    with (out / "sample_metrics.npz").open("wb") as handle:
        np.savez_compressed(
            handle,
            evaluation_ids=np.asarray(evaluation_ids),
            dataset_indices=np.stack(dataset_indices),
            sample_mre_pct=np.stack(sample_mre),
        )
    wall = time.perf_counter() - started
    peak = float(torch.cuda.max_memory_allocated(device_info.torch_device) / (1024**2))
    _write_json(
        out / "metrics.json",
        {
            "completed_cells": len(result_rows),
            "wall_time_total_s": wall,
            "eval_time_total_s": sum(float(row["eval_time_s"]) for row in result_rows),
            "peak_gpu_memory_mb": peak,
        },
    )
    _write_json(
        out / "results.json",
        {
            "status": "formal_upgrade_50k_evaluation_shard_success",
            "shard_id": int(shard_id),
            "completed_cells": len(result_rows),
            "plan_hash": config["plan_hash"],
        },
    )
    _write_json(
        out / "run.meta.json",
        {
            "script": "python -m phc2d.forward.full_cell_upgrade_50k_evaluation run-shard",
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
            "slurm_array_task_id": os.environ.get("SLURM_ARRAY_TASK_ID"),
            **device_info.metadata(),
        },
    )
    (out / "config.resolved.yaml").write_text(
        yaml.safe_dump({"campaign": _relative(root, campaign), "shard_id": int(shard_id)}, sort_keys=False),
        encoding="utf-8",
    )
    (out / "run.log").write_text("frozen upgrade 50k evaluation shard completed.\n", encoding="utf-8")
    return out
