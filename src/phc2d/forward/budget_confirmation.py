"""Compatibility exports for :mod:`phc2d.workflows.forward.training_studies.budget_confirmation`."""

from phc2d.workflows.forward.training_studies.budget_confirmation import (
    audit_campaign as audit_campaign,
    file_digest as file_digest,
    finish_native_when_complete as finish_native_when_complete,
    freeze_campaign as freeze_campaign,
    freeze_native_test as freeze_native_test,
    inspect_dataset as inspect_dataset,
    main as main,
    read_tasks as read_tasks,
    run_bundle as run_bundle,
    run_test_bundle as run_test_bundle,
    summarize_native_test as summarize_native_test,
    write_json as write_json,
    write_table as write_table,
)


if __name__ == "__main__":
    main()
