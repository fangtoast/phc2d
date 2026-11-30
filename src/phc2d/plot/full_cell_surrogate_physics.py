"""Public API for the spectral and solver sensitivity report."""

from phc2d.workflows.physics.surrogate_response import (
    build_full_cell_surrogate_physics,
    paired_bootstrap_mean_difference,
    response_difference_metrics,
    select_quantile_positions,
)

__all__ = ['build_full_cell_surrogate_physics', 'paired_bootstrap_mean_difference', 'response_difference_metrics', 'select_quantile_positions']
