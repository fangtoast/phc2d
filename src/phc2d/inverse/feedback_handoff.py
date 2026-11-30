"""Compatibility imports for phc2d.replay.feedback_results."""

from phc2d.replay.feedback_results import (
    build_nominal_solver_manifest as build_nominal_solver_manifest,
    build_structure_solver_manifest as build_structure_solver_manifest,
    consume_nominal_solver_result as consume_nominal_solver_result,
    build_robust_solver_manifest as build_robust_solver_manifest,
    build_robust_worker_manifest as build_robust_worker_manifest,
    validate_robust_observation as validate_robust_observation,
    validate_nominal_observation_from_robust as validate_nominal_observation_from_robust,
    consume_robust_solver_result as consume_robust_solver_result,
    consume_robust_worker_group as consume_robust_worker_group,
)
