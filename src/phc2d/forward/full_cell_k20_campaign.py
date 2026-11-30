"""Compatibility exports for :mod:`phc2d.workflows.forward.training_studies.cutoff_study`."""

from phc2d.workflows.forward.training_studies.cutoff_study import (
    _main as main,
    CONFIGS as CONFIGS,
    DATASETS as DATASETS,
    LANES as LANES,
    MODELS as MODELS,
    VALIDATION_FROZEN_TRAINING_STATUSES as VALIDATION_FROZEN_TRAINING_STATUSES,
    finalize_campaign as finalize_campaign,
    freeze_campaign as freeze_campaign,
    plan_evaluation as plan_evaluation,
    run_evaluation_shard as run_evaluation_shard,
    run_task as run_task,
)

__all__ = [
    "freeze_campaign",
    "run_task",
    "plan_evaluation",
    "run_evaluation_shard",
    "finalize_campaign",
]


if __name__ == "__main__":
    main()
