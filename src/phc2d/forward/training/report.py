"""Evaluate the selected weights and publish the completed training run."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.forward import inference
from phc2d.forward.checkpoints import read_full_cell_weights
from phc2d.forward.training.history import git_commit, plot_history
from phc2d.forward.training.session import (
    EpochHistory,
    PreparedTraining,
    TerminalEvidence,
    TrainingRun,
)
from phc2d.forward.training.warm_start import public_warm_start_metadata
from phc2d.models import describe_model_identity
from phc2d.runs import validate_run_artifacts, write_metrics, write_results, write_run_meta


def publish_training(
    run: TrainingRun, session: PreparedTraining, result: EpochHistory, terminal: TerminalEvidence
) -> Path:
    """Recompute final metrics with the selected state and write evidence for this run."""
    import torch

    experiment = run.resolved["experiment"]
    representation = run.resolved["representation"]
    training = run.resolved["training"]
    checkpoint = run.out / "model.pt"
    if not checkpoint.is_file():
        role = "final-epoch final-fit" if session.final_fit else "best-validation"
        raise RuntimeError(f"{role} checkpoint was not written")
    checkpoint_payload = read_full_cell_weights(checkpoint, device=session.device, torch=torch)
    session.model.load_state_dict(checkpoint_payload["state_dict"])
    final_val = inference.evaluate_full_cell_model(
        session.model,
        session.val_loader,
        device=session.device,
        mean=session.mean_t,
        std=session.std_t,
        model_spec=session.model_spec,
        k_points=session.k_points_t,
        lane_index=session.lane_index,
        torch=torch,
        target_pair=run.resolved.get("evaluation", {}).get("target_pair"),
    )
    peak_mb = (
        float(torch.cuda.max_memory_allocated(session.device) / (1024**2))
        if session.device_info.is_cuda
        else 0.0
    )
    checkpoint_epoch = int(checkpoint_payload["epoch"])
    metrics = {
        **final_val,
        "best_validation_bands_2_10_mre_pct": None if session.final_fit else result.best_mre,
        "best_training_overlap_monitor_mre_pct": result.best_mre if session.final_fit else None,
        "monitor_is_unbiased_validation": not session.final_fit,
        "best_epoch": checkpoint_epoch if session.final_fit else result.best_epoch,
        "best_monitor_epoch": result.best_epoch,
        "checkpoint_epoch": checkpoint_epoch,
        "stop_epoch": terminal.stop_epoch,
        "epoch_100_continue_gate": result.gate_record,
        "train_time_s": result.train_time,
        "wall_time_total_s": time.perf_counter() - run.wall_start,
        "inference_time_per_sample_ms": 1000.0
        * final_val["eval_time_s"]
        / max(len(session.val_loader.dataset), 1),
        "throughput_samples_per_s": len(session.val_loader.dataset)
        / max(final_val["eval_time_s"], 1.0e-12),
        "peak_gpu_memory_mb": peak_mb,
        "parameter_count": int(sum(parameter.numel() for parameter in session.model.parameters())),
        "n_train": len(session.train_loader.dataset),
        "n_val": len(session.val_loader.dataset),
        "effective_batch_size": int(training.get("effective_batch_size", 64)),
        "micro_batch_size": int(training.get("micro_batch_size", 64)),
        "optimizer_steps": result.optimizer_steps,
        "samples_seen": result.samples_seen,
        "train_subset_hash": session.contract["train_subset_hash"],
        "model_identity": describe_model_identity(
            session.model,
            run.model_name,
            session.model_spec,
            model_kwargs=run.resolved["model"]["params"],
        ),
        "convergence": terminal.convergence,
        "required_stop_epoch": terminal.required_stop_epoch,
        "terminal_checkpoint_path": str(terminal.terminal_checkpoint)
        if terminal.terminal_checkpoint
        else None,
        "terminal_checkpoint_sha256": file_sha256(terminal.terminal_checkpoint)
        if terminal.terminal_checkpoint
        else None,
        "history_epoch_count": len(result.history),
        "warm_start": None
        if session.warm_start is None
        else public_warm_start_metadata(session.warm_start),
    }
    plot_history(
        run.out,
        result.history,
        monitor_label="training-overlap monitor" if session.final_fit else "validation",
        training_label=("train MSE + edge Huber" if isinstance(training.get("loss"), dict)
                        else "train normalized MSE"),
    )
    write_metrics(run.out, metrics)
    (run.out / "model_summary.json").write_text(
        json.dumps(
            {
                "model": run.model_name,
                "parameter_count": metrics["parameter_count"],
                "input_shape": list(session.input_shape),
                "output_shape": list(session.contract["target_shape"]),
                "best_validation_checkpoint": str(checkpoint),
                "best_validation_checkpoint_sha256": file_sha256(checkpoint),
                "terminal_checkpoint": str(terminal.terminal_checkpoint)
                if terminal.terminal_checkpoint
                else None,
                "terminal_checkpoint_sha256": file_sha256(terminal.terminal_checkpoint)
                if terminal.terminal_checkpoint
                else None,
                "model_identity": metrics["model_identity"],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    status = (
        "full_cell_forward_admission_probe_pass"
        if run.admission_probe
        else "continuation_training_success"
        if session.warm_start is not None
        else "formal_training_success"
    )
    if (
        not run.admission_probe
        and terminal.convergence is not None
        and not bool(terminal.convergence["passed"])
    ):
        status = "training_complete_convergence_not_met"
    write_results(
        run.out,
        {
            "status": status,
            "formal_training_started": not run.admission_probe,
            "mpb_meep_used": False,
            "selection_split": "none_final_fit" if session.final_fit else "validation",
            "checkpoint_role": "final_epoch_final_fit" if session.final_fit else "best_validation",
            "validation_overlap": session.final_fit,
            "validation_metrics_admissible": not session.final_fit,
            "test_executed": False,
            "model": run.model_name,
            "model_identity": metrics["model_identity"],
            "seed": int(run.seed),
            "lane": experiment.get("lane"),
            "representation": representation,
            "train_size": len(session.train_loader.dataset),
            "max_epochs": int(training["max_epochs"]),
            "train_subset_hash": session.contract["train_subset_hash"],
            "best_epoch": checkpoint_epoch if session.final_fit else result.best_epoch,
            "stop_epoch": terminal.stop_epoch,
            "best_monitor_epoch": result.best_epoch,
            "checkpoint_path": str(checkpoint),
            "checkpoint_sha256": file_sha256(checkpoint),
            "terminal_checkpoint_path": str(terminal.terminal_checkpoint)
            if terminal.terminal_checkpoint
            else None,
            "terminal_checkpoint_sha256": file_sha256(terminal.terminal_checkpoint)
            if terminal.terminal_checkpoint
            else None,
            "required_stop_epoch": terminal.required_stop_epoch,
            "convergence": terminal.convergence,
            "history_epoch_count": len(result.history),
            "warm_start": None
            if session.warm_start is None
            else public_warm_start_metadata(session.warm_start),
            "epoch_100_continue_gate": result.gate_record,
            "epoch_100_checkpoint_path": str(result.epoch100_snapshot)
            if result.epoch100_snapshot
            else None,
            "epoch_100_checkpoint_sha256": file_sha256(result.epoch100_snapshot)
            if result.epoch100_snapshot
            else None,
            "actual_stop_checkpoint_path": str(terminal.stop_snapshot)
            if terminal.stop_snapshot
            else None,
            "actual_stop_checkpoint_sha256": file_sha256(terminal.stop_snapshot)
            if terminal.stop_snapshot
            else None,
            "next_gate": (
                "wave_admission_decision"
                if run.admission_probe
                else "adaptive_training_evidence_audit"
                if session.adaptive is not None
                else "continuation_checkpoint_freeze"
                if session.warm_start is not None
                else "12_job_final_fit_aggregation"
                if session.final_fit
                else "12_job_wave_aggregation"
            ),
        },
    )
    write_run_meta(
        run.out,
        {
            "script": "python -m phc2d.forward.full_cell",
            "config_path": str(run.config_file),
            "deployed_git_commit": git_commit(),
            "dataset_path": str(session.contract["path"]),
            "dataset_sha256": session.contract["dataset_sha256"],
            "idx_train_hash": session.contract["idx_train_hash"],
            "train_subset_hash": session.contract["train_subset_hash"],
            "train_subset_salt": session.contract["train_subset_salt"],
            "idx_val_hash": session.contract["idx_val_hash"],
            "idx_test_hash": session.contract["idx_test_hash"],
            "k_points_sha256": session.contract["k_points_sha256"],
            "full_dataset_final_fit": session.final_fit,
            "validation_overlap_count": session.contract["validation_overlap_count"],
            "test_overlap_count": session.contract["test_overlap_count"],
            "schema_version": session.contract["schema_version"],
            "model": run.model_name,
            "seed": int(run.seed),
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
            "slurm_partition": os.environ.get("SLURM_JOB_PARTITION"),
            "slurm_node": os.environ.get("SLURM_JOB_NODELIST"),
            **session.device_info.metadata(peak_gpu_memory_mb=peak_mb),
        },
    )
    missing = validate_run_artifacts(run.out)
    if missing:
        raise RuntimeError(f"incomplete run artifact contract: {missing}")
    run.logger.info("terminal_status=%s run_dir=%s", status, run.out)
    return run.out
