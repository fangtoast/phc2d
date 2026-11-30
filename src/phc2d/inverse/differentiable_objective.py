"""Compatibility exports for Fourier objectives and search algorithms.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.inverse.objectives.band_edges import (
    smooth_band_edges,
    smooth_target_margin,
)
from phc2d.inverse.objectives.fourier import (
    fourier_surrogate_margin,
    corrected_fourier_margin,
    robust_fourier_margin,
)
from phc2d.inverse.search.bounded import (
    optimize_adam,
    optimize_black_box,
)
from phc2d.inverse.search.fourier import (
    optimize_fourier_adam,
    optimize_fourier_black_box,
    optimize_corrected_fourier_adam,
    optimize_corrected_fourier_black_box,
    optimize_robust_fourier_adam,
    optimize_corrected_robust_adam,
)

__all__ = [
    "smooth_band_edges",
    "smooth_target_margin",
    "fourier_surrogate_margin",
    "corrected_fourier_margin",
    "robust_fourier_margin",
    "optimize_adam",
    "optimize_black_box",
    "optimize_fourier_adam",
    "optimize_fourier_black_box",
    "optimize_corrected_fourier_adam",
    "optimize_corrected_fourier_black_box",
    "optimize_robust_fourier_adam",
    "optimize_corrected_robust_adam",
]
