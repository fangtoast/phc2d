"""Compatibility exports for :mod:`phc2d.workflows.forward.training_studies.bridge`."""

from phc2d.workflows.forward.training_studies.bridge import (
    audit_training_manifest as audit_training_manifest,
    run_training_task as run_training_task,
    VARIANTS as VARIANTS,
    finalize_g3 as finalize_g3,
    freeze_exp_fwd_020_continuations as freeze_exp_fwd_020_continuations,
    freeze_g1 as freeze_g1,
    freeze_g2 as freeze_g2,
    freeze_g3 as freeze_g3,
    main as main,
    preflight_g3 as preflight_g3,
    run_g3_shard as run_g3_shard,
    status_g3 as status_g3,
)

__all__ = [
    "freeze_g1",
    "freeze_g2",
    "freeze_exp_fwd_020_continuations",
    "freeze_g3",
    "run_training_task",
    "audit_training_manifest",
    "preflight_g3",
    "run_g3_shard",
    "status_g3",
    "finalize_g3",
]


if __name__ == "__main__":
    main()
