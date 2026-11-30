"""Bounded optimization of normalized Fourier design variables.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import math
from typing import Any

from phc2d.inverse.objectives.fourier import corrected_fourier_margin, fourier_surrogate_margin, robust_fourier_margin
from phc2d.inverse.search.bounded import optimize_adam, optimize_black_box


def optimize_fourier_adam(source: Any, predictor: Any, *, coefficient_keys: Any,
                          scales: Any, lower: Any, upper: Any, master_resolution: int,
                          input_resolution: int, temperature: float, lower_band: int,
                          target_frequency: float, beta: float, learning_rate: float,
                          steps: int, initial: Any = None) -> list[dict[str, Any]]:
    """Optimize normalized Fourier edits and return soft-objective evaluations.

    Selection and hard-geometry eligibility remain the responsibility of the
    existing Fourier screening interface; this function makes no MPB calls.
    """
    import torch

    keys = tuple(coefficient_keys)
    base = torch.tensor([float(source.parameters['modes'][i][component]) for i, component in keys]
                        + [float(source.parameters['threshold'])], dtype=torch.float64,
                        device=predictor.device)
    scale = torch.as_tensor(scales, dtype=base.dtype, device=base.device)
    if scale.shape != base.shape or not torch.isfinite(scale).all() or (scale <= 0).any():
        raise ValueError('one finite positive scale per parameter required')

    def objective(z: Any) -> Any:
        return fourier_surrogate_margin(source, predictor, base + scale * z,
                                        coefficient_keys=keys, master_resolution=master_resolution,
                                        input_resolution=input_resolution, temperature=temperature,
                                        lower_band=lower_band, target_frequency=target_frequency,
                                        beta=beta)

    start = torch.zeros_like(base) if initial is None else torch.as_tensor(initial, dtype=base.dtype, device=base.device)
    history = optimize_adam(objective, start, lower=lower, upper=upper,
                            learning_rate=learning_rate, steps=steps)
    for record in history:
        z = torch.as_tensor(record['parameters'], dtype=base.dtype, device=base.device)
        record['fourier_parameters'] = (base + scale * z).detach().cpu().tolist()
    return history


def optimize_fourier_black_box(source: Any, predictor: Any, *, coefficient_keys: Any,
                               scales: Any, lower: Any, upper: Any, master_resolution: int,
                               input_resolution: int, temperature: float, lower_band: int,
                               target_frequency: float, beta: float, evaluations: int,
                               seed: int, method: str, initial: Any = None) -> list[dict[str, Any]]:
    """Search the same normalized geometry and smooth objective as Fourier Adam."""
    import torch

    keys = tuple(coefficient_keys)
    base = torch.tensor([float(source.parameters['modes'][i][component]) for i, component in keys]
                        + [float(source.parameters['threshold'])], dtype=torch.float64,
                        device=predictor.device)
    scale = torch.as_tensor(scales, dtype=base.dtype, device=base.device)
    if scale.shape != base.shape or not torch.isfinite(scale).all() or (scale <= 0).any():
        raise ValueError('one finite positive scale per parameter required')

    def objective(z: Any) -> Any:
        return fourier_surrogate_margin(source, predictor, base + scale * z,
                                        coefficient_keys=keys, master_resolution=master_resolution,
                                        input_resolution=input_resolution, temperature=temperature,
                                        lower_band=lower_band, target_frequency=target_frequency,
                                        beta=beta)

    start = torch.zeros_like(base) if initial is None else torch.as_tensor(initial, dtype=base.dtype, device=base.device)
    history = optimize_black_box(objective, start, lower=lower, upper=upper,
                                 evaluations=evaluations, seed=seed, method=method)
    for record in history:
        z = torch.as_tensor(record['parameters'], dtype=base.dtype, device=base.device)
        record['fourier_parameters'] = (base + scale * z).detach().cpu().tolist()
    return history


def _corrected_search_setup(source: Any, predictor: Any, correction: Any, *,
                            coefficient_keys: Any, scales: Any, lower: Any, upper: Any,
                            master_resolution: int, input_resolution: int, temperature: float,
                            lower_band: int, target_frequency: float, beta: float) -> tuple[Any, ...]:
    """Construct the common corrected objective and inscribed local box."""
    import torch

    keys = tuple(coefficient_keys)
    base = torch.tensor([float(source.parameters['modes'][i][component]) for i, component in keys]
                        + [float(source.parameters['threshold'])], dtype=torch.float64,
                        device=predictor.device)
    scale = torch.as_tensor(scales, dtype=base.dtype, device=base.device)
    center = torch.as_tensor(correction.center, dtype=base.dtype, device=base.device)
    lo = torch.as_tensor(lower, dtype=base.dtype, device=base.device)
    hi = torch.as_tensor(upper, dtype=base.dtype, device=base.device)
    if (scale.shape != base.shape or center.shape != base.shape or lo.shape != base.shape
            or hi.shape != base.shape or not torch.isfinite(scale).all() or (scale <= 0).any()
            or not math.isfinite(correction.radius) or correction.radius <= 0):
        raise ValueError('invalid corrected optimization dimensions or scales')
    halfwidth = correction.radius / math.sqrt(len(base))
    lo = torch.maximum(lo, center - halfwidth)
    hi = torch.minimum(hi, center + halfwidth)

    def objective(z: Any) -> Any:
        return corrected_fourier_margin(source, predictor, base + scale*z, z, correction,
            coefficient_keys=keys, master_resolution=master_resolution, input_resolution=input_resolution,
            temperature=temperature, lower_band=lower_band, target_frequency=target_frequency, beta=beta)
    return objective, base, scale, center, lo, hi


def optimize_corrected_fourier_adam(source: Any, predictor: Any, correction: Any, *,
                                    coefficient_keys: Any, scales: Any, lower: Any, upper: Any,
                                    master_resolution: int, input_resolution: int,
                                    temperature: float, lower_band: int, target_frequency: float,
                                    beta: float, learning_rate: float, steps: int) -> list[dict[str, Any]]:
    """Optimize a frozen composite correction inside its local trust region.

    The parameter center is relative to the original source. The inscribed
    box keeps every optimizer evaluation within the fitted Euclidean radius.
    Candidate screening and physical acceptance are separate responsibilities.
    """
    import torch

    objective, base, scale, center, lo, hi = _corrected_search_setup(source, predictor, correction,
        coefficient_keys=coefficient_keys, scales=scales, lower=lower, upper=upper,
        master_resolution=master_resolution, input_resolution=input_resolution, temperature=temperature,
        lower_band=lower_band, target_frequency=target_frequency, beta=beta)

    history = optimize_adam(objective, center, lower=lo, upper=hi,
                            learning_rate=learning_rate, steps=steps)
    for row in history:
        z = torch.as_tensor(row['parameters'], dtype=base.dtype, device=base.device)
        row['fourier_parameters'] = (base + scale*z).detach().cpu().tolist()
    return history


def optimize_corrected_fourier_black_box(source: Any, predictor: Any, correction: Any, *,
                                         coefficient_keys: Any, scales: Any, lower: Any, upper: Any,
                                         master_resolution: int, input_resolution: int,
                                         temperature: float, lower_band: int, target_frequency: float,
                                         beta: float, evaluations: int, seed: int, method: str) -> list[dict[str, Any]]:
    """Search the same locally corrected objective without using its gradients."""
    import torch

    objective, base, scale, center, lo, hi = _corrected_search_setup(source, predictor, correction,
        coefficient_keys=coefficient_keys, scales=scales, lower=lower, upper=upper,
        master_resolution=master_resolution, input_resolution=input_resolution, temperature=temperature,
        lower_band=lower_band, target_frequency=target_frequency, beta=beta)

    history = optimize_black_box(objective, center, lower=lo.cpu().numpy(), upper=hi.cpu().numpy(),
                                 evaluations=evaluations, seed=seed, method=method)
    for row in history:
        z = torch.as_tensor(row['parameters'], dtype=base.dtype, device=base.device)
        row['fourier_parameters'] = (base + scale*z).detach().cpu().tolist()
    return history


def optimize_robust_fourier_adam(source: Any, predictor: Any, *, coefficient_keys: Any,
                                 scales: Any, lower: Any, upper: Any, master_resolution: int,
                                 input_resolution: int, temperature: float, offsets: Any,
                                 lower_band: int, target_frequency: float, beta: float,
                                 learning_rate: float, steps: int, initial: Any = None,
                                 scenario_reduction: str = 'worst') -> list[dict[str, Any]]:
    """Optimize the shared target margin across differentiable periodic offsets."""
    import torch

    keys = tuple(coefficient_keys)
    base = torch.tensor([float(source.parameters['modes'][i][component]) for i, component in keys]
                        + [float(source.parameters['threshold'])], dtype=torch.float64,
                        device=predictor.device)
    scale = torch.as_tensor(scales, dtype=base.dtype, device=base.device)
    if scale.shape != base.shape or not torch.isfinite(scale).all() or (scale <= 0).any():
        raise ValueError('one finite positive scale per parameter required')

    def objective(z: Any) -> Any:
        return robust_fourier_margin(source, predictor, base + scale*z,
            coefficient_keys=keys, master_resolution=master_resolution, input_resolution=input_resolution,
            temperature=temperature, offsets=offsets, lower_band=lower_band,
            target_frequency=target_frequency, beta=beta, scenario_reduction=scenario_reduction)

    start = torch.zeros_like(base) if initial is None else torch.as_tensor(initial, dtype=base.dtype, device=base.device)
    history = optimize_adam(objective, start, lower=lower, upper=upper,
                            learning_rate=learning_rate, steps=steps)
    for row in history:
        z = torch.as_tensor(row['parameters'], dtype=base.dtype, device=base.device)
        row['fourier_parameters'] = (base + scale*z).detach().cpu().tolist()
    return history


def optimize_corrected_robust_adam(source: Any, predictor: Any, corrections: Any, *, coefficient_keys: Any,
                                   scales: Any, lower: Any, upper: Any, master_resolution: int,
                                   input_resolution: int, temperature: float, offsets: Any,
                                   lower_band: int, target_frequency: float, beta: float,
                                   learning_rate: float, steps: int,
                                   scenario_reduction: str = 'worst') -> list[dict[str, Any]]:
    """Optimize scenario-specific physical corrections in their shared local radius."""
    import torch

    corrections = tuple(corrections)
    offsets = tuple(offsets)
    if not corrections or len(corrections) != len(offsets):
        raise ValueError('one correction per scenario required')
    keys = tuple(coefficient_keys)
    base = torch.tensor([float(source.parameters['modes'][i][component]) for i, component in keys]
                        + [float(source.parameters['threshold'])], dtype=torch.float64, device=predictor.device)
    scale = torch.as_tensor(scales, dtype=base.dtype, device=base.device)
    center = torch.as_tensor(corrections[0].center, dtype=base.dtype, device=base.device)
    lo = torch.as_tensor(lower, dtype=base.dtype, device=base.device)
    hi = torch.as_tensor(upper, dtype=base.dtype, device=base.device)
    if (scale.shape != base.shape or center.shape != base.shape or lo.shape != base.shape or hi.shape != base.shape
            or not torch.isfinite(scale).all() or (scale <= 0).any()
            or not math.isfinite(corrections[0].radius) or corrections[0].radius <= 0):
        raise ValueError('invalid corrected robust dimensions or scales')
    halfwidth = corrections[0].radius / math.sqrt(len(base))
    lo, hi = torch.maximum(lo, center-halfwidth), torch.minimum(hi, center+halfwidth)
    def objective(point: Any) -> Any:
        return robust_fourier_margin(source, predictor, base + scale*point,
            coefficient_keys=keys, master_resolution=master_resolution, input_resolution=input_resolution,
            temperature=temperature, offsets=offsets, lower_band=lower_band, target_frequency=target_frequency,
            beta=beta, scenario_reduction=scenario_reduction, normalized_point=point,
            scenario_corrections=corrections)
    history = optimize_adam(objective, center, lower=lo, upper=hi, learning_rate=learning_rate, steps=steps)
    for row in history:
        point = torch.as_tensor(row['parameters'], dtype=base.dtype, device=base.device)
        row['fourier_parameters'] = (base + scale*point).detach().cpu().tolist()
    return history
