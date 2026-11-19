"""Small Flow Matching utilities for the parametric inverse-design branch."""

from __future__ import annotations

from typing import Any


def linear_probability_path(noise: Any, clean: Any, time: Any) -> tuple[Any, Any]:
    """Return a linear interpolation and its constant target velocity."""

    if noise.shape != clean.shape:
        raise ValueError("noise and clean states must have the same shape")
    if time.ndim != 1 or time.shape[0] != noise.shape[0]:
        raise ValueError("time must have one value per batch item")
    shape = (time.shape[0],) + (1,) * (noise.ndim - 1)
    t = time.reshape(shape).to(dtype=clean.dtype, device=clean.device)
    state = (1.0 - t) * noise + t * clean
    velocity = clean - noise
    return state, velocity


def flow_matching_loss(predicted_velocity: Any, target_velocity: Any, *, reduction: str = "mean") -> Any:
    """Compute the vector-field regression loss."""

    import torch.nn.functional as functional

    if predicted_velocity.shape != target_velocity.shape:
        raise ValueError("predicted and target velocities must have the same shape")
    return functional.mse_loss(predicted_velocity, target_velocity, reduction=reduction)


def euler_sample(
    model: Any,
    *,
    shape: tuple[int, ...],
    condition: Any,
    steps: int,
    device: Any,
    seed: int | None = None,
    guidance_callback: Any | None = None,
) -> Any:
    """Integrate a learned velocity field from Gaussian noise to a clean state."""

    import torch

    if len(shape) < 2 or int(steps) < 1:
        raise ValueError("shape must include batch and state dimensions and steps must be positive")
    batch = int(shape[0])
    if int(condition.shape[0]) != batch:
        raise ValueError("condition batch must match the requested sample batch")
    generator = torch.Generator(device=str(device))
    if seed is not None:
        generator.manual_seed(int(seed))
    state = torch.randn(shape, generator=generator, device=device, dtype=condition.dtype)
    dt = 1.0 / float(steps)
    for index in range(int(steps)):
        time = torch.full((batch,), index / float(steps), device=device, dtype=condition.dtype)
        velocity = model(state, time, condition)
        if velocity.shape != state.shape:
            raise ValueError("Flow Matching model must preserve the state shape")
        state = state + dt * velocity
        if guidance_callback is not None:
            state = guidance_callback(state, time)
            if state.shape != shape:
                raise ValueError("guidance callback must preserve the state shape")
    return state


__all__ = ["euler_sample", "flow_matching_loss", "linear_probability_path"]
