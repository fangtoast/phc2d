"""Compatibility exports for :mod:`phc2d.workflows.forward.model_upgrades.validation_selection`."""

from phc2d.workflows.forward.model_upgrades.validation_selection import (
    EXPECTED_STATUSES as EXPECTED_STATUSES,
    HEAD_NAMES as HEAD_NAMES,
    MODEL_NAMES as MODEL_NAMES,
    TASK_PATTERN as TASK_PATTERN,
    collect_validation_rows as collect_validation_rows,
    freeze_head_selection as freeze_head_selection,
    main as main,
    run_selection as run_selection,
    summarize_validation as summarize_validation,
)

__all__ = [
    "collect_validation_rows",
    "freeze_head_selection",
    "run_selection",
    "summarize_validation",
]


if __name__ == "__main__":
    main()
