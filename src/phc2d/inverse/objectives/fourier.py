"""Band-edge objectives evaluated on Fourier design variables.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import math
from typing import Any

from phc2d.inverse.objectives.band_edges import smooth_band_edges, smooth_target_margin
from phc2d.surrogates import predict_bands_torch


def fourier_surrogate_margin(source: Any, predictor: Any, parameters: Any, *,
                             coefficient_keys: Any, master_resolution: int,
                             input_resolution: int, temperature: float,
                             lower_band: int, target_frequency: float, beta: float) -> Any:
    """Evaluate the smooth surrogate objective from analytic geometry parameters."""
    from phc2d.inverse.parameterizations.fourier import fourier_material_weight

    raster = fourier_material_weight(source, parameters, coefficient_keys=coefficient_keys,
                                     master_resolution=master_resolution,
                                     output_resolution=input_resolution, temperature=temperature)
    bands = predict_bands_torch(predictor, raster.unsqueeze(0))
    return smooth_target_margin(bands, lower_band=lower_band,
                                target_frequency=target_frequency, beta=beta)[0]


def corrected_fourier_margin(source: Any, predictor: Any, parameters: Any, normalized_point: Any,
                             correction: Any, *, coefficient_keys: Any, master_resolution: int,
                             input_resolution: int, temperature: float, lower_band: int,
                             target_frequency: float, beta: float) -> Any:
    """Use a frozen local composite-residual correction inside the soft objective."""
    import torch
    from phc2d.inverse.parameterizations.fourier import fourier_material_weight

    if not math.isfinite(target_frequency) or target_frequency <= 0:
        raise ValueError('target frequency must be positive and finite')
    raster = fourier_material_weight(source, parameters, coefficient_keys=coefficient_keys,
                                     master_resolution=master_resolution,
                                     output_resolution=input_resolution, temperature=temperature)
    edges = smooth_band_edges(predict_bands_torch(predictor, raster.unsqueeze(0)),
                              lower_band=lower_band, beta=beta)[0]
    corrected = correction.correct_tensor(normalized_point, edges)
    margins = torch.stack((target_frequency - corrected[0], corrected[1] - target_frequency))
    return -2 * torch.logsumexp(-beta * margins, dim=0) / (beta * target_frequency)


def robust_fourier_margin(source: Any, predictor: Any, parameters: Any, *, coefficient_keys: Any,
                          master_resolution: int, input_resolution: int, temperature: float,
                          offsets: Any, lower_band: int, target_frequency: float, beta: float,
                          scenario_reduction: str = 'worst', normalized_point: Any = None,
                          scenario_corrections: Any = None) -> Any:
    """Smooth target margin across periodic manufacturing scenarios."""
    import torch
    from phc2d.inverse.parameterizations.fourier import fourier_material_weight
    from phc2d.inverse.parameterizations.soft_offsets import periodic_soft_offset

    values = tuple(float(offset) for offset in offsets)
    if (not values or 0.0 not in values or len(set(values)) != len(values)
            or any(not math.isfinite(value) for value in values)
            or not math.isfinite(target_frequency) or target_frequency <= 0
            or scenario_reduction not in ('worst', 'mean')):
        raise ValueError('finite unique manufacturing offsets including zero are required')
    weight = fourier_material_weight(source, parameters, coefficient_keys=coefficient_keys,
                                     master_resolution=master_resolution,
                                     output_resolution=master_resolution, temperature=temperature)
    if input_resolution <= 0 or master_resolution % input_resolution:
        raise ValueError('input resolution must divide the master resolution')
    factor = master_resolution // input_resolution
    scenarios = []
    for offset in values:
        shifted = periodic_soft_offset(weight, offset=offset)
        scenarios.append(shifted.reshape(input_resolution, factor, input_resolution, factor).mean(dim=(1, 3)))
    edges = smooth_band_edges(predict_bands_torch(predictor, torch.stack(scenarios)), lower_band=lower_band, beta=beta)
    if scenario_corrections is not None:
        corrections = tuple(scenario_corrections)
        if normalized_point is None or len(corrections) != len(values):
            raise ValueError('one correction per scenario and a normalized point are required')
        first = corrections[0]
        if any(c.radius != first.radius or c.surrogate_contract_sha256 != first.surrogate_contract_sha256
               or not torch.equal(torch.as_tensor(c.center), torch.as_tensor(first.center)) for c in corrections):
            raise ValueError('scenario corrections do not share a local surrogate contract')
        edges = torch.stack([correction.correct_tensor(normalized_point, edges[i])
                             for i, correction in enumerate(corrections)])
    elif normalized_point is not None:
        raise ValueError('normalized point requires scenario corrections')
    margins = torch.stack((target_frequency - edges[:, 0], edges[:, 1] - target_frequency), dim=1)
    if scenario_reduction == 'mean':
        return (-2 * torch.logsumexp(-beta * margins, dim=1) / (beta * target_frequency)).mean()
    return -2 * torch.logsumexp(-beta * margins.flatten(), dim=0) / (beta * target_frequency)
