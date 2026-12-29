"""Bounded x0 guidance from a frozen sampled-band surrogate."""
from __future__ import annotations

import math

from phc2d.inverse.generative.spectral_laws import periodic_tv_loss_torch
from phc2d.inverse.objectives.band_edges import smooth_target_margin


def _periodic_boundary(mask):
    import torch

    boundary = torch.zeros_like(mask, dtype=torch.bool)
    for axis in (0, 1):
        for shift in (-1, 1):
            boundary |= torch.roll(mask, shifts=shift, dims=axis) != mask
    return boundary


def make_margin_guidance(predictor, *, lower_band: int, target_frequency: float,
                         beta: float, step_size: float, first_timestep: int,
                         last_timestep: int, interval: int = 1,
                         lambda_tv: float = 0.0):
    """Increase sampled surrogate margin with a bounded per-pixel x0 step.

    The surrogate predicts material fractions on [0, 1]; diffusion uses [-1, 1].
    When ``lambda_tv > 0``, subtracts isotropic periodic TV on ``fraction`` so
    CNN + TV comparisons share the exact same smoothness operator as PhysLaw G6.
    This heuristic is not an MPB result. The caller must validate hard masks.
    """
    if (not math.isfinite(step_size) or step_size < 0 or first_timestep < last_timestep
            or last_timestep < 0 or isinstance(interval, bool) or not isinstance(interval, int)
            or interval < 1 or not math.isfinite(lambda_tv) or lambda_tv < 0):
        raise ValueError('invalid guidance step, TV weight, or timestep window')

    def callback(x0, timestep):
        import torch

        t = int(timestep[0].item())
        if not torch.all(timestep == t):
            raise ValueError('guidance requires a common batch timestep')
        if (step_size == 0 or not last_timestep <= t <= first_timestep
                or (first_timestep - t) % interval != 0):
            return x0
        if x0.ndim != 4 or x0.shape[1] != 1:
            raise ValueError('guidance requires one raster channel')
        with torch.enable_grad():
            variable = x0.detach().requires_grad_(True)
            fraction = ((variable[:, 0] + 1.0) * 0.5).clamp(0, 1)
            bands = predictor.predict_torch(fraction)
            margin = smooth_target_margin(bands, lower_band=lower_band,
                                          target_frequency=target_frequency, beta=beta)
            objective = margin
            if lambda_tv > 0.0:
                objective = objective - float(lambda_tv) * periodic_tv_loss_torch(fraction)
            gradient = torch.autograd.grad(objective.sum(), variable)[0]
        if not torch.isfinite(gradient).all():
            raise ValueError('nonfinite surrogate guidance gradient')
        # A bounded maximum pixel change gives step_size a resolution-independent meaning.
        maximum = gradient.abs().flatten(1).amax(dim=1).clamp_min(1e-12)
        normalized = gradient / maximum[:, None, None, None]
        return (x0.detach() + step_size * normalized).clamp(-1, 1)

    return callback


def band_width_score(edges, *, relative: bool):
    """Signed width or gap-to-midgap ratio for adjacent frequency edges."""
    width = edges[..., 1] - edges[..., 0]
    return 2 * width / edges.sum(-1) if relative else width


def make_boundary_width_guidance(operator, *, max_pixels: int, timestep: int = 0, relative: bool = False):
    """Guide one clean estimate with binary boundary flips that improve proxy width.

    The operator returns sampled lower and upper edges. Each sample is treated
    separately; the returned tensor remains one output per input noise sample.
    The proxy is a development signal and does not certify a physical gap.
    """
    if isinstance(max_pixels, bool) or not isinstance(max_pixels, int) or max_pixels < 1:
        raise ValueError('max_pixels must be a positive integer')
    if isinstance(timestep, bool) or not isinstance(timestep, int) or timestep < 0:
        raise ValueError('timestep must be a nonnegative integer')

    def callback(x0, times):
        import torch

        if x0.ndim != 4 or x0.shape[1] != 1 or times.shape != (x0.shape[0],):
            raise ValueError('guidance requires one raster channel and one timestep per sample')
        if not torch.all(times == times[0]):
            raise ValueError('guidance requires a common batch timestep')
        if int(times[0].item()) != timestep:
            return x0
        output = x0.detach().clone()
        changed = False
        for index in range(x0.shape[0]):
            mask = (x0[index, 0] > 0).to(dtype=x0.dtype)
            boundary = _periodic_boundary(mask)
            if not boundary.any():
                continue
            with torch.enable_grad():
                variable = mask.unsqueeze(0).detach().requires_grad_(True)
                edges = operator.evaluate(variable)[0]
                width = band_width_score(edges[0], relative=relative)
                gradient = torch.autograd.grad(width, variable)[0][0]
            if not torch.isfinite(gradient).all() or not torch.isfinite(width):
                raise ValueError('nonfinite proxy width or gradient')
            gain = gradient * (1 - 2 * mask)
            eligible = torch.nonzero((boundary & (gain > 0)).flatten(), as_tuple=False).flatten()
            if eligible.numel() == 0:
                continue
            order = torch.argsort(gain.flatten()[eligible], descending=True, stable=True)
            selected = eligible[order[:max_pixels]]
            candidate = mask.clone().flatten()
            candidate[selected] = 1 - candidate[selected]
            candidate = candidate.reshape_as(mask)
            with torch.no_grad():
                proposed = operator.evaluate(candidate.unsqueeze(0))[0][0]
                proposed_width = band_width_score(proposed, relative=relative)
            if not torch.isfinite(proposed_width):
                raise ValueError('nonfinite proposed proxy width')
            if proposed_width <= width.detach():
                continue
            flattened = output[index, 0].flatten()
            flattened[selected] = candidate.flatten()[selected] * 2 - 1
            changed = True
        return output if changed else x0

    return callback


def make_boundary_center_guidance(operator, *, target_frequency: float,
                                  max_pixels: int, timestep: int = 0):
    """Move proxy center towards the target if the proxy margin also improves."""
    if not math.isfinite(target_frequency):
        raise ValueError('target_frequency must be finite')
    if isinstance(max_pixels, bool) or not isinstance(max_pixels, int) or max_pixels < 1:
        raise ValueError('max_pixels must be a positive integer')
    if isinstance(timestep, bool) or not isinstance(timestep, int) or timestep < 0:
        raise ValueError('timestep must be a nonnegative integer')

    def callback(x0, times):
        import torch

        if x0.ndim != 4 or x0.shape[1] != 1 or times.shape != (x0.shape[0],):
            raise ValueError('guidance requires one raster channel and one timestep per sample')
        if not torch.all(times == times[0]):
            raise ValueError('guidance requires a common batch timestep')
        if int(times[0].item()) != timestep:
            return x0
        output = x0.detach().clone()
        changed = False
        for index in range(x0.shape[0]):
            mask = (x0[index, 0] > 0).to(dtype=x0.dtype)
            boundary = _periodic_boundary(mask)
            if not boundary.any():
                continue
            with torch.enable_grad():
                variable = mask.unsqueeze(0).detach().requires_grad_(True)
                edges = operator.evaluate(variable)[0][0]
                center = edges.mean()
                gradient = torch.autograd.grad(center, variable)[0][0]
            if not torch.isfinite(gradient).all() or not torch.isfinite(edges).all():
                raise ValueError('nonfinite proxy edges or gradient')
            direction = torch.sign(target_frequency - center.detach())
            gain = direction * gradient * (1 - 2 * mask)
            eligible = torch.nonzero((boundary & (gain > 0)).flatten(), as_tuple=False).flatten()
            if eligible.numel() == 0:
                continue
            order = torch.argsort(gain.flatten()[eligible], descending=True, stable=True)
            selected = eligible[order[:max_pixels]]
            candidate = mask.clone().flatten()
            candidate[selected] = 1 - candidate[selected]
            candidate = candidate.reshape_as(mask)
            with torch.no_grad():
                proposed = operator.evaluate(candidate.unsqueeze(0))[0][0]
            if not torch.isfinite(proposed).all():
                raise ValueError('nonfinite proposed proxy edges')
            margin = torch.minimum(target_frequency - edges[0], edges[1] - target_frequency)
            new_margin = torch.minimum(target_frequency - proposed[0], proposed[1] - target_frequency)
            if (abs(proposed.mean() - target_frequency) >= abs(center.detach() - target_frequency)
                    or new_margin <= margin.detach()):
                continue
            flattened = output[index, 0].flatten()
            flattened[selected] = candidate.flatten()[selected] * 2 - 1
            changed = True
        return output if changed else x0

    return callback


def make_boundary_target_margin_guidance(operator, *, target_frequency: float,
                                         max_pixels: int, timestep: int = 0,
                                         adaptive: bool = False):
    """Improve hard proxy margin using bounded boundary flips and step backoff.

    Each proposed binary mask is evaluated again; the first strictly improving
    margin is accepted. In adaptive mode a closed gap uses the original
    single width proposal instead. Once open, the gap must stay open.
    One callback invocation consumes one step, including a rejected proposal.
    """
    if not math.isfinite(target_frequency):
        raise ValueError('target_frequency must be finite')
    if isinstance(max_pixels, bool) or not isinstance(max_pixels, int) or max_pixels < 1:
        raise ValueError('max_pixels must be a positive integer')
    if isinstance(timestep, bool) or not isinstance(timestep, int) or timestep < 0:
        raise ValueError('timestep must be a nonnegative integer')

    def callback(x0, times):
        import torch

        if x0.ndim != 4 or x0.shape[1] != 1 or times.shape != (x0.shape[0],):
            raise ValueError('guidance requires one raster channel and one timestep per sample')
        if not torch.all(times == times[0]):
            raise ValueError('guidance requires a common batch timestep')
        if int(times[0].item()) != timestep:
            return x0
        output = x0.detach().clone()
        changed = False
        for index in range(x0.shape[0]):
            mask = (x0[index, 0] > 0).to(dtype=x0.dtype)
            boundary = _periodic_boundary(mask)
            if not boundary.any():
                continue
            with torch.enable_grad():
                variable = mask.unsqueeze(0).detach().requires_grad_(True)
                edges = operator.evaluate(variable)[0][0]
                margin = torch.minimum(target_frequency - edges[0], edges[1] - target_frequency)
                width = edges[1] - edges[0]
                opening = adaptive and bool(width.detach() <= 0)
                gradient = torch.autograd.grad(width if opening else margin, variable)[0][0]
            if not torch.isfinite(gradient).all() or not torch.isfinite(edges).all():
                raise ValueError('nonfinite proxy edges or gradient')
            gain = gradient * (1 - 2 * mask)
            eligible = torch.nonzero((boundary & (gain > 0)).flatten(), as_tuple=False).flatten()
            if eligible.numel() == 0:
                continue
            order = torch.argsort(gain.flatten()[eligible], descending=True, stable=True)
            ranked = eligible[order]
            count = min(max_pixels, ranked.numel())
            while count:
                selected = ranked[:count]
                candidate = mask.clone().flatten()
                candidate[selected] = 1 - candidate[selected]
                candidate = candidate.reshape_as(mask)
                with torch.no_grad():
                    proposed = operator.evaluate(candidate.unsqueeze(0))[0][0]
                    proposed_margin = torch.minimum(target_frequency - proposed[0],
                                                    proposed[1] - target_frequency)
                if not torch.isfinite(proposed).all():
                    raise ValueError('nonfinite proposed proxy edges')
                new_width = proposed[1] - proposed[0]
                if opening:
                    accept = new_width > width.detach()
                else:
                    accept = proposed_margin > margin.detach() and (not adaptive or new_width > 0)
                if accept:
                    output[index, 0] = torch.where(candidate != mask, candidate * 2 - 1,
                                                   output[index, 0])
                    changed = True
                    break
                if opening:
                    break
                count //= 2
        return output if changed else x0

    return callback
