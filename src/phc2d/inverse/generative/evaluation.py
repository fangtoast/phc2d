"""Evaluate sampled inverse candidates and persist replay metrics.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import (
    Any,
    Mapping,
)

import numpy as np

from phc2d.inverse.config import (
    GenerativeInverseConfig,
    load_inverse_run_config,
)
from phc2d.inverse.generative.condition_ids import (
    replay_seed,
    surrogate_seed,
)
from phc2d.inverse.generative.generator_loading import resolve_sample_run
from phc2d.inverse.generative.run_artifacts import (
    finalize_run_meta,
    write_history,
)
from phc2d.inverse.generative.sampling import run_inverse_sample
from phc2d.inverse.generative.surrogate_ranking import relative_mre
from phc2d.inverse.generative.training_config import (
    device_metadata_with_peak,
    resolve_runtime_device,
)
from phc2d.inverse.runtime_support import (
    _to_jsonable,
    require_torch,
)
from phc2d.inverse.surrogate_runtime import MockSurrogate
from phc2d.plot import plot_metric_report
from phc2d.runs import (
    ensure_figures_dir,
    setup_logging,
    write_metrics,
    write_results,
)
from phc2d.surrogates import predict_bands_torch
from phc2d.training import (
    ResolvedDeviceInfo,
    collect_device_metadata,
    synchronize_device,
)


def replay_one_target(
    cfg: GenerativeInverseConfig,
    target_payload: Mapping[str, Any],
    target: np.ndarray,
    target_id: str,
    target_index: int,
    *,
    torch: Any,
    device_info: ResolvedDeviceInfo,
) -> dict[str, Any]:
    candidates = np.asarray(target_payload.get("candidates", []), dtype=np.float32)
    if candidates.size == 0:
        candidates = np.asarray(target_payload.get("raw_candidates", []), dtype=np.float32)
    if candidates.size == 0:
        raise ValueError(f"Target {target_id} has no candidates")

    selected_indices = [int(item) for item in target_payload.get("selected_indices", [])][: cfg.surrogate_top_m]
    if not selected_indices:
        selected_indices = list(range(min(cfg.surrogate_top_m, int(candidates.shape[0]))))
    selected = candidates[selected_indices]
    if selected.ndim != 2:
        selected = selected.reshape(selected.shape[0], -1)

    surrogate = MockSurrogate(
        input_dim=int(selected.shape[1]),
        target_shape=tuple(target.shape),
        seed=surrogate_seed(cfg, target_id, target_index),
        torch=torch,
        device=device_info.torch_device,
    )
    selected_tensor = torch.as_tensor(selected, dtype=torch.float32, device=device_info.torch_device)
    target_tensor = torch.as_tensor(target, dtype=torch.float32, device=device_info.torch_device).reshape(1, -1)
    synchronize_device(device_info.torch_device, torch_module=torch)
    surrogate_pred_tensor = predict_bands_torch(surrogate, selected_tensor, no_grad=True)
    synchronize_device(device_info.torch_device, torch_module=torch)
    surrogate_pred = surrogate_pred_tensor.detach().cpu().numpy().astype(np.float32)
    target_flat = target_tensor.expand_as(surrogate_pred_tensor.reshape(int(surrogate_pred_tensor.shape[0]), -1))
    surrogate_errors_tensor = torch.abs(surrogate_pred_tensor.reshape(int(surrogate_pred_tensor.shape[0]), -1) - target_flat) / torch.clamp(torch.abs(target_flat), min=1.0e-8)
    surrogate_errors = surrogate_errors_tensor.mean(dim=1).detach().cpu().numpy().astype(np.float32)

    replay_rng = np.random.default_rng(replay_seed(cfg, target_id, target_index))
    noise_scale = float(cfg.ranking.get("replay_noise", cfg.threshold / 2.0))
    replay_pred = surrogate_pred + noise_scale * replay_rng.normal(size=surrogate_pred.shape)
    replay_errors = relative_mre(replay_pred, target).reshape(replay_pred.shape[0], -1).mean(axis=1)

    return {
        "selected_indices": selected_indices,
        "best_of_k_surrogate_mre": float(np.min(surrogate_errors)),
        "best_of_k_replay_mre": float(np.min(replay_errors)),
        "surrogate_replay_gap": float(np.min(replay_errors) - np.min(surrogate_errors)),
        "surrogate_errors": _to_jsonable(surrogate_errors),
        "replay_errors": _to_jsonable(replay_errors),
        "mpb_replay_time_per_candidate_s": 0.0,
    }


def run_inverse_eval(config_path: str | Path, *, selected_only: bool = True) -> Path:
    cfg = load_inverse_run_config(config_path)
    if not cfg.replay_enabled:
        raise ValueError(
            "`phc2d inverse eval` writes replay metrics and requires replay.enabled=true. "
            "Use `phc2d inverse sample` for surrogate-only inverse results."
        )
    torch = require_torch()
    device_info = resolve_runtime_device(cfg, torch)
    run_dir = resolve_sample_run(cfg)
    if run_dir is None:
        run_dir = run_inverse_sample(config_path)

    run_start = datetime.now().astimezone()
    run_meta = {
        "script": "phc2d inverse eval",
        "config_path": str(cfg.source_path),
        "dataset_path": str(cfg.dataset_path),
        "experiment_id": cfg.experiment_id,
        "validation_boundary": "inverse_chain_smoke",
        "pid": os.getpid(),
        "start_timestamp": run_start.isoformat(),
        **collect_device_metadata(device_info, cfg.runtime),
    }
    logger = setup_logging(
        log_file=run_dir / "run.log",
        run_meta=run_meta,
    )
    ensure_figures_dir(run_dir)

    payload_path = run_dir / "candidates.json"
    payload = json.loads(payload_path.read_text(encoding="utf-8"))
    targets = [dict(item) for item in payload.get("targets", [])]
    if not targets:
        raise ValueError(f"No candidates found in {payload_path}")

    wall_start = time.perf_counter()
    replay_rows: list[dict[str, Any]] = []
    for item in targets:
        target_id = str(item.get("target_id", "unknown"))
        target_index = int(item.get("target_index", 0))
        condition = dict(item.get("condition", {}))
        target = np.asarray(condition.get(cfg.condition_target, []), dtype=np.float32)
        if target.size == 0:
            continue

        eval_start = time.perf_counter()
        replay_payload = replay_one_target(
            cfg,
            target_payload=item,
            target=target,
            target_id=target_id,
            target_index=target_index,
            torch=torch,
            device_info=device_info,
        )
        wall_time = float(time.perf_counter() - eval_start)
        replay_payload["mpb_replay_time_s"] = wall_time
        replay_payload["mpb_replay_time_per_candidate_s"] = wall_time / max(
            len(replay_payload.get("selected_indices", [])), 1
        )

        if selected_only:
            item["selected_indices"] = replay_payload.get("selected_indices", [])
        item["replay"] = replay_payload
        replay_rows.append(
            {
                "target_id": target_id,
                "target_index": target_index,
                "best_of_k_surrogate_mre": float(replay_payload["best_of_k_surrogate_mre"]),
                "best_of_k_replay_mre": float(replay_payload["best_of_k_replay_mre"]),
                "surrogate_replay_gap": float(replay_payload["surrogate_replay_gap"]),
                "mpb_replay_time_s": float(wall_time),
            }
        )

    if replay_rows:
        best_surrogate = float(np.mean([row["best_of_k_surrogate_mre"] for row in replay_rows]))
        best_replay = float(np.mean([row["best_of_k_replay_mre"] for row in replay_rows]))
        replay_gap = float(np.mean([row["surrogate_replay_gap"] for row in replay_rows]))
        mpb_time = float(sum(row["mpb_replay_time_s"] for row in replay_rows))
    else:
        best_surrogate = 0.0
        best_replay = 0.0
        replay_gap = 0.0
        mpb_time = 0.0

    metrics = {
        "best_of_k_surrogate_mre": best_surrogate,
        "best_of_k_replay_mre": best_replay,
        "surrogate_replay_gap": replay_gap,
        "mpb_replay_time_s": mpb_time,
        "mpb_replay_time_per_candidate_s": float(mpb_time / max(len(replay_rows), 1)),
        "wall_time_total_s": float(time.perf_counter() - wall_start),
        "batch_size": int(cfg.surrogate_top_m),
        "effective_batch_size": int(cfg.surrogate_top_m),
        **device_metadata_with_peak(device_info, torch),
    }
    write_metrics(run_dir, metrics)
    write_results(
        run_dir,
        {
            "action": "inverse eval",
            "stage": "replay",
            "run_dir": str(run_dir),
            "targets": replay_rows,
            "replay_enabled": bool(cfg.replay_enabled),
        },
    )
    write_history(
        run_dir / "history.csv",
        [
            {
                "stage": "eval",
                "target_id": row["target_id"],
                "target_index": int(row["target_index"]),
                "mpb_replay_time_s": float(row["mpb_replay_time_s"]),
                "surrogate_replay_gap": float(row["surrogate_replay_gap"]),
            }
            for row in replay_rows
        ],
    )
    payload_path.write_text(
        json.dumps({"version": 1, "targets": targets}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    try:
        plot_metric_report(metrics, run_dir / "figures" / "metrics.png", title="inverse eval metrics")
    except Exception:
        logger.warning("Could not write inverse eval metric figure.")
    logger.info("Inverse eval finished: %s", run_dir)
    run_meta.update(metrics)
    finalize_run_meta(run_dir, run_meta, wall_time_s=float(time.perf_counter() - wall_start))
    return run_dir
