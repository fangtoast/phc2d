"""Compatibility exports for :mod:`phc2d.forward.evaluation.band_metrics`."""

from phc2d.forward.evaluation.band_metrics import (
    AdjacentBandGap as AdjacentBandGap,
    BAND_GROUPS as BAND_GROUPS,
    GapCandidateFeatures as GapCandidateFeatures,
    GapEdgeSelection as GapEdgeSelection,
    compute_band_metrics as compute_band_metrics,
    compute_gap_candidate_features as compute_gap_candidate_features,
    compute_gap_decision_metrics as compute_gap_decision_metrics,
    compute_gap_margin_audit_metrics as compute_gap_margin_audit_metrics,
    compute_spectral_regression_metrics as compute_spectral_regression_metrics,
    derive_gap_decision_tolerances as derive_gap_decision_tolerances,
    enumerate_adjacent_gaps as enumerate_adjacent_gaps,
    paired_bootstrap_mre as paired_bootstrap_mre,
    select_largest_gap_edge as select_largest_gap_edge,
)

__all__ = [
    "AdjacentBandGap",
    "BAND_GROUPS",
    "GapCandidateFeatures",
    "GapEdgeSelection",
    "compute_band_metrics",
    "compute_gap_candidate_features",
    "compute_gap_decision_metrics",
    "compute_gap_margin_audit_metrics",
    "derive_gap_decision_tolerances",
    "enumerate_adjacent_gaps",
    "paired_bootstrap_mre",
    "select_largest_gap_edge",
]
