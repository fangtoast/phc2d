"""Fit one prepared full-cell surrogate and record its validation-selected checkpoint."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from phc2d.forward import inference
from phc2d.forward.training.epochs import epoch_100_continue_decision, train_full_cell_epoch
from phc2d.forward.training.history import write_history
from phc2d.forward.training.session import EpochHistory, PreparedTraining, TrainingRun
from phc2d.forward.training.snapshots import save_selected_checkpoint


def fit_epochs(run: TrainingRun, session: PreparedTraining) -> EpochHistory:
    """Resume history if supplied and apply the configured stopping policy."""
    import torch

    training = run.resolved["training"]
    history: list[dict[str, Any]] = (
        [] if session.warm_start is None else list(session.warm_start["source_history"])
    )
    best_mre = (
        float("inf")
        if session.warm_start is None
        else min(float(row["val_bands_2_10_mre_pct"]) for row in history)
    )
    best_epoch = (
        0 if session.warm_start is None else int(session.warm_start["source_result"]["best_epoch"])
    )
    stale_epochs = 0
    train_start = time.perf_counter()
    max_batches = training.get("max_train_batches")
    optimizer_steps = 0 if session.warm_start is None else int(history[-1]["optimizer_steps"])
    samples_seen = 0 if session.warm_start is None else int(history[-1]["samples_seen"])
    wall_time_offset = 0.0 if session.warm_start is None else float(history[-1]["wall_time_s"])
    continuation_convergence: dict[str, Any] | None = None
    if session.warm_start is not None:
        from phc2d.forward.training.warm_start import seed_derivative_best_checkpoint

        seed_derivative_best_checkpoint(session.warm_start, run.out)
    gate_enabled = bool(training.get("epoch_100_continue_gate", False)) and not run.admission_probe
    gate_record: dict[str, Any] | None = None
    epoch100_snapshot: Path | None = None
    start_epoch = 1 if session.warm_start is None else int(session.warm_start["source_epoch"]) + 1
    for epoch in range(start_epoch, int(training["max_epochs"]) + 1):
        if session.adaptive is not None:
            if epoch == int(run.resolved["adaptive_optimization"]["start_epoch"]) + 1:
                from phc2d.forward.training.adaptive_checkpoints import initialize_adaptive_phase

                initialize_adaptive_phase(
                    session.model, session.optimizer, session.generator, run.out, run.seed, torch
                )
            session.adaptive.before_epoch(epoch)
        epoch_start = time.perf_counter()
        trained = train_full_cell_epoch(
            session.model,
            session.train_loader,
            session.optimizer,
            predict_batch=session.predict_batch,
            loss_fn=session.loss_fn,
            device=session.device,
            torch=torch,
            epoch=epoch,
            accumulation=session.accumulation,
            require_finite_gradients=bool(
                training.get("require_finite_gradients", run.admission_probe)
            ),
            max_batches=max_batches,
        )
        optimizer_steps += trained.optimizer_steps
        samples_seen += trained.samples_seen
        val = inference.evaluate_full_cell_model(
            session.model,
            session.val_loader,
            device=session.device,
            mean=session.mean_t,
            std=session.std_t,
            model_spec=session.model_spec,
            k_points=session.k_points_t,
            lane_index=session.lane_index,
            torch=torch,
        )
        row = {
            "epoch": epoch,
            "train_loss": trained.mean_loss,
            "val_loss": val["normalized_mse"],
            "val_band1_mre_pct": val["band1_mre_pct"],
            "val_bands_2_10_mre_pct": val["bands_2_10_mre_pct"],
            "val_bands_1_10_mre_pct": val["bands_1_10_mre_pct"],
            "learning_rate": float(session.optimizer.param_groups[0]["lr"]),
            "epoch_time_s": time.perf_counter() - epoch_start,
            "wall_time_s": wall_time_offset + time.perf_counter() - run.wall_start,
            "optimizer_steps": optimizer_steps,
            "samples_seen": samples_seen,
        }
        history.append(row)
        run.logger.info(
            "epoch=%d train_loss=%.6g val_mre=%.6g%% epoch_time_s=%.3f",
            epoch,
            row["train_loss"],
            row["val_bands_2_10_mre_pct"],
            row["epoch_time_s"],
        )
        improved = float(val["bands_2_10_mre_pct"]) < best_mre
        if improved:
            best_mre = float(val["bands_2_10_mre_pct"])
            best_epoch = epoch
            stale_epochs = 0
        else:
            stale_epochs += 1
        write_checkpoint = (not session.final_fit and improved) or (
            session.final_fit and epoch == int(training["max_epochs"])
        )
        if write_checkpoint:
            save_selected_checkpoint(
                run,
                session,
                epoch=epoch,
                best_mre=best_mre,
                monitor_mre=float(val["bands_2_10_mre_pct"]),
                torch=torch,
            )
        write_history(run.out / "history.csv", history)
        if session.adaptive is not None:
            stop_adaptive = session.adaptive.after_epoch(history)
            if (
                epoch % 20 == 0
                or stop_adaptive
                or epoch == int(training["max_epochs"])
                or run.admission_probe
            ):
                session.adaptive.save(
                    run.out / "training_state.pt",
                    session.model,
                    session.generator,
                    history,
                    run.resolved,
                )
            if stop_adaptive and not run.admission_probe:
                break
        if (
            session.adaptive is None
            and session.warm_start is not None
            and epoch % int(run.resolved["continuation"]["check_interval"]) == 0
        ):
            from phc2d.forward.training.warm_start import rolling_convergence_record

            continuation_convergence = rolling_convergence_record(
                history,
                end_epoch=epoch,
                metric="val_bands_2_10_mre_pct",
                threshold=float(run.resolved["continuation"]["relative_threshold"]),
            )
            run.logger.info(
                "continuation convergence epoch=%d relative_change=%.8f passed=%s",
                epoch,
                continuation_convergence["relative_change"],
                continuation_convergence["passed"],
            )
            if bool(continuation_convergence["passed"]) and bool(
                run.resolved["continuation"].get("stop_when_converged", True)
            ):
                break
        if gate_enabled and epoch == 100:
            gate_record = epoch_100_continue_decision(
                history,
                threshold=float(training.get("continue_gate_min_relative_improvement", 0.005)),
            )
            epoch100_snapshot = run.out / "epoch100.pt"
            torch.save(
                {
                    "state_dict": session.model.state_dict(),
                    "epoch": 100,
                    "checkpoint_role": "epoch_100_gate_snapshot",
                    "gate_record": gate_record,
                },
                epoch100_snapshot,
            )
            run.logger.info(
                "epoch-100 gate relative_improvement=%.8f threshold=%.8f decision=%s",
                gate_record["relative_improvement"],
                gate_record["threshold"],
                gate_record["decision"],
            )
            if gate_record["decision"] == "stop_at_100":
                break
            stale_epochs = 0
        patience = int(training.get("early_stopping_patience", 15))
        patience_active = not gate_enabled or (epoch > 100 and gate_record is not None)
        if (
            not session.final_fit
            and not run.admission_probe
            and patience_active
            and patience > 0
            and stale_epochs >= patience
        ):
            run.logger.info("early stopping at epoch=%d best_epoch=%d", epoch, best_epoch)
            break

    train_time = time.perf_counter() - train_start
    return EpochHistory(
        history=history,
        best_mre=best_mre,
        best_epoch=best_epoch,
        optimizer_steps=optimizer_steps,
        samples_seen=samples_seen,
        train_time=train_time,
        gate_record=gate_record,
        gate_enabled=gate_enabled,
        epoch100_snapshot=epoch100_snapshot,
        continuation_convergence=continuation_convergence,
    )
