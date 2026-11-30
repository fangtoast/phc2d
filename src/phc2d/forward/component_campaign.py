"""Compatibility exports for :mod:`phc2d.workflows.forward.training_studies.component_ablation`."""

from phc2d.workflows.forward.training_studies.component_ablation import (
    CANDIDATE_PARAMS as CANDIDATE_PARAMS,
    FAMILIES as FAMILIES,
    SOURCES as SOURCES,
    freeze_accepted_seed0 as freeze_accepted_seed0,
    freeze_confirmation as freeze_confirmation,
    freeze_recovery as freeze_recovery,
    freeze_seed0_screen as freeze_seed0_screen,
    main as main,
)

__all__ = [
    "freeze_accepted_seed0",
    "freeze_confirmation",
    "freeze_recovery",
    "freeze_seed0_screen",
]


if __name__ == "__main__":
    main()
