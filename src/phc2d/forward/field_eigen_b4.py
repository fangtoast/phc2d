"""Compatibility exports for :mod:`phc2d.forward.field_prediction.dense_k`."""

from phc2d.forward.field_prediction.dense_k import (
    ROOT as ROOT,
    _atomic_write_json as _atomic_write_json,
    _calibration_rows as _calibration_rows,
    _case_rows as _case_rows,
    _decision as _decision,
    _hash as _hash,
    _json_fingerprint as _json_fingerprint,
    _load_b3_structures as _load_b3_structures,
    _load_checkpoint_case as _load_checkpoint_case,
    _load_resumable_partial as _load_resumable_partial,
    _partial_fingerprint as _partial_fingerprint,
    _partial_path as _partial_path,
    _read_sidecar as _read_sidecar,
    _resolve_pino_cases as _resolve_pino_cases,
    _root_path as _root_path,
    _source_index as _source_index,
    _support_rows as _support_rows,
    _validate_configured_cases as _validate_configured_cases,
    _validate_dataset_lineage as _validate_dataset_lineage,
    _verify_v2_source_lineage as _verify_v2_source_lineage,
    _write_csv as _write_csv,
    is_field_eigen_b4_dense_config as is_field_eigen_b4_dense_config,
    run_field_eigen_b4_dense_gate as run_field_eigen_b4_dense_gate,
)

__all__ = [
    "is_field_eigen_b4_dense_config",
    "run_field_eigen_b4_dense_gate",
]
