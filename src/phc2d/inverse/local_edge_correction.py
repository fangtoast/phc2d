"""Compatibility exports from phc2d.inverse.feedback.correction.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.inverse.feedback.correction import (
    LocalEdgeCorrection,
    fit_local_edge_correction,
    fit_composite_edge_correction,
    correct_projected_with_anchor,
)

__all__ = [
    "LocalEdgeCorrection",
    "fit_local_edge_correction",
    "fit_composite_edge_correction",
    "correct_projected_with_anchor",
]
