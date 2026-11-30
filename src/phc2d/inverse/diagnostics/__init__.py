"""Inverse-design sensitivity and candidate diagnostics."""

from __future__ import annotations

from pathlib import Path


def run_inverse_diagnose(config_path: str | Path) -> Path:
    """Check a configured run's candidate and replay gates."""
    from phc2d.workflows.inverse.design_diagnostics.candidate_gates import run_inverse_diagnose as diagnose

    return diagnose(config_path)


def run_inverse_design_diagnostic(config_path: str | Path) -> Path:
    """Reconstruct diagnostics for a configured design trace."""
    from phc2d.workflows.inverse.design_diagnostics.design_trace import run_inverse_design_diagnostic as diagnose

    return diagnose(config_path)


__all__ = ["run_inverse_design_diagnostic", "run_inverse_diagnose"]
