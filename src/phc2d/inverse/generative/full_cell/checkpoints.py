"""Restore and verify full-cell inverse training checkpoints.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from phc2d.inverse.generative.run_artifacts import (
    torch_save_atomic as _atomic_torch_save,
)
from phc2d.models.generative.analytic_stage_a import AnalyticStageAModel


def publish_best_model(out, model_path, model, probe, device, torch):
    """Verify that restoring the selected checkpoint reproduces its predictions exactly."""
    best_path = out / "best.pt"
    if not best_path.is_file():
        raise RuntimeError("Stage-A best checkpoint was not written")
    try:
        best_payload = torch.load(best_path, map_location=device, weights_only=False)
    except TypeError:  # pragma: no cover - older torch
        best_payload = torch.load(best_path, map_location=device)
    _atomic_torch_save(best_payload, model_path, torch=torch)
    restored = AnalyticStageAModel(**dict(best_payload["model_args"]), torch=torch).to(device)
    restored.load_state_dict(best_payload["state_dict"])
    restored.eval()
    model.load_state_dict(best_payload["state_dict"])
    model.eval()
    with torch.no_grad():
        original_prediction = model.reconstruct(probe, torch=torch).detach().cpu()
        restored_prediction = restored.reconstruct(probe, torch=torch).detach().cpu()
    checkpoint_reload_exact = bool(torch.equal(original_prediction, restored_prediction))
    if not checkpoint_reload_exact:
        raise RuntimeError("Final Stage-A checkpoint reload is not exact")


def restore_progress(last_checkpoint, identity, model_args, model, optimizer, history, device, torch):
    """Restore a matching run and trim any history written ahead of its last checkpoint."""
    start_epoch = 1
    best_val = float("inf")
    best_epoch = 0
    stale_epochs = 0
    resumed = False
    if last_checkpoint.is_file():
        try:
            payload = torch.load(last_checkpoint, map_location=device, weights_only=False)
        except TypeError:  # pragma: no cover - older torch
            payload = torch.load(last_checkpoint, map_location=device)
        for key, expected in identity.items():
            if payload.get(key) != expected:
                raise ValueError(
                    f"Resume identity mismatch for {key}: {payload.get(key)!r} != {expected!r}"
                )
        if dict(payload.get("model_args") or {}) != model_args:
            raise ValueError("Resume model_args do not match the frozen Stage-A model")
        model.load_state_dict(payload["state_dict"])
        optimizer.load_state_dict(payload["optimizer_state_dict"])
        start_epoch = int(payload["epoch"]) + 1
        best_val = float(payload["best_val_total_loss"])
        best_epoch = int(payload["best_epoch"])
        stale_epochs = int(payload["stale_epochs"])
        history = [row for row in history if int(row["epoch"]) < start_epoch]
        resumed = True

    return start_epoch, best_val, best_epoch, stale_epochs, history, resumed
