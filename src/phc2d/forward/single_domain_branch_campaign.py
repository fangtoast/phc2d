"""Compatibility exports for :mod:`phc2d.workflows.forward.branch_ablation.campaign`."""

from phc2d.workflows.forward.branch_ablation.campaign import (
    AUTHORIZATION as AUTHORIZATION,
    EXTERNAL_TARGETS as EXTERNAL_TARGETS,
    PLATFORM_RELEASE_AUTHORIZATION as PLATFORM_RELEASE_AUTHORIZATION,
    ROOTS as ROOTS,
    audit_admission as audit_admission,
    audit_release as audit_release,
    freeze as freeze,
    main as main,
    release_platform as release_platform,
    task_configs as task_configs,
    worker as worker,
)


if __name__ == "__main__":
    main()
