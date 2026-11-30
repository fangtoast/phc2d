"""Verify a frozen training task manifest, claim work and audit its checkpoint."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from phc2d.artifacts.forward_tables import write_json
from phc2d.data.full_cell_mixed import file_sha256 as file_digest
from phc2d.data.sampling import select_nested_sample_indices


def inspect_dataset(spec: dict[str, Any], train_size: int, salt: str) -> dict[str, Any]:
    """Verify bytes, split disjointness and train-only normalization inputs."""
    import h5py

    path = Path(spec["path"])
    digest = file_digest(path)
    if digest != spec["sha256"]:
        raise ValueError(f"dataset SHA-256 mismatch: {path}")
    with h5py.File(path, "r") as handle:
        splits = [
            np.asarray(handle[key], dtype=np.int64) for key in ("idx_train", "idx_val", "idx_test")
        ]
        n = len(handle["Wh"])
        if any(len(np.unique(s)) != len(s) or np.any(s < 0) or np.any(s >= n) for s in splits):
            raise ValueError("invalid split indices")
        if any(np.intersect1d(splits[i], splits[j]).size for i, j in ((0, 1), (0, 2), (1, 2))):
            raise ValueError("train/validation/test overlap")
        indices = np.sort(splits[0])
        if train_size > len(indices):
            raise ValueError("training size exceeds frozen training split")
        if train_size < len(indices):
            ids = np.asarray(handle["sample_id"][indices]).astype("U").tolist()
            indices = select_nested_sample_indices(indices, ids, size=train_size, salt=salt)
        # Only training labels are read here. Test indices and shapes are metadata.
        targets = np.asarray(handle["Wh"][indices], dtype=np.float32)
        mean = np.mean(targets, axis=0, dtype=np.float64).astype(np.float32)
        std = np.maximum(
            np.std(targets, axis=0, dtype=np.float64).astype(np.float32), np.float32(1e-6)
        )
        if not np.isfinite(targets).all():
            raise ValueError("non-finite training labels")
        return {
            "path": str(path),
            "sha256": digest,
            "grid_field": spec["grid_field"],
            "grid_shape": list(handle[spec["grid_field"]].shape[1:]),
            "target_shape": list(handle["Wh"].shape[1:]),
            "train_count": len(indices),
            "validation_count": len(splits[1]),
            "test_count": len(splits[2]),
            "train_subset_hash": hashlib.sha256(indices.tobytes()).hexdigest(),
            "normalizer_hash": hashlib.sha256(mean.tobytes() + std.tobytes()).hexdigest(),
            "k_points_hash": hashlib.sha256(
                np.asarray(handle["k_points"], dtype=np.float32).tobytes()
            ).hexdigest(),
            "test_targets_loaded": False,
        }


def read_tasks(campaign: Path) -> list[dict[str, str]]:
    frozen = json.loads((campaign / "freeze.json").read_text(encoding="utf-8"))
    if file_digest(campaign / "task_manifest.csv") != frozen["manifest_sha256"]:
        raise ValueError("frozen manifest changed")
    rows = list(csv.DictReader((campaign / "task_manifest.csv").open(encoding="utf-8")))
    for row in rows:
        if file_digest(Path(row["config"])) != row["config_sha256"]:
            raise ValueError("frozen task config changed")
    return rows


def claim_task(directory: Path, name: str, record: dict) -> Path | None:
    claim = directory / name
    try:
        claim.mkdir(parents=True)
    except FileExistsError:
        return None
    write_json(claim / "claim.json", record)
    return claim


def audit_run(out: Path, row: dict, admission: bool) -> None:
    import torch

    from phc2d.forward.training.diagnostics import gate_record, parameter_record
    from phc2d.models import build_model

    cfg = yaml.safe_load((out / "config.resolved.yaml").read_text())
    payload = torch.load(out / "model.pt", map_location="cpu", weights_only=True)
    metrics = json.loads((out / "metrics.json").read_text())
    if admission and int(metrics["optimizer_steps"]) < 1:
        raise ValueError("admission did not perform an optimizer update")
    model = build_model(
        row["model"],
        input_shape=payload["input_shape"],
        output_shape=payload["output_shape"],
        **cfg["model"]["params"],
    )
    model.load_state_dict(payload["state_dict"], strict=True)
    gates = gate_record(model)
    updated = (
        True
        if not gates
        else all(
            bool(torch.count_nonzero(block.fusion.channel_logits.detach()))
            for block in model.blocks
        )
    )
    if admission and not updated:
        raise ValueError("channel gates did not update during admission")
    write_json(
        out / "contract_audit.json",
        dict(
            passed=True,
            config_sha256=row["config_sha256"],
            selection_metric="validation_bands_2_10_mre",
            loss="normalized_full_matrix_mse",
            gate_update_passed=updated,
            gates=gates,
            **parameter_record(model),
        ),
    )
    if not admission:
        required = [
            "epoch300.pt",
            "phase300_best.pt",
            "phase300_evidence.json",
            "training_state.pt",
        ]
        if any(not (out / name).is_file() for name in required):
            raise ValueError("missing phase or full-state evidence")
