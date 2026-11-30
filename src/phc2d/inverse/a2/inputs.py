"""Validate frozen inputs and surrogate identities for the A2 inverse benchmark.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping

import yaml

from phc2d.inverse.config import config_mapping
from phc2d.solvers.mpb import MpbBandSolverConfig


METHODS = ("retrieval", "direct_inverse", "single_mode_generator", "mixture_generator")
EVIDENCE_STATUS = "single_seed_formal_replay"
SURROGATE_OBJECTIVE_EVIDENCE_STATUS = "config_ready_surrogate_objective"
SURROGATE_ABLATION_MODELS = (
    "mlp",
    "res_mlp_wide",
    "lifted_cnn",
    "fno2d_band_v2",
    "mlp_query",
    "deep_onet_query_v2",
    "fno2d_query_v2",
)


def read_config(path: str | Path) -> dict[str, Any]:
    payload = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    return config_mapping(payload, name=str(path))


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def require_file_hash(path: str | Path, expected: str, *, label: str) -> str:
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"{label} not found: {target}")
    actual = sha256_file(target)
    if not expected or actual != str(expected).lower():
        raise ValueError(f"{label} SHA-256 mismatch: expected={expected!r}, actual={actual}")
    return actual


def protocol_config(cfg: Mapping[str, Any]) -> dict[str, Any]:
    return config_mapping(cfg.get("protocol"), name="protocol")


def dataset_config(cfg: Mapping[str, Any]) -> dict[str, Any]:
    return config_mapping(cfg.get("dataset"), name="dataset")


def postrepair_variants(cfg: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Validate and return the seven post-repair inverse-recipe entries."""

    matrix = config_mapping(cfg.get("surrogate_matrix"), name="surrogate_matrix")
    raw = matrix.get("variants")
    if not isinstance(raw, list) or not raw:
        raise ValueError("post-repair surrogate_matrix.variants must be a non-empty list")
    variants = [
        config_mapping(item, name=f"surrogate_matrix.variants[{index}]")
        for index, item in enumerate(raw)
    ]
    ids = tuple(str(item.get("id", "")).strip() for item in variants)
    if ids != SURROGATE_ABLATION_MODELS:
        raise ValueError(
            "post-repair variants must list the seven approved inverse recipes in order: "
            f"{list(SURROGATE_ABLATION_MODELS)!r}"
        )
    if str(matrix.get("reference_id", "")).strip() != "fno2d_band_v2":
        raise ValueError("post-repair reference_id must remain fno2d_band_v2")
    expected_epochs = tuple(
        int(item)
        for item in config_mapping(cfg.get("checkpoint_selection"), name="checkpoint_selection").get(
            "epochs", ()
        )
    )
    for variant in variants:
        variant_id = str(variant["id"])
        primary = config_mapping(variant.get("primary_ranker"), name=f"{variant_id}.primary_ranker")
        if str(primary.get("model_name", "")).strip() != variant_id:
            raise ValueError(f"post-repair primary ranker identity mismatch for {variant_id!r}")
        expected_kind = "query" if variant_id.endswith("_query") or "query_v2" in variant_id else "forward"
        if str(primary.get("kind", "")).strip().lower() != expected_kind:
            raise ValueError(f"post-repair primary ranker kind mismatch for {variant_id!r}")
        checkpoints = variant.get("generator_checkpoints")
        if not isinstance(checkpoints, list) or tuple(int(item.get("epoch", -1)) for item in checkpoints) != expected_epochs:
            raise ValueError(
                f"post-repair generator checkpoints for {variant_id!r} must match epochs "
                f"{list(expected_epochs)!r}"
            )
    return variants


def checkpoint_denylist(cfg: Mapping[str, Any]) -> tuple[set[str], tuple[str, ...]]:
    denylist = config_mapping(
        cfg.get("withdrawn_checkpoint_denylist"),
        name="withdrawn_checkpoint_denylist",
    )
    hashes = {str(item).strip().lower() for item in denylist.get("sha256", ())}
    prefixes = tuple(
        str(Path(str(item))).replace("\\", "/").rstrip("/").lower()
        for item in denylist.get("path_prefixes", ())
    )
    return hashes, prefixes


def require_checkpoint_allowed(
    cfg: Mapping[str, Any],
    path: str | Path,
    expected_hash: str,
    *,
    label: str,
) -> str:
    """Verify checkpoint lineage and reject withdrawn paths or hashes."""

    actual_hash = require_file_hash(path, expected_hash, label=label)
    denied_hashes, denied_prefixes = checkpoint_denylist(cfg)
    normalized_path = str(Path(path)).replace("\\", "/").lower()
    if actual_hash in denied_hashes:
        raise ValueError(f"{label} is withdrawn and denied by SHA-256: {actual_hash}")
    if any(normalized_path == prefix or normalized_path.startswith(f"{prefix}/") for prefix in denied_prefixes):
        raise ValueError(f"{label} is withdrawn and denied by path: {path}")
    return actual_hash


def surrogate_variants(cfg: Mapping[str, Any]) -> list[dict[str, Any]]:
    matrix = config_mapping(cfg.get("surrogate_matrix"), name="surrogate_matrix")
    raw_variants = matrix.get("variants")
    if not raw_variants and matrix.get("source_config"):
        source_path = Path(str(matrix["source_config"]))
        expected_hash = str(matrix.get("source_config_sha256", "")).strip()
        if expected_hash:
            require_file_hash(source_path, expected_hash, label="surrogate matrix source config")
        source_cfg = read_config(source_path)
        source_matrix = config_mapping(
            source_cfg.get("surrogate_matrix"),
            name=f"{source_path}:surrogate_matrix",
        )
        raw_variants = source_matrix.get("variants")
    if not isinstance(raw_variants, list) or not raw_variants:
        raise ValueError("surrogate_matrix.variants must be a non-empty list")
    variants = [
        config_mapping(item, name=f"surrogate_matrix.variants[{index}]")
        for index, item in enumerate(raw_variants)
    ]
    ids = [str(item.get("id", "")).strip() for item in variants]
    if any(not item for item in ids) or len(ids) != len(set(ids)):
        raise ValueError("surrogate_matrix variant ids must be non-empty and unique")
    model_names = [str(item.get("model_name", "")).strip() for item in variants]
    if tuple(model_names) != SURROGATE_ABLATION_MODELS:
        raise ValueError(
            "surrogate_matrix must list the seven frozen A2 variants in the approved order: "
            f"{list(SURROGATE_ABLATION_MODELS)!r}"
        )
    reference_id = str(matrix.get("reference_id", "")).strip()
    if reference_id != "fno2d_band_v2" or reference_id not in ids:
        raise ValueError("surrogate_matrix.reference_id must be fno2d_band_v2")
    for variant in variants:
        variant_id = str(variant["id"])
        kind = str(variant.get("kind", "")).strip().lower()
        expected_kind = (
            "query"
            if variant_id in {"mlp_query", "deep_onet_query_v2", "fno2d_query_v2"}
            else "forward"
        )
        if kind != expected_kind:
            raise ValueError(
                f"surrogate {variant_id!r} must use kind={expected_kind!r}, got {kind!r}"
            )
        if int(variant.get("seed", -1)) != 0:
            raise ValueError(f"surrogate {variant_id!r} must use validation-selected seed 0")
        if not str(variant.get("input_repr", "")).strip():
            raise ValueError(f"surrogate {variant_id!r} requires input_repr")
        if kind == "query" and str(variant.get("protocol", "")).strip() != "unseen_structure_all_k":
            raise ValueError(
                f"query surrogate {variant_id!r} must use protocol=unseen_structure_all_k"
            )
    return variants


def evidence_status(cfg: Mapping[str, Any]) -> str:
    return str(protocol_config(cfg).get("evidence_status", EVIDENCE_STATUS))


def is_objective_bridge(cfg: Mapping[str, Any]) -> bool:
    training = config_mapping(cfg.get("training"), name="training")
    return str(training.get("mode", "reconstruction")).strip().lower() == "objective_bridge"


def is_objective_bridge_test625(cfg: Mapping[str, Any]) -> bool:
    evaluation = config_mapping(cfg.get("evaluation"), name="evaluation")
    return is_objective_bridge(cfg) and str(evaluation.get("scope", "")).strip().lower() == (
        "full_test625_extension"
    )


def is_surrogate_ablation(cfg: Mapping[str, Any]) -> bool:
    matrix = config_mapping(cfg.get("surrogate_matrix"), name="surrogate_matrix")
    return bool(matrix.get("variants") or matrix.get("source_config"))


def is_postrepair_validation(cfg: Mapping[str, Any]) -> bool:
    """Return whether *cfg* selects the frozen post-repair validation lane."""

    protocol = protocol_config(cfg)
    return str(protocol.get("lane", "")).strip().lower() == "postrepair_validation"


def selected_training_run(cfg: Mapping[str, Any], *, run: Path) -> Path:
    evaluation = config_mapping(cfg.get("evaluation"), name="evaluation")
    selected = str(evaluation.get("selected_training_run", "")).strip()
    return Path(selected) if selected else run


def target_indices(cfg: Mapping[str, Any]) -> list[int]:
    manifest_path = Path(str(dataset_config(cfg)["target_manifest_path"]))
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    indices = payload.get("target_indices")
    if isinstance(indices, list):
        return [int(item) for item in indices]
    index_range = payload.get("target_index_range")
    if isinstance(index_range, Mapping):
        start = int(index_range["start"])
        stop_exclusive = int(index_range["stop_exclusive"])
        step = int(index_range.get("step", 1))
        if step <= 0 or stop_exclusive <= start:
            raise ValueError("target manifest target_index_range must be increasing")
        return list(range(start, stop_exclusive, step))
    raise ValueError("target manifest must contain target_indices or target_index_range")


def solver_config(cfg: Mapping[str, Any]) -> MpbBandSolverConfig:
    raw = config_mapping(cfg.get("solver"), name="solver")
    return MpbBandSolverConfig(
        num_bands=int(raw["num_bands"]),
        resolution=int(raw["resolution"]),
        polarization=str(raw["polarization"]),
        epsilon_air=float(raw["epsilon_air"]),
        epsilon_material=float(raw["epsilon_material"]),
        lattice_constant=float(raw["lattice_constant"]),
        eigensolver_tolerance=float(raw["eigensolver_tolerance"]),
        grid_shape=tuple(int(item) for item in raw["grid_shape"]),  # type: ignore[arg-type]
        band_guard_count=int(raw.get("band_guard_count", 0)),
        band_order_policy=str(raw.get("band_order_policy", "frequency_ascending")),
    )
