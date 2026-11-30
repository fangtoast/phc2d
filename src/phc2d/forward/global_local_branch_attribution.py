"""Compatibility exports for :mod:`phc2d.workflows.forward.training_studies.branch_attribution`."""

from phc2d.workflows.forward.training_studies.branch_attribution import (
    EXPERIMENT_ID as EXPERIMENT_ID,
    INTERVENTIONS as INTERVENTIONS,
    diagnostic_indices as diagnostic_indices,
    finalize_campaign as finalize_campaign,
    freeze_campaign as freeze_campaign,
    main as main,
    output_distance as output_distance,
    preflight_campaign as preflight_campaign,
    run_validation_shard as run_validation_shard,
    status_campaign as status_campaign,
)

__all__ = [
    "INTERVENTIONS",
    "diagnostic_indices",
    "finalize_campaign",
    "freeze_campaign",
    "output_distance",
    "preflight_campaign",
    "run_validation_shard",
    "status_campaign",
]


if __name__ == "__main__":
    main()
