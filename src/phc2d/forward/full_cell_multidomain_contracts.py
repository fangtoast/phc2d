"""Compatibility exports for :mod:`phc2d.workflows.forward.multidomain.contracts`."""

from phc2d.workflows.forward.multidomain.contracts import (
    SCHEMA_VERSION as SCHEMA_VERSION,
    TRAINING_SUCCESS_STATUSES as TRAINING_SUCCESS_STATUSES,
    audit_dataset as audit_dataset,
    audit_training_runs as audit_training_runs,
    freeze_campaign as freeze_campaign,
    load_profile as load_profile,
    read_csv as read_csv,
    repository_commit as repository_commit,
    resolve_dataset_path as resolve_dataset_path,
    sha256_array as sha256_array,
    sha256_file as sha256_file,
    write_csv as write_csv,
)

__all__ = [
    "SCHEMA_VERSION",
    "TRAINING_SUCCESS_STATUSES",
    "audit_dataset",
    "audit_training_runs",
    "freeze_campaign",
    "load_profile",
    "read_csv",
    "repository_commit",
    "resolve_dataset_path",
    "sha256_array",
    "sha256_file",
    "write_csv",
]
