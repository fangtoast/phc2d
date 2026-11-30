"""Frozen model identities, representations and expected plan cardinalities."""

from __future__ import annotations

EXPECTED_UPGRADE_SOURCES = 27


EXPECTED_BASELINE_SOURCES = 24


EXPECTED_EXECUTABLE_CELLS = 126


EXPECTED_NOT_APPLICABLE_CELLS = 18


R2_SUPPLEMENT_SEED = 0


EXPECTED_R2_NATIVE_CELLS = 18


EXPECTED_R2_CHECKPOINTS = 17


RESOLUTION_MODELS = {
    "mlp_mixer_band_v1",
    "convnext_band_v1",
    "tfno2d_band_v3",
    "dual_lane_band_operator_v1",
}


LANE_TO_REPRESENTATION = {"B": "binary", "G": "continuous"}


REPRESENTATION_TO_LANE = {value: key for key, value in LANE_TO_REPRESENTATION.items()}
