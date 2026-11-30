"""Compatibility exports for :mod:`phc2d.workflows.forward.operator_comparison.campaign`."""

from phc2d.workflows.forward.operator_comparison.campaign import (
    AUTHORIZATION as AUTHORIZATION,
    MODELS as MODELS,
    PARTITIONS as PARTITIONS,
    audit_comparison_admission as audit_comparison_admission,
    audit_global_release as audit_global_release,
    audit_run as audit_run,
    claim_task as claim_task,
    freeze as freeze,
    load_profile as load_profile,
    main as main,
    task_configs as task_configs,
    worker as worker,
)


if __name__ == "__main__":
    main()
