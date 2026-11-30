"""Compatibility exports for :mod:`phc2d.forward.field_prediction.target_residual`."""

from phc2d.forward.field_prediction.target_residual import (
    _calibration_rows as _calibration_rows,
    _candidate_decision as _candidate_decision,
    _pilot_candidate_decision as _pilot_candidate_decision,
    _structure_scores as _structure_scores,
    _unique_k_indices as _unique_k_indices,
    _validate_contract as _validate_contract,
    is_field_eigen_b4_target_residual_config as is_field_eigen_b4_target_residual_config,
    run_field_eigen_b4_target_residual as run_field_eigen_b4_target_residual,
)

__all__ = [
    "is_field_eigen_b4_target_residual_config",
    "run_field_eigen_b4_target_residual",
]
