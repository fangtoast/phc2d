"""Compatibility entry for the differentiable Fourier rasterizer.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from typing import Any, Sequence


def fourier_material_weight(source: Any, parameters: Any, *,
                            coefficient_keys: Sequence[tuple[int, str]],
                            master_resolution: int, output_resolution: int,
                            temperature: float | None) -> Any:
    """Rasterize Fourier edits via the inverse parameterization."""
    from phc2d.inverse.parameterizations.fourier import fourier_material_weight as rasterize

    return rasterize(source, parameters, coefficient_keys=coefficient_keys, master_resolution=master_resolution,
                     output_resolution=output_resolution, temperature=temperature)
