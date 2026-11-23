"""Contract tests for INV-GEN-001 configurable inverse targets.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from pathlib import Path

import pytest

from phc2d.data import InverseTargetSpec
from phc2d.inverse import TargetManifest


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "configs/research/target_manifests/inv_gen_001_pilot_target_v1.json"


def test_pilot_target_manifest_loads_with_multiple_objectives() -> None:
    manifest = TargetManifest.from_path(MANIFEST)

    assert manifest.experiment_id == "EXP-INV-017"
    assert manifest.physics["polarization"] == "TE"
    assert {target.objective_type for target in manifest.targets} == {
        "target_frequency_gap",
        "maximize_complete_gap",
    }
    assert all(target.band_indices == (4, 5) for target in manifest.targets)


def test_inverse_target_requires_objective_specific_value() -> None:
    with pytest.raises(ValueError, match="requires target_frequency"):
        InverseTargetSpec(
            target_id="missing-frequency",
            objective_type="target_frequency_gap",
            band_indices=(4, 5),
        )


def test_inverse_target_rejects_invalid_band_order() -> None:
    with pytest.raises(ValueError, match="strictly increasing"):
        InverseTargetSpec(
            target_id="bad-bands",
            objective_type="maximize_complete_gap",
            band_indices=(5, 4),
        )
