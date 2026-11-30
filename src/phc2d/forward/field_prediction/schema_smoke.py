"""Inspect lightweight near-field data and publish the schema-smoke report.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import (
    Any,
    Mapping,
)

import numpy as np

from phc2d.data import (
    DataRepresentationSpec,
    infer_dataset_schema,
    make_input,
    make_target,
    validate_representation_compatibility,
)
from phc2d.forward.config import ForwardRunConfig
from phc2d.forward.native_dataset import (
    NEAR_FIELD_OUTPUTS,
    split_indices,
)
from phc2d.forward.training.run_context import (
    finalize_run_meta,
    prepare_run,
    write_history,
)
from phc2d.plot.forward_metrics import save_metric_figure
from phc2d.runs import (
    write_metrics,
    write_results,
)


@dataclass(frozen=True)
class FieldSampleBundle:
    """Small row-based bundle for HDF5 near-field schema smoke."""

    samples: list[dict[str, Any]]
    idx_train: np.ndarray
    idx_val: np.ndarray
    idx_test: np.ndarray

    @property
    def n_samples(self) -> int:
        return len(self.samples)


def decode_scalar(value: Any) -> Any:
    if isinstance(value, bytes):
        try:
            return value.decode("utf-8")
        except UnicodeDecodeError:
            return value.decode("latin-1", errors="ignore")
    return value


def parse_jsonish(value: Any) -> dict[str, Any]:
    if value is None:
        return {}
    if isinstance(value, bytes):
        text = value.decode("utf-8", errors="ignore")
    else:
        text = str(value)
    try:
        payload = json.loads(text)
    except Exception:
        return {}
    return payload if isinstance(payload, dict) else {}


def default_split_indices(n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    n_train = max(1, int(0.8 * n))
    n_val = max(n_train, int(0.9 * n))
    return (
        np.arange(n_train, dtype=np.int64),
        np.arange(n_train, n_val, dtype=np.int64),
        np.arange(n_val, n, dtype=np.int64),
    )


def load_field_bundle(path: Path, spec: DataRepresentationSpec) -> FieldSampleBundle:
    try:
        import h5py
    except ImportError as exc:
        raise ImportError("h5py is required for near-field HDF5 smoke mode.") from exc

    with h5py.File(path, "r") as handle:
        arrays: dict[str, np.ndarray] = {}
        for name in ("rho", "epsilon", "eps", "efield", "hfield", "freqs", "k_points", "band_index"):
            if name in handle:
                arrays[name] = np.asarray(handle[name], dtype=np.float32)
            if name in {"epsilon", "eps"} and "eps" not in arrays and "epsilon" in arrays:
                arrays["eps"] = arrays["epsilon"]
        attrs: dict[str, Any] = {decode_scalar(k): decode_scalar(v) for k, v in handle.attrs.items()}
        metadata = parse_jsonish(attrs.get("metadata_json", attrs.get("metadata_jsonl", {})))
        if not metadata:
            metadata = {}
        if attrs.get("metadata") is not None and not metadata:
            metadata = parse_jsonish(attrs.get("metadata"))
        for item in ("source", "boundary_condition", "grid_spacing", "domain_metadata", "polarization"):
            if item in attrs:
                metadata[item] = attrs[item]

    n_samples = 0
    for value in arrays.values():
        if value.ndim > 0:
            n_samples = max(n_samples, int(value.shape[0]))
    if n_samples <= 0:
        raise ValueError(f"Near-field dataset has no samples: {path}")

    idx_train, idx_val, idx_test = default_split_indices(n_samples)
    samples: list[dict[str, Any]] = []
    for index in range(n_samples):
        row = {
            "metadata": metadata,
            "source": metadata.get("source"),
            "polarization": metadata.get("polarization"),
            "frequency": arrays.get("freqs", [])[index] if "freqs" in arrays else None,
            "k_points": arrays.get("k_points", [])[index] if "k_points" in arrays else None,
            "band_index": arrays.get("band_index", [])[index] if "band_index" in arrays else None,
        }
        for key in ("rho", "epsilon", "eps", "efield", "hfield"):
            if key in arrays:
                row[key] = arrays[key][index]
        samples.append(row)
    if spec.output_target in NEAR_FIELD_OUTPUTS and not (
        spec.input_repr == "field_conditioned" or spec.input_repr in {"epsilon_grid", "rho_grid", "rho_wedge", "image_binary", "image_epsilon"}
    ):
        raise ValueError("near-field output requires field or field-conditioned input representation in this smoke path")
    return FieldSampleBundle(
        samples=samples,
        idx_train=idx_train,
        idx_val=idx_val,
        idx_test=idx_test,
    )


def coerce_payload_numpy(value: Any) -> np.ndarray:
    return np.asarray(value, dtype=np.float64)


def relative_l2_error(y_true: np.ndarray, y_pred: np.ndarray, *, floor: float) -> float:
    diff = np.asarray(y_pred, dtype=np.float64) - np.asarray(y_true, dtype=np.float64)
    den = float(np.linalg.norm(np.asarray(y_true, dtype=np.float64)))
    den = max(float(den), float(floor))
    return float(np.linalg.norm(diff) / den)


def flatten_field_values(payload: Any) -> dict[str, np.ndarray]:
    if isinstance(payload, dict):
        return {str(key): coerce_payload_numpy(value) for key, value in payload.items() if value is not None}
    return {"field": coerce_payload_numpy(payload)}


def field_metrics_from_zero_prediction(target_payload: Any, *, floor: float) -> tuple[dict[str, Any], dict[str, np.ndarray]]:
    payloads = flatten_field_values(target_payload)
    metrics: dict[str, Any] = {}
    prediction_map: dict[str, np.ndarray] = {}
    if not payloads:
        return metrics, prediction_map

    field_errors: list[float] = []
    for key, true_value in payloads.items():
        pred = np.zeros_like(true_value, dtype=np.float64)
        prediction_map[key] = pred
        if key.lower().startswith("te"):
            metrics["te_relative_l2_field_error"] = relative_l2_error(true_value, pred, floor=floor)
        elif key.lower().startswith("tm"):
            metrics["tm_relative_l2_field_error"] = relative_l2_error(true_value, pred, floor=floor)
        field_errors.append(relative_l2_error(true_value, pred, floor=floor))
    if field_errors:
        metrics["relative_l2_field_error"] = float(np.mean(field_errors))
    if "te_relative_l2_field_error" not in metrics:
        metrics["te_relative_l2_field_error"] = None
    if "tm_relative_l2_field_error" not in metrics:
        metrics["tm_relative_l2_field_error"] = None
    return metrics, prediction_map


def shape_map(payload: Any) -> dict[str, list[int]]:
    payloads = flatten_field_values(payload)
    return {key: list(value.shape) for key, value in payloads.items()}


def write_field_report(
    run_dir: Path,
    *,
    config: ForwardRunConfig,
    schema: Mapping[str, Any],
    sample_shape: Mapping[str, Any],
    metrics: Mapping[str, Any],
    status: str,
    report_path: Path | None = None,
) -> None:
    lines = [
        "# Near-field feasibility smoke report",
        "",
        f"- experiment_id: {config.experiment_id}",
        f"- dataset_path: {config.dataset_path}",
        f"- run_dir: {run_dir}",
        f"- status: {status}",
        f"- representation: {config.representation.input_repr} -> {config.representation.output_target}",
        "",
        "## dataset schema",
        f"- kind: {schema.get('kind')}",
        f"- n_samples: {schema.get('n_samples')}",
        f"- rho_shape: {schema.get('rho_shape')}",
        f"- grid_shape: {schema.get('grid_shape')}",
        f"- k_points: {schema.get('k_points')}",
        f"- n_bands: {schema.get('n_bands')}",
        "",
        "## sample payload shape",
    ]
    for key, value in sample_shape.items():
        lines.append(f"- {key}: {value}")
    lines.extend(
        [
            "",
            "## metric smoke",
            *(f"- {key}: {value}" for key, value in metrics.items()),
        ]
    )
    report_payload = "\n".join(lines)
    # Keep legacy artifact name for compatibility.
    (run_dir / "near_field_feasibility.md").write_text(report_payload, encoding="utf-8")

    if report_path is None:
        return
    if report_path.name.strip():
        report_path = Path(report_path)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report_payload, encoding="utf-8")


def run_forward_schema_smoke(
    config: ForwardRunConfig,
    *,
    run_dir_override: Path | None = None,
) -> Path:
    wall_start = time.perf_counter()
    run_dir, logger, run_meta = prepare_run(config, action="schema_smoke", run_dir_override=run_dir_override)
    logger.info("Starting near-field schema-only smoke; this is not MPB/Meep validation.")

    schema = infer_dataset_schema(config.dataset_path)
    problems = validate_representation_compatibility(schema, config.representation)
    if problems:
        joined = "; ".join(problems)
        raise ValueError(f"Config is incompatible with dataset schema: {joined}")

    bundle = load_field_bundle(config.dataset_path, config.representation)
    if bundle.n_samples <= 0:
        raise ValueError(f"Near-field dataset has no valid samples: {config.dataset_path}")

    sample_row = bundle.samples[0]
    input_payload = make_input(sample_row, config.representation)
    target_payload = make_target(sample_row, config.representation)
    if target_payload is None:
        raise ValueError(
            f"Output target '{config.representation.output_target}' is unavailable for first sample in {config.dataset_path}"
        )

    start = time.perf_counter()
    field_metrics, _ = field_metrics_from_zero_prediction(
        target_payload,
        floor=config.relative_error_floor,
    )
    inference_time_s = time.perf_counter() - start

    payload_shapes = {
        "input": list(np.asarray(input_payload).shape)
        if not isinstance(input_payload, dict)
        else {
            str(key): (
                list(np.asarray(value).shape)
                if isinstance(value, (list, tuple, np.ndarray))
                else [type(value).__name__]
            )
            for key, value in input_payload.items()
        },
        "target": shape_map(target_payload),
    }

    metrics = dict(field_metrics)
    metrics.update(
        {
            "field_inference_time_s": float(inference_time_s),
            "field_inference_time_per_sample_ms": float(1000.0 * inference_time_s),
            "setup_time_s": 0.0,
            "wall_time_total_s": float(time.perf_counter() - wall_start),
            "model_not_trained": True,
            "n_samples": int(bundle.n_samples),
            "n_train": int(len(split_indices(bundle, "train"))),
            "n_val": int(len(split_indices(bundle, "val"))),
            "n_test": int(len(split_indices(bundle, "test"))),
        }
    )
    write_history(
        run_dir / "history.csv",
        [
            {
                "kind": "schema_smoke",
                "sample_index": 0,
                "wall_time_total_s": metrics["wall_time_total_s"],
                "field_inference_time_s": metrics["field_inference_time_s"],
            }
        ],
    )
    write_metrics(run_dir, metrics)
    write_results(
        run_dir,
        {
            "status": "ok",
            "stage": "forward_train_schema_only",
            "run_dir": str(run_dir),
            "smoke_only_no_mpb_meep": True,
            "dataset_path": str(config.dataset_path),
            "model_name": config.model_name,
            "schema_only": True,
            "validation_boundary": "local_smoke_no_mpb_meep",
            "metrics": {key: value for key, value in metrics.items() if isinstance(value, (int, float))},
        },
    )
    write_field_report(
        run_dir,
        config=config,
        schema=schema,
        sample_shape=payload_shapes,
        metrics={k: v for k, v in metrics.items() if isinstance(v, (int, float)) or v is None},
        status="ok",
        report_path=Path(config.report_path) if config.report_path else None,
    )
    save_metric_figure(run_dir, metrics)
    logger.info("Finished near-field schema smoke: %s", run_dir)
    finalize_run_meta(run_dir, run_meta, wall_time_s=float(time.perf_counter() - wall_start))
    return run_dir
