"""Compatibility exports for :mod:`phc2d.workflows.forward.full_cell_study.scale_evaluation`."""

from phc2d.workflows.forward.full_cell_study.scale_evaluation import (
    COMPATIBLE_RESOLUTION_MODELS as COMPATIBLE_RESOLUTION_MODELS,
    EXPECTED_CURRENT_40K as EXPECTED_CURRENT_40K,
    EXPECTED_EXECUTABLE_CELLS as EXPECTED_EXECUTABLE_CELLS,
    EXPECTED_LEGACY_ABLATION as EXPECTED_LEGACY_ABLATION,
    EXPECTED_LEGACY_MAIN as EXPECTED_LEGACY_MAIN,
    EXPECTED_NOT_APPLICABLE_CELLS as EXPECTED_NOT_APPLICABLE_CELLS,
    EXPECTED_TOTAL_CELLS as EXPECTED_TOTAL_CELLS,
    _is_validation_checkpoint_result as _is_validation_checkpoint_result,
    build_evaluation_cells as build_evaluation_cells,
    finalize_evaluation_campaign as finalize_evaluation_campaign,
    main as main,
    plan_evaluation_campaign as plan_evaluation_campaign,
    record_submission as record_submission,
    run_evaluation_shard as run_evaluation_shard,
)

__all__ = [
    "build_evaluation_cells",
    "finalize_evaluation_campaign",
    "plan_evaluation_campaign",
    "record_submission",
    "run_evaluation_shard",
]


if __name__ == "__main__":
    main()
