"""Compatibility contracts for historical forward import and worker paths."""

from importlib import import_module
import subprocess
import sys

import pytest


@pytest.mark.parametrize(
    ("old", "new", "operation", "argument"),
    [
        (
            "phc2d.forward.full_cell",
            "phc2d.forward.training.full_cell",
            "run_full_cell_forward",
            "--admission-probe",
        ),
        (
            "phc2d.forward.official_comparison_test",
            "phc2d.workflows.forward.operator_comparison.evaluate",
            "evaluate",
            "--save-predictions",
        ),
        (
            "phc2d.forward.single_domain_branch_test",
            "phc2d.workflows.forward.branch_ablation.held_out",
            "test_worker",
            "test",
        ),
        (
            "phc2d.inverse.checkpoint_validation_replay",
            "phc2d.workflows.forward.checkpoint_validation",
            "replay",
            "--tolerance-pct-points",
        ),
    ],
)
def test_worker_alias_and_arguments(old, new, operation, argument):
    assert getattr(import_module(old), operation) is getattr(import_module(new), operation)
    for module in old, new:
        help_text = subprocess.check_output([sys.executable, "-m", module, "--help"], text=True)
        assert argument in help_text


def test_forward_config_keeps_legacy_imports():
    from phc2d.forward.training.config import ForwardTrainingConfig
    from phc2d.training import ForwardTrainingConfig as legacy_export
    from phc2d.training.config import ForwardTrainingConfig as legacy_module_export

    assert ForwardTrainingConfig is legacy_export is legacy_module_export
