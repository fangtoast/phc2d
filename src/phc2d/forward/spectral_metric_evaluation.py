"""Compatibility exports for :mod:`phc2d.workflows.forward.checkpoint_comparison.spectral_metrics`."""

from phc2d.workflows.forward.checkpoint_comparison.spectral_metrics import (
    METRICS as METRICS,
    evaluate_manifest as evaluate_manifest,
    main as main,
    read_cell_arrays as read_cell_arrays,
    summarize_comparisons as summarize_comparisons,
    summarize_seeds as summarize_seeds,
    write_csv as write_csv,
)


if __name__ == "__main__":
    main()
