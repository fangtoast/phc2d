"""Compatibility exports for :mod:`phc2d.workflows.forward.training_studies.parameter_ablation`."""

from phc2d.workflows.forward.training_studies.parameter_ablation import (
    EXPECTED_MODELS as EXPECTED_MODELS,
    LEDGER_FIELDS as LEDGER_FIELDS,
    MANIFEST_FIELDS as MANIFEST_FIELDS,
    SELECTABLE_HEAD_MODELS as SELECTABLE_HEAD_MODELS,
    audit_stage as audit_stage,
    freeze_parameter_ablation as freeze_parameter_ablation,
    main as main,
    run_manifest_case as run_manifest_case,
    summarize_stage_b as summarize_stage_b,
)

__all__ = [
    "audit_stage",
    "freeze_parameter_ablation",
    "run_manifest_case",
    "summarize_stage_b",
]


if __name__ == "__main__":
    main()
