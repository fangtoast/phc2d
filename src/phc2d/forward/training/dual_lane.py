"""Balanced binary/graded Full-Wh training for the dual-lane operator.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import yaml

from phc2d.data.full_cell_mixed import file_sha256 as _sha256_checkpoint
from phc2d.forward.checkpoints import read_full_cell_weights
from phc2d.forward.evaluation.frequency_weighted import evaluate_frequency_weighted_predictions
from phc2d.forward.inference import evaluate_full_cell_model
from phc2d.forward.losses.frequency_weighted import (
    FrequencyWeightedLossConfig,
    bounded_inverse_frequency_loss,
    precompute_frequency_centers,
    resolve_frequency_weighted_loss_config,
)
from phc2d.forward.losses.gap_aware import (
    GapAwareLossConfig,
    gap_aware_spectrum_loss,
    resolve_gap_aware_loss_config,
)
from phc2d.forward.training.dual_lane_contracts import (
    LANES,
)
from phc2d.forward.training.dual_lane_contracts import (
    dual_lane_convergence_record as _dual_lane_convergence_record,
)
from phc2d.forward.training.dual_lane_contracts import (
    make_dual_lane_dataset as _dataset,
)
from phc2d.forward.training.dual_lane_contracts import (
    read_dual_lane_contracts as _lane_contracts,
)
from phc2d.forward.training.dual_lane_contracts import (
    validate_and_resolve_dual_lane as _validate_and_resolve,
)
from phc2d.forward.training.dual_lane_epochs import (
    DualLaneTrainingContext as _DualLaneTrainingContext,
)
from phc2d.forward.training.dual_lane_epochs import (
    FrequencyCenterDataset as _FrequencyCenterDataset,
)
from phc2d.forward.training.dual_lane_epochs import (
    dual_lane_training_loss as _dual_lane_training_loss,
)
from phc2d.forward.training.dual_lane_epochs import (
    gap_evaluation_kwargs as _gap_evaluation_kwargs,
)
from phc2d.forward.training.dual_lane_epochs import (
    run_dual_lane_epochs as _run_dual_lane_epochs,
)
from phc2d.forward.training.dual_lane_outputs import (
    finalize_dual_lane_run as _finalize_dual_lane_run,
)
from phc2d.forward.training.dual_lane_outputs import (
    write_csv as _write_csv,
)
from phc2d.forward.training.dual_lane_outputs import (
    write_frequency_validation_artifacts as _write_frequency_validation_artifacts,
)
from phc2d.forward.training.dual_lane_outputs import (
    write_terminal_checkpoint as _write_terminal_checkpoint,
)
from phc2d.forward.training.dual_lane_recovery import (
    recover_fixed_200_finalizer as _recover_fixed_200_finalizer,
)
from phc2d.forward.training.epochs import epoch_100_continue_decision
from phc2d.forward.training.history import git_commit as _git_commit
from phc2d.forward.training.history import plot_history as _plot_history
from phc2d.forward.training.history import write_history as _write_history
from phc2d.models import build_model, describe_model_identity, get_model_spec
from phc2d.runs import (
    RUN_LOG_NAME,
    ensure_figures_dir,
    make_run_dir,
    setup_logging,
    validate_run_artifacts,
    write_metrics,
    write_resolved_config,
    write_results,
    write_run_meta,
)
from phc2d.training import DeviceConfig, resolve_device


def recover_fixed_200_finalizer(
    run_dir: str | Path,
    *,
    source_slurm_job_id: str | None = None,
) -> Path:
    """Compatibility facade for artifact-only fixed-200 recovery."""

    return _recover_fixed_200_finalizer(
        run_dir,
        source_slurm_job_id=source_slurm_job_id,
        contract_reader=_lane_contracts,
    )


def run_full_cell_dual_lane(
    config_path: Path,
    *,
    seed: int,
    head_kind: str,
    run_dir: Path,
    admission_probe: bool = False,
    warm_start_run: str | Path | None = None,
) -> Path:
    """Train or probe one balanced dual-lane model checkpoint."""

    config_file = Path(config_path)
    payload = yaml.safe_load(config_file.read_text(encoding="utf-8"))
    if not isinstance(payload, Mapping):
        raise ValueError("dual-lane config root must be a mapping")
    mutable_payload = dict(payload)
    if warm_start_run is not None:
        mutable_payload["continuation"] = {
            **dict(mutable_payload.get("continuation") or {}),
            "source_run": str(Path(warm_start_run).resolve()),
        }
    resolved = _validate_and_resolve(
        mutable_payload,
        seed=seed,
        admission_probe=admission_probe,
        head_kind=head_kind,
    )
    out = make_run_dir(
        str(resolved["experiment"]["experiment_id"]),
        runs_dir=resolved["output"].get("runs_dir", "runs"),
        run_dir=run_dir,
    )
    logger = setup_logging(
        log_file=out / RUN_LOG_NAME,
        run_meta={
            "script": "python -m phc2d.forward.full_cell_dual_lane",
            "config_path": str(config_file),
            "model": resolved["model"]["name"],
            "head_kind": head_kind,
            "seed": int(seed),
            "validation_boundary": "dual_lane_admission_probe" if admission_probe else "dual_lane_training",
        },
    )
    write_resolved_config(out, yaml.safe_dump(resolved, sort_keys=False, allow_unicode=True))
    ensure_figures_dir(out)

    import torch
    from torch.utils.data import DataLoader

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    device_info = resolve_device(DeviceConfig.from_mapping(resolved["runtime"]), torch_module=torch)
    device = device_info.torch_device
    contracts = _lane_contracts(resolved)
    spec = get_model_spec(str(resolved["model"]["name"]))
    reference = contracts["binary"]
    model = build_model(
        spec.name,
        input_shape=reference["grid_shape"],
        output_shape=reference["target_shape"],
        k_points=reference["k_points"],
        **dict(resolved["model"]["params"]),
    ).to(device)
    warm_start: dict[str, Any] | None = None
    if resolved.get("continuation"):
        from phc2d.forward.training.warm_start import load_weight_only_warm_start

        source_run = resolved["continuation"].get("source_run")
        if not source_run:
            raise ValueError("dual-lane continuation source_run is required")
        warm_start = load_weight_only_warm_start(
            source_run,
            expected_model=spec.name,
            expected_seed=seed,
            torch_module=torch,
            expected_source_experiment=resolved["continuation"].get("source_experiment"),
        )
        model.load_state_dict(warm_start["terminal_payload"]["state_dict"])
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=float(resolved["training"]["learning_rate"]),
        weight_decay=float(resolved["training"].get("weight_decay", 1.0e-5)),
    )
    half_batch = int(resolved["training"]["micro_batch_size"]) // 2
    loader_kwargs = {
        "batch_size": half_batch,
        "num_workers": int(device_info.num_workers),
        "pin_memory": bool(device_info.pin_memory),
    }
    loss_config = resolve_frequency_weighted_loss_config(resolved["training"].get("loss"))
    if loss_config is None:
        loss_config = resolve_gap_aware_loss_config(resolved["training"].get("loss"))
    frequency_config = (
        loss_config if isinstance(loss_config, FrequencyWeightedLossConfig)
        else resolve_frequency_weighted_loss_config(
            dict(resolved.get("evaluation") or {}).get("frequency_weighted_diagnostics")
        )
    )
    train_frequency_centers: dict[str, Any] | None = None
    val_frequency_centers: dict[str, Any] | None = None
    if frequency_config is not None:
        train_frequency_centers = {}
        val_frequency_centers = {}
        manifest_rows: list[dict[str, Any]] = []
        for lane in LANES:
            train_centers, train_ids = precompute_frequency_centers(
                contracts[lane]["path"], grid_field=contracts[lane]["grid_field"],
                indices=contracts[lane]["selected_train"], config=frequency_config,
            )
            val_centers, val_ids = precompute_frequency_centers(
                contracts[lane]["path"], grid_field=contracts[lane]["grid_field"],
                indices=contracts[lane]["idx_val"], config=frequency_config,
            )
            train_frequency_centers[lane] = torch.as_tensor(train_centers, dtype=torch.float32)
            val_frequency_centers[lane] = torch.as_tensor(val_centers, dtype=torch.float32)
            manifest_rows.extend(
                {"lane": lane, "split": split, "dataset_index": int(index), "sample_id": str(sample_id),
                 "frequency_center": float(center), "center_kind": frequency_config.center_kind}
                for split, indices, sample_ids, centers in (
                    ("train", contracts[lane]["selected_train"], train_ids, train_centers),
                    ("validation", contracts[lane]["idx_val"], val_ids, val_centers),
                )
                for index, sample_id, center in zip(indices, sample_ids, centers, strict=True)
            )
        with (out / "frequency_center_manifest.jsonl").open("w", encoding="utf-8") as handle:
            for row in manifest_rows:
                handle.write(json.dumps(row, sort_keys=True) + "\n")
    train_loaders = {
        lane: DataLoader(
            _FrequencyCenterDataset(_dataset(contracts[lane], resolved, contracts[lane]["selected_train"]), train_frequency_centers[lane])
            if train_frequency_centers is not None
            else _dataset(contracts[lane], resolved, contracts[lane]["selected_train"]),
            shuffle=True, generator=torch.Generator().manual_seed(seed + lane_index), **loader_kwargs,
        )
        for lane_index, lane in enumerate(LANES)
    }
    val_datasets = {
        lane: _dataset(contracts[lane], resolved, contracts[lane]["idx_val"])
        for lane in LANES
    }
    val_loaders = {
        lane: DataLoader(val_datasets[lane], shuffle=False, **loader_kwargs)
        for lane in LANES
    }
    means = {
        lane: torch.as_tensor(contracts[lane]["target_mean"], dtype=torch.float32, device=device)
        for lane in LANES
    }
    stds = {
        lane: torch.as_tensor(contracts[lane]["target_std"], dtype=torch.float32, device=device)
        for lane in LANES
    }
    k_points = torch.as_tensor(reference["k_points"], dtype=torch.float32, device=device)
    context = _DualLaneTrainingContext(
        resolved=resolved,
        out=out,
        logger=logger,
        model=model,
        spec=spec,
        contracts=contracts,
        reference=reference,
        optimizer=optimizer,
        train_loaders=train_loaders,
        val_datasets=val_datasets,
        val_loaders=val_loaders,
        means=means,
        stds=stds,
        k_points=k_points,
        device=device,
        device_info=device_info,
        torch=torch,
        admission_probe=admission_probe,
        warm_start=warm_start,
        wall_start=time.perf_counter(),
        config_file=config_file,
        head_kind=head_kind,
        seed=int(seed),
        loss_config=loss_config,
        frequency_config=frequency_config,
        train_frequency_centers=train_frequency_centers,
        val_frequency_centers=val_frequency_centers,
    )
    outcome = _run_dual_lane_epochs(context)
    return _finalize_dual_lane_run(context, outcome)

def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--head-kind", choices=("dense", "k_conditioned"), required=True)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--admission-probe", action="store_true")
    parser.add_argument("--warm-start-run", type=Path)
    args = parser.parse_args(argv)
    print(
        run_full_cell_dual_lane(
            args.config,
            seed=args.seed,
            head_kind=args.head_kind,
            run_dir=args.run_dir,
            admission_probe=args.admission_probe,
            warm_start_run=args.warm_start_run,
        )
    )


if __name__ == "__main__":
    main()


__all__ = ["recover_fixed_200_finalizer", "run_full_cell_dual_lane"]
