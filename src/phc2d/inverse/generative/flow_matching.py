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
    initial_state: Any | None = None,
    guidance_callback: Any | None = None,
    clean_guidance_callback: Any | None = None,
) -> Any:
    """Integrate a learned velocity field from Gaussian noise to a clean state.

    Supply a saved initial noise tensor instead of a seed for paired replays.
    When ``clean_guidance_callback`` is provided, constructs the terminal clean
    projection ``x1_hat = clamp(x_t + (1 - t) * v_theta, -1, 1)`` at each ODE
    step, applies the clean-state guidance callback with remaining integer step
    ``steps - 1 - index``, and converts the guided clean estimate back into an
    updated velocity ``v' = (x1_guided - x_t) / max(1 - t, 1e-3)``.
    """

    import torch

    if len(shape) < 2 or int(steps) < 1:
        raise ValueError("shape must include batch and state dimensions and steps must be positive")
    if guidance_callback is not None and clean_guidance_callback is not None:
        raise ValueError("provide at most one of guidance_callback or clean_guidance_callback")
    batch = int(shape[0])
    if int(condition.shape[0]) != batch:
        raise ValueError("condition batch must match the requested sample batch")
    if initial_state is None:
        generator = torch.Generator(device=str(device))
        if seed is not None:
            generator.manual_seed(int(seed))
        state = torch.randn(shape, generator=generator, device=device, dtype=condition.dtype)
    else:
        if seed is not None:
            raise ValueError("Choose either a seed or an initial state")
        if tuple(initial_state.shape) != tuple(shape) or initial_state.dtype != condition.dtype:
            raise ValueError("Initial state must match requested shape and condition dtype")
        state = initial_state.to(device=device, copy=True)
    dt = 1.0 / float(steps)
    for index in range(int(steps)):
        time = torch.full((batch,), index / float(steps), device=device, dtype=condition.dtype)
        velocity = model(state, time, condition)
        if velocity.shape != state.shape:
            raise ValueError("Flow Matching model must preserve the state shape")
        if clean_guidance_callback is not None:
            rem = max(1.0 - (index / float(steps)), 1.0e-3)
            clean_estimate = torch.clamp(state + rem * velocity, -1.0, 1.0)
            step_idx = torch.full((batch,), int(steps) - 1 - index, device=device, dtype=torch.long)
            guided_clean = clean_guidance_callback(clean_estimate, step_idx)
            if guided_clean.shape != clean_estimate.shape:
                raise ValueError("clean_guidance_callback must preserve the clean-state shape")
            if guided_clean is not clean_estimate:
                velocity = (torch.clamp(guided_clean, -1.0, 1.0) - state) / rem
        state = state + dt * velocity
        if guidance_callback is not None:
            state = guidance_callback(state, time)
            if state.shape != shape:
                raise ValueError("guidance callback must preserve the state shape")
    return state


__all__ = ["euler_sample", "flow_matching_loss", "linear_probability_path"]
