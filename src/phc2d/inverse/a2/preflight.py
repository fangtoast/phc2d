"""Compatibility imports for generator-comparison admission checks."""

from phc2d.workflows.inverse.generator_comparison.admission import (
    ALLOWED_EVIDENCE_STATUSES as ALLOWED_EVIDENCE_STATUSES,
    BRIDGE_EVIDENCE_STATUS as BRIDGE_EVIDENCE_STATUS,
    BRIDGE_TEST625_EVIDENCE_STATUS as BRIDGE_TEST625_EVIDENCE_STATUS,
    SURROGATE_ABLATION_EVIDENCE_STATUSES as SURROGATE_ABLATION_EVIDENCE_STATUSES,
    SURROGATE_SCREEN_EVIDENCE_STATUS as SURROGATE_SCREEN_EVIDENCE_STATUS,
)
from phc2d.workflows.inverse.generator_comparison.postrepair_preflight import run_a2_postrepair_preflight as run_a2_postrepair_preflight
from phc2d.workflows.inverse.generator_comparison.preflight import run_a2_preflight as run_a2_preflight
from phc2d.workflows.inverse.generator_comparison.surrogate_preflight import run_a2_surrogate_preflight as run_a2_surrogate_preflight
