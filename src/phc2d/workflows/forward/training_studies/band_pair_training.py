"""Train one paired dense-head/loss comparison on a fixed validation split.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import hashlib
import logging
from contextlib import closing
from pathlib import Path
from time import perf_counter
from typing import Any

import numpy as np
import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.forward.checkpoints import read_full_cell_weights
from phc2d.forward.inference import evaluate_full_cell_model
from phc2d.forward.training.epochs import terminal_convergence_record, train_full_cell_epoch
from phc2d.forward.training.history import write_history
from phc2d.forward.training.session import PreparedTraining, TrainingRun, prepare_training
from phc2d.forward.training.snapshots import save_selected_checkpoint, save_weights
from phc2d.runs import ensure_figures_dir, write_resolved_config, write_results, write_run_meta


def _resolve(config: dict, arm: str, seed: int) -> dict:
    """Resolve the readout, training inputs and objective for one arm."""
    variant = config["arms"][arm]
    params = dict(config["model"]["params"])
    if "model_params" in variant:
        if config["experiment_id"] != "EXP-FWD-064":
            raise ValueError("arm-specific model parameters require EXP-FWD-064")
        params.update(variant["model_params"])
    if params.get("head_kind", "dense") != "dense" or params.get("dense_head_hidden_dim"):
        raise ValueError("base model must use the linear dense head")
    if variant.get("dense_head_hidden_dim") is not None:
        params["dense_head_hidden_dim"] = int(variant["dense_head_hidden_dim"])
    if variant.get("head_kind") is not None:
        if config["experiment_id"] not in {"EXP-FWD-053", "EXP-FWD-054"}:
            raise ValueError("arm-specific query heads require the region-query protocol")
        params["head_kind"] = variant["head_kind"]
    if variant.get("region_readout") is not None:
        if config["experiment_id"] not in {
            "EXP-FWD-053", "EXP-FWD-054", "EXP-FWD-055", "EXP-FWD-056", "EXP-FWD-057", "EXP-FWD-058", "EXP-FWD-059", "EXP-FWD-060"
        }:
            raise ValueError("region readouts require the region-query protocol")
        params["region_readout"] = variant["region_readout"]
        params["region_grid"] = variant["region_grid"]
        params["region_heads"] = variant["region_heads"]
    if variant.get("spectral_basis_mode") is not None:
        params["spectral_basis_rank"] = config["spectral_basis"]["rank"]
        params["spectral_basis_mode"] = variant["spectral_basis_mode"]
    training = {
        "optimizer": "adamw",
        "early_stopping_patience": 0,
        "save_every_epochs": 20,
        "checkpoint_selection": "validation_bands_2_10_mre",
        **config["training"],
        "loss": variant["loss"],
        "seed": seed,
    }
    if "translation_probability" in training:
        raise ValueError("translation must be configured per arm")
    if "translation_probability" in variant:
        if config["experiment_id"] not in {"EXP-FWD-056", "EXP-FWD-057", "EXP-FWD-058", "EXP-FWD-059", "EXP-FWD-060"}:
            raise ValueError("translation requires the periodic translation protocol")
        training["translation_probability"] = variant["translation_probability"]
    runtime = {
        "precision": "fp32",
        "amp_enabled": False,
        "tf32_enabled": False,
        "cache_in_memory": True,
        **config["runtime"],
    }
    if runtime["precision"] != "fp32" or runtime["amp_enabled"] or runtime["tf32_enabled"]:
        raise ValueError("paired training requires FP32 without AMP or TF32")
    if (
        training["optimizer"].lower() != "adamw"
        or training["early_stopping_patience"]
        or training["checkpoint_selection"] != "validation_bands_2_10_mre"
        or training["save_every_epochs"] < 1
        or training["max_epochs"] < 1
        or config.get("continuation")
        or config.get("adaptive_optimization")
    ):
        raise ValueError("paired training requires fixed-budget AdamW from scratch")
    if runtime.get("persistent_workers"):
        raise ValueError("persistent workers change the loader RNG sequence after restart")
    representation = {
        "layout": "image",
        "sampling": "continuous",
        "threshold": None,
        **config.get("representation", {}),
    }
    if (
        representation["layout"] != "image"
        or representation["sampling"] != "continuous"
        or representation["threshold"] is not None
    ):
        raise ValueError("paired dense heads require continuous image inputs")
    return {
        "experiment": {
            "experiment_id": config["experiment_id"],
            "arm": arm,
            "seed": seed,
            "lane": "binary",
            "held_out_test_authorized": False,
        },
        "model": {"name": ("global_local_spectral_basis_v1"
                           if variant.get("spectral_basis_mode") is not None
                           else "global_local_region_query_v1"
                           if variant.get("region_readout") is not None
                           else config["model"]["name"]), "params": params},
        "representation": representation,
        "k_points_sha256": config.get("k_points_sha256"),
        "dataset": config["dataset"],
        "training": training,
        "runtime": runtime,
        **({"spectral_basis": {k: config["spectral_basis"][k] for k in ("path", "sha256")}}
           if variant.get("spectral_basis_mode") is not None else {}),
    }


def _check_indices(resolved: dict) -> None:
    """Reject overlap or final-fit settings before the trainer can read spectra."""
    import h5py

    with h5py.File(resolved["dataset"]["path"], "r") as source:
        train, val, test = [source[key][:] for key in ("idx_train", "idx_val", "idx_test")]
        all_indices = np.concatenate((train, val, test))
        if (
            len(np.unique(all_indices)) != len(all_indices)
            or not len(val)
            or all_indices.min() < 0
            or all_indices.max() >= source["Wh"].shape[0]
        ):
            raise ValueError("split indices must be disjoint, unique and in range")
        if not 0 < resolved["training"]["train_size"] <= len(train):
            raise ValueError("training must use only idx_train")


def _identity(session: PreparedTraining, config_hash: str) -> dict:
    digests = {"backbone": hashlib.sha256(), "head": hashlib.sha256()}
    for name, tensor in session.model.state_dict().items():
        digest = digests["head" if name.startswith("head.") else "backbone"]
        digest.update(name.encode())
        digest.update(tensor.detach().cpu().contiguous().numpy().tobytes())
    fields = (
        "dataset_sha256",
        "train_subset_hash",
        "idx_val_hash",
        "idx_test_hash",
        "k_points_sha256",
    )
    identity = {
        "config_sha256": config_hash,
        **{name: session.contract[name] for name in fields},
        **{f"initial_{name}_sha256": digest.hexdigest() for name, digest in digests.items()},
    }
    head = session.model.head
    if hasattr(head, "coefficients") and hasattr(head, "basis_installed"):
        from phc2d.forward.training.spectral_basis import spectral_basis_sha256

        coefficient = hashlib.sha256()
        for name, tensor in head.coefficients.state_dict().items():
            coefficient.update(name.encode())
            coefficient.update(tensor.detach().cpu().contiguous().numpy().tobytes())
        identity["initial_coefficients_sha256"] = coefficient.hexdigest()
        identity["initial_basis_sha256"] = spectral_basis_sha256(
            head.center.detach().cpu().numpy(), head.basis.detach().cpu().numpy()
        )
    return identity


def _snapshot(
    session: PreparedTraining, history: list, best: dict, identity: dict, torch: Any
) -> dict:
    random_points = getattr(session.loss_fn, "generator", None)
    return {
        "identity": identity,
        "history": history,
        "best_state": best,
        "state_dict": session.model.state_dict(),
        "optimizer": session.optimizer.state_dict(),
        "shuffle_rng": session.generator.get_state(),
        "torch_rng": torch.get_rng_state(),
        "cuda_rng": torch.cuda.get_rng_state(session.device)
        if session.device_info.is_cuda
        else None,
        "point_rng": random_points.get_state() if random_points is not None else None,
    }


def _resume(path: Path, session: PreparedTraining, identity: dict, torch: Any) -> tuple[list, dict]:
    if not path.exists():
        return [], {}
    state = read_full_cell_weights(path, device="cpu", torch=torch)
    if state["identity"] != identity:
        raise ValueError("refusing to resume a different arm, model or dataset")
    session.model.load_state_dict(state["state_dict"], strict=True)
    session.optimizer.load_state_dict(state["optimizer"])
    session.generator.set_state(state["shuffle_rng"])
    torch.set_rng_state(state["torch_rng"])
    if session.device_info.is_cuda:
        torch.cuda.set_rng_state(state["cuda_rng"], session.device)
    if state["point_rng"] is not None:
        session.loss_fn.generator.set_state(state["point_rng"])
    return state["history"], state["best_state"]


def training_predictor(predict, training, epoch, device, torch):
    """Wrap training only. Rebuild a private stream at each epoch boundary."""
    probability = training.get("translation_probability", 0)
    if probability == 0:
        return predict
    if not 0 < probability <= 1:
        raise ValueError("invalid translation probability")
    generator = torch.Generator(device=device)
    generator.manual_seed((training["seed"] << 16) + 0x560000 + epoch)

    def translated(model, inputs):
        n, height, width = inputs.size(0), inputs.size(-2), inputs.size(-1)
        # Draw identical offsets and inclusion uniforms in both augmented arms.
        options = dict(device=device, generator=generator)
        dy = torch.randint(height, (n, 1), **options)
        dx = torch.randint(width, (n, 1), **options)
        active = torch.rand((n, 1), **options) < probability
        rows = (torch.arange(height, device=device) - dy * active) % height
        cols = (torch.arange(width, device=device) - dx * active) % width
        index = (rows[:, :, None] * width + cols[:, None, :]).reshape(n, 1, -1)
        flat = inputs.reshape(n, -1, height * width)
        shifted = flat.gather(2, index.expand_as(flat)).reshape_as(inputs)
        return predict(model, shifted)

    return translated


def _epoch(run: TrainingRun, session: PreparedTraining, epoch: int, torch: Any) -> dict:
    start = perf_counter()
    trained = train_full_cell_epoch(
        session.model,
        session.train_loader,
        session.optimizer,
        predict_batch=training_predictor(
            session.predict_batch, run.resolved["training"], epoch, session.device, torch
        ),
        loss_fn=session.loss_fn,
        device=session.device,
        torch=torch,
        epoch=epoch,
        accumulation=session.accumulation,
        require_finite_gradients=run.resolved["experiment"]["experiment_id"] == "EXP-FWD-064",
        max_batches=None,
    )
    val = evaluate_full_cell_model(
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
    mre = val["bands_2_10_mre_pct"]
    if not np.isfinite(mre) or trained.samples_seen != len(session.train_loader.dataset):
        raise RuntimeError(f"incomplete or non-finite epoch {epoch}")
    run.logger.info("epoch=%d train_loss=%.7g val_mre_pct=%.7g", epoch, trained.mean_loss, mre)
    model_rng = (
        torch.cuda.get_rng_state(session.device)
        if session.device_info.is_cuda
        else torch.get_rng_state()
    )
    return {
        "epoch": epoch,
        "train_loss": trained.mean_loss,
        "val_loss": val["normalized_mse"],
        "val_band1_mre_pct": val["band1_mre_pct"],
        "val_bands_1_10_mre_pct": val["bands_1_10_mre_pct"],
        "shuffle_rng_sha256": hashlib.sha256(
            session.generator.get_state().numpy().tobytes()
        ).hexdigest(),
        "model_rng_sha256": hashlib.sha256(model_rng.numpy().tobytes()).hexdigest(),
        "val_bands_2_10_mre_pct": mre,
        "epoch_time_s": perf_counter() - start,
        "samples_seen": epoch * trained.samples_seen,
        "optimizer_steps": epoch * trained.optimizer_steps,
        "learning_rate": float(session.optimizer.param_groups[0]["lr"]),
    }


def _write_progress(output: Path, history: list) -> None:
    """Keep the standard history numeric so existing training readers can parse it."""
    rng_fields = {"shuffle_rng_sha256", "model_rng_sha256"}
    write_history(
        output / "history.csv",
        [{k: v for k, v in row.items() if k not in rng_fields} for row in history],
    )
    write_history(
        output / "rng_history.csv",
        [
            {k: row[k] for k in ("epoch", "shuffle_rng_sha256", "model_rng_sha256")}
            for row in history
        ],
    )


def _fit(
    run: TrainingRun,
    session: PreparedTraining,
    identity: dict,
    torch: Any,
    deadline: float | None,
) -> tuple[list, dict]:
    """Checkpoints bundle the best weights with restart state at the same epoch."""
    training = run.resolved["training"]
    restart = run.out / "training_state.pt"
    history, best_state = _resume(restart, session, identity, torch)
    run.logger.info("start_from_epoch=%d", len(history))
    metric = "val_bands_2_10_mre_pct"
    best_mre = min((row[metric] for row in history), default=float("inf"))
    if deadline is not None and perf_counter() >= deadline:
        raise TimeoutError(f"training deadline reached before epoch {len(history) + 1}")
    if len(history) == training["max_epochs"]:
        _write_progress(run.out, history)
    prior_seconds = history[-1]["wall_time_s"] if history else 0.0
    for epoch in range(len(history) + 1, training["max_epochs"] + 1):
        if training.get("lr_schedule") == "cosine":
            import math
            progress = (epoch - 1) / max(training["max_epochs"] - 1, 1)
            lr = training["min_lr"] + (training["learning_rate"] - training["min_lr"]) * (
                1 + math.cos(math.pi * progress)) / 2
            for group in session.optimizer.param_groups:
                group["lr"] = lr
        row = _epoch(run, session, epoch, torch)
        row["wall_time_s"] = prior_seconds + perf_counter() - run.wall_start
        history.append(row)
        if row[metric] < best_mre:
            best_mre = row[metric]
            best_state = {
                name: tensor.detach().to("cpu", copy=True)
                for name, tensor in session.model.state_dict().items()
            }
        expired = deadline is not None and perf_counter() >= deadline
        if expired or epoch % training["save_every_epochs"] == 0 or epoch == training["max_epochs"]:
            save_weights(restart, _snapshot(session, history, best_state, identity, torch), torch)
            _write_progress(run.out, history)
            if deadline is not None and perf_counter() >= deadline:
                run.logger.warning("training deadline reached after epoch=%d", epoch)
                raise TimeoutError(f"training deadline reached after epoch {epoch}")
    selected = min(history, key=lambda entry: entry[metric])
    session.model.load_state_dict(best_state, strict=True)
    save_selected_checkpoint(
        run,
        session,
        epoch=selected["epoch"],
        best_mre=best_mre,
        monitor_mre=best_mre,
        torch=torch,
    )
    return history, selected


def _replay(run: TrainingRun, session: PreparedTraining, torch: Any) -> dict:
    """Export unrounded validation labels and the reloaded head's physical predictions."""
    import h5py

    checkpoint = run.out / "model.pt"
    payload = read_full_cell_weights(checkpoint, device="cpu", torch=torch)
    session.model.load_state_dict(payload["state_dict"], strict=True)
    session.model.eval()
    idx = session.contract["idx_val"]
    with h5py.File(session.contract["path"], "r") as source:
        order = np.argsort(idx)
        truth = source["Wh"][idx[order]][np.argsort(order)]
    start = perf_counter()
    with torch.no_grad():
        prediction = (
            torch.cat(
                [
                    session.predict_batch(session.model, inputs.to(session.device)) * session.std_t
                    + session.mean_t
                    for inputs, _ in session.val_loader
                ]
            )
            .cpu()
            .numpy()
        )
    elapsed = perf_counter() - start
    mre = 100 * np.mean(
        np.abs(prediction[..., 1:] - truth[..., 1:]) / np.maximum(np.abs(truth[..., 1:]), 1e-8),
        dtype=np.float64,
    )
    if not np.isclose(mre, payload["validation_bands_2_10_mre_pct"], rtol=1e-5, atol=1e-5):
        raise RuntimeError("selected checkpoint replay MRE disagrees with training validation")
    np.savez(
        run.out / "predictions.npz",
        idx_val=idx,
        truth=truth,
        prediction=prediction,
        k_points=session.contract["k_points"],
    )
    return {
        "checkpoint_sha256": file_sha256(checkpoint),
        "predictions_sha256": file_sha256(run.out / "predictions.npz"),
        "architecture_fingerprint": payload["model_identity"]["architecture_fingerprint"],
        "parameter_count": payload["model_identity"]["parameter_count"],
        "validation_throughput_samples_per_s": len(idx) / elapsed,
        "replay_mre_pct": float(mre),
    }


def run_arm(
    config: dict,
    arm: str,
    seed: int,
    output: Path,
    *,
    deadline: float | None = None,
) -> dict:
    """Run a fresh arm or continue its matching atomic recovery snapshot."""
    import torch

    start = perf_counter()
    resolved = _resolve(config, arm, seed)
    _check_indices(resolved)
    output = Path(output)
    snapshot = output / "config.resolved.yaml"
    raw = yaml.safe_dump(resolved, sort_keys=True, allow_unicode=True)
    if snapshot.exists() and snapshot.read_text(encoding="utf-8") != raw:
        raise ValueError("output already belongs to a different configuration")
    if (output / "results.json").exists():
        raise FileExistsError(f"training already complete: {output}")
    write_resolved_config(output, raw)
    ensure_figures_dir(output)
    logger = logging.Logger(__name__, level=logging.INFO)
    with closing(logging.FileHandler(output / "run.log", encoding="utf-8")) as handler:
        handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
        logger.addHandler(handler)
        run = TrainingRun(
            resolved, resolved["model"]["name"], seed, snapshot, False, output, logger, start
        )
        session = prepare_training(run)
        if (
            resolved["k_points_sha256"] is not None
            and session.contract["k_points_sha256"] != resolved["k_points_sha256"]
        ):
            raise ValueError("wavevector order mismatch")
        if session.device_info.is_cuda:
            torch.cuda.reset_peak_memory_stats(session.device)
        # Head initialization consumes different numbers of draws. Re-pair dropout
        # and stochastic depth; shuffle and random supervision have private RNGs.
        torch.manual_seed(seed)
        identity = _identity(session, file_sha256(snapshot))
        write_run_meta(
            output,
            {
                **resolved["experiment"],
                **identity,
                **session.device_info.metadata(),
                "validation_backend": "surrogate_only",
                "test_executed": False,
            },
        )
        history, best = _fit(run, session, identity, torch, deadline)
        replay = _replay(run, session, torch)
    result = {
        "arm": arm,
        "seed": seed,
        "model": run.model_name,
        "epochs": len(history),
        "best_epoch": best["epoch"],
        "best_mre_pct": best["val_bands_2_10_mre_pct"],
        "selection_split": "validation",
        "test_executed": False,
        "optimizer_steps": history[-1]["optimizer_steps"],
        "samples_seen": history[-1]["samples_seen"],
        "rng_history_sha256": file_sha256(output / "rng_history.csv"),
        "training_seconds": sum(row["epoch_time_s"] for row in history),
        "current_invocation_seconds": perf_counter() - start,
        "peak_gpu_memory_mb": torch.cuda.max_memory_allocated(session.device) / 2**20
        if session.device_info.is_cuda
        else 0,
        "convergence": terminal_convergence_record(
            history,
            first_window=(len(history) - 19, len(history) - 10),
            second_window=(len(history) - 9, len(history)),
        )
        if len(history) >= 20
        else None,
        **identity,
        **replay,
    }
    write_results(output, result)
    return result
