"""Write selected and terminal full-cell checkpoints with their original identities."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from phc2d.forward.training.epochs import terminal_convergence_record
from phc2d.forward.training.session import (
    EpochHistory,
    PreparedTraining,
    TerminalEvidence,
    TrainingRun,
)
from phc2d.forward.training.warm_start import public_warm_start_metadata
from phc2d.models import describe_model_identity


def checkpoint_weights(run: TrainingRun, session: PreparedTraining, torch: Any) -> dict[str, Any]:
    """Identity, weights, sampling coordinates and normalizer for all checkpoint roles."""
    contract = session.contract
    return {
        "state_dict": session.model.state_dict(),
        "model_name": run.model_name,
        "model_params": dict(run.resolved["model"]["params"]),
        "model_identity": describe_model_identity(
            session.model,
            run.model_name,
            session.model_spec,
            model_kwargs=run.resolved["model"]["params"],
        ),
        "input_shape": session.input_shape,
        "output_shape": contract["target_shape"],
        "k_points": torch.as_tensor(contract["k_points"], dtype=torch.float32)
        if contract["k_points"] is not None
        else None,
        "k_points_sha256": contract["k_points_sha256"],
        "lane_index": session.lane_index,
        "target_mean": torch.as_tensor(contract["target_mean"], dtype=torch.float32),
        "target_std": torch.as_tensor(contract["target_std"], dtype=torch.float32),
    }


def save_weights(path: Path, payload: dict[str, Any], torch: Any) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    torch.save(payload, temporary)
    os.replace(temporary, path)


def save_selected_checkpoint(
    run: TrainingRun,
    session: PreparedTraining,
    *,
    epoch: int,
    best_mre: float,
    monitor_mre: float,
    torch: Any,
) -> None:
    payload = checkpoint_weights(run, session, torch)
    payload.update(
        epoch=epoch,
        selection_split="none_final_fit" if session.final_fit else "validation",
        validation_bands_2_10_mre_pct=None if session.final_fit else best_mre,
        training_overlap_monitor_bands_2_10_mre_pct=monitor_mre if session.final_fit else None,
        resolved_config=run.resolved,
        warm_start=None
        if session.warm_start is None
        else {
            key: value
            for key, value in session.warm_start.items()
            if key not in {"source_history", "source_result", "terminal_payload"}
        },
    )
    save_weights(run.out / "model.pt", payload, torch)


def save_terminal_checkpoints(
    run: TrainingRun, session: PreparedTraining, result: EpochHistory
) -> TerminalEvidence:
    """Freeze the configured convergence window or continuation snapshot."""
    import torch

    training = run.resolved["training"]
    stop_epoch = int(result.history[-1]["epoch"])
    stop_snapshot = result.epoch100_snapshot
    if result.gate_enabled and stop_epoch > 100:
        stop_snapshot = run.out / "continuation_stop.pt"
        torch.save(
            {
                "state_dict": session.model.state_dict(),
                "epoch": stop_epoch,
                "checkpoint_role": "post_gate_actual_stop_snapshot",
                "gate_record": result.gate_record,
            },
            stop_snapshot,
        )
    required_stop_epoch = training.get("required_stop_epoch")
    convergence: dict[str, Any] | None = None
    terminal_checkpoint: Path | None = None
    if session.adaptive is not None and not run.admission_probe:
        from phc2d.forward.training.adaptive_checkpoints import save_adaptive_terminal

        convergence = dict(
            session.adaptive.record,
            budget_exhausted=stop_epoch >= int(training["max_epochs"])
            and not session.adaptive.record["passed"],
        )
        terminal_checkpoint = save_adaptive_terminal(
            run.out, session.model, run.resolved, session.contract, stop_epoch, convergence, torch
        )
    elif required_stop_epoch is not None and not run.admission_probe:
        required_stop_epoch = int(required_stop_epoch)
        if stop_epoch != required_stop_epoch:
            raise RuntimeError(
                f"required terminal epoch {required_stop_epoch}, observed {stop_epoch}"
            )
        convergence_window = tuple(
            int(value) for value in training.get("convergence_window", [181, 200])
        )
        expected_window = (281, 300) if required_stop_epoch == 300 else (181, 200)
        if convergence_window != expected_window:
            raise ValueError(f"terminal convergence_window must be {list(expected_window)}")
        convergence = terminal_convergence_record(
            result.history,
            metric=(
                "val_bands_2_10_mre_pct"
                if str(training.get("convergence_metric")) == "validation_bands_2_10_mre"
                else str(training.get("convergence_metric", "val_bands_2_10_mre_pct"))
            ),
            first_window=(expected_window[0], expected_window[0] + 9),
            second_window=(expected_window[0] + 10, expected_window[1]),
            threshold=float(training.get("convergence_relative_threshold", 0.005)),
        )
        convergence["contract_metric"] = str(
            training.get("convergence_metric", "validation_bands_2_10_mre")
        )
        terminal_checkpoint = run.out / f"epoch{required_stop_epoch}.pt"
        payload = checkpoint_weights(run, session, torch)
        payload.update(
            epoch=required_stop_epoch,
            checkpoint_role="terminal_epoch",
            selection_split="terminal_training_state",
            convergence=convergence,
            resolved_config=run.resolved,
        )
        save_weights(terminal_checkpoint, payload, torch)
    elif session.warm_start is not None and not run.admission_probe:
        convergence = result.continuation_convergence
        if convergence is None:
            raise RuntimeError("continuation ended without a convergence checkpoint")
        terminal_checkpoint = run.out / f"epoch{stop_epoch}.pt"
        payload = checkpoint_weights(run, session, torch)
        payload.update(
            epoch=stop_epoch,
            checkpoint_role="continuation_terminal_epoch",
            selection_split="terminal_training_state",
            convergence=convergence,
            resolved_config=run.resolved,
        )
        payload["warm_start"] = public_warm_start_metadata(session.warm_start)
        save_weights(terminal_checkpoint, payload, torch)
    return TerminalEvidence(
        stop_epoch=stop_epoch,
        stop_snapshot=stop_snapshot,
        required_stop_epoch=required_stop_epoch,
        terminal_checkpoint=terminal_checkpoint,
        convergence=convergence,
    )
