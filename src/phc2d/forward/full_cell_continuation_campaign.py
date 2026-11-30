"""Compatibility exports for :mod:`phc2d.workflows.forward.full_cell_study.continuation`."""

from phc2d.workflows.forward.full_cell_study.continuation import (
    TASKS as TASKS,
    finalize_evaluation_inventory as finalize_evaluation_inventory,
    freeze_campaign as freeze_campaign,
    main as main,
    preflight_task as preflight_task,
    run_task as run_task,
)

__all__ = [
    "finalize_evaluation_inventory",
    "freeze_campaign",
    "preflight_task",
    "run_task",
]


if __name__ == "__main__":
    main()
