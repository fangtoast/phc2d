"""Compatibility exports for :mod:`phc2d.workflows.forward.full_cell_study.scale_campaign`."""

from phc2d.workflows.forward.full_cell_study.scale_campaign import (
    Aggregator as Aggregator,
    EPOCH_BUDGETS as EPOCH_BUDGETS,
    MODELS as MODELS,
    PRIMARY_REPRESENTATIONS as PRIMARY_REPRESENTATIONS,
    SEEDS as SEEDS,
    SlurmReader as SlurmReader,
    Submitter as Submitter,
    TERMINAL_FAILURE_STATES as TERMINAL_FAILURE_STATES,
    THRESHOLD_REPRESENTATIONS as THRESHOLD_REPRESENTATIONS,
    advance_campaign as advance_campaign,
    audit_wave as audit_wave,
    build_wave_plan as build_wave_plan,
    initialize_campaign as initialize_campaign,
    main as main,
)

__all__ = [
    "advance_campaign",
    "audit_wave",
    "build_wave_plan",
    "initialize_campaign",
]


if __name__ == "__main__":
    main()
