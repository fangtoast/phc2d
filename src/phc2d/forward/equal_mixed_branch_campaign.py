"""Compatibility exports for :mod:`phc2d.workflows.forward.branch_ablation.mixed_sources`."""

from phc2d.workflows.forward.branch_ablation.mixed_sources import (
    audit_admission as audit_admission,
    main as main,
    prepare_platform as prepare_platform,
    record_authorization as record_authorization,
    submit as submit,
    worker as worker,
)


if __name__ == "__main__":
    main()
