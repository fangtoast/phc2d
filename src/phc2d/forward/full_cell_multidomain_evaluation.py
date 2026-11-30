"""Compatibility exports for :mod:`phc2d.workflows.forward.multidomain.evaluation`."""

from phc2d.workflows.forward.multidomain.evaluation import (
    evaluation_plan_rows as evaluation_plan_rows,
    evaluation_status as evaluation_status,
    finalize_evaluation as finalize_evaluation,
    freeze_evaluation as freeze_evaluation,
    load_evaluation_campaign as load_evaluation_campaign,
    run_evaluation_task as run_evaluation_task,
)

__all__ = [
    "evaluation_plan_rows",
    "evaluation_status",
    "finalize_evaluation",
    "freeze_evaluation",
    "run_evaluation_task",
    "load_evaluation_campaign",
]
