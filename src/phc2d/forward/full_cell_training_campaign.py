"""Compatibility exports for :mod:`phc2d.workflows.forward.training_studies.dual_lane_campaign`."""

from phc2d.workflows.forward.training_studies.dual_lane_campaign import (
    _main as main,
    ADMISSION_SUCCESS as ADMISSION_SUCCESS,
    JOINT_LANE as JOINT_LANE,
    SINGLE_LANES as SINGLE_LANES,
    SUCCESS as SUCCESS,
    audit_admission as audit_admission,
    finalize_training as finalize_training,
    freeze_campaign as freeze_campaign,
    run_task as run_task,
)

__all__ = [
    "freeze_campaign",
    "run_task",
    "audit_admission",
    "finalize_training",
]


if __name__ == "__main__":
    main()
