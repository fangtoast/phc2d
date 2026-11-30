"""Compatibility exports for split project-native Full-Wh upgrades.

The stable import path is retained for existing training and evaluation code.
Concrete implementations now live in one family-focused module each.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.models.band.convnext import build_convnext_band_v1
from phc2d.models.band.mixer import build_mlp_mixer_band_v1
from phc2d.models.band.factorized_operator import (
    build_dual_lane_band_operator_v1,
    build_tfno2d_band_v3,
)
from phc2d.models.band.gated_mlp import build_res_mlp_gated_v2

__all__ = [
    "build_convnext_band_v1",
    "build_dual_lane_band_operator_v1",
    "build_mlp_mixer_band_v1",
    "build_res_mlp_gated_v2",
    "build_tfno2d_band_v3",
]
