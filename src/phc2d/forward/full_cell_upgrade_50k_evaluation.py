"""Compatibility exports for :mod:`phc2d.workflows.forward.model_upgrades.evaluation`."""

from phc2d.workflows.forward.model_upgrades.evaluation import (
    DIRECT_BASELINES as DIRECT_BASELINES,
    EXPECTED_BASELINE_SOURCES as EXPECTED_BASELINE_SOURCES,
    EXPECTED_EXECUTABLE_CELLS as EXPECTED_EXECUTABLE_CELLS,
    EXPECTED_NOT_APPLICABLE_CELLS as EXPECTED_NOT_APPLICABLE_CELLS,
    EXPECTED_R2_CHECKPOINTS as EXPECTED_R2_CHECKPOINTS,
    EXPECTED_R2_NATIVE_CELLS as EXPECTED_R2_NATIVE_CELLS,
    EXPECTED_UPGRADE_SOURCES as EXPECTED_UPGRADE_SOURCES,
    LANE_TO_REPRESENTATION as LANE_TO_REPRESENTATION,
    R2_SUPPLEMENT_SEED as R2_SUPPLEMENT_SEED,
    REPRESENTATION_TO_LANE as REPRESENTATION_TO_LANE,
    RESOLUTION_MODELS as RESOLUTION_MODELS,
    _evaluate_cell_r2 as _evaluate_cell_r2,
    _last_history_epoch as _last_history_epoch,
    _sha256 as _sha256,
    _sha256_array as _sha256_array,
    build_evaluation_cells as build_evaluation_cells,
    coordinate_r2_statistics as coordinate_r2_statistics,
    finalize_evaluation_campaign as finalize_evaluation_campaign,
    finalize_r2_supplement as finalize_r2_supplement,
    finalize_threshold_diagnostic as finalize_threshold_diagnostic,
    main as main,
    plan_evaluation_campaign as plan_evaluation_campaign,
    plan_r2_supplement as plan_r2_supplement,
    plan_threshold_diagnostic as plan_threshold_diagnostic,
    render_final_markdown_report as render_final_markdown_report,
    run_evaluation_shard as run_evaluation_shard,
    run_r2_supplement as run_r2_supplement,
    run_threshold_shard as run_threshold_shard,
    summarize_coordinate_r2 as summarize_coordinate_r2,
)

__all__ = [
    "build_evaluation_cells",
    "finalize_evaluation_campaign",
    "finalize_r2_supplement",
    "finalize_threshold_diagnostic",
    "coordinate_r2_statistics",
    "plan_threshold_diagnostic",
    "plan_evaluation_campaign",
    "plan_r2_supplement",
    "run_evaluation_shard",
    "run_r2_supplement",
    "run_threshold_shard",
    "summarize_coordinate_r2",
]


if __name__ == "__main__":
    main()
