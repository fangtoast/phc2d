"""Box-constrained gradient and black-box searches for a scalar objective.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import math
from typing import Any


def optimize_adam(objective: Any, initial: Any, *, lower: Any, upper: Any,
                  learning_rate: float, steps: int) -> list[dict[str, Any]]:
    """Maximize a scalar objective inside a box and return the full trajectory.

    The callback owns geometry, predictor and objective construction. Every
    record is a pre-update evaluation; the final projected point is included.
    """
    import torch

    if not math.isfinite(learning_rate) or learning_rate <= 0 or isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
        raise ValueError('invalid optimization settings')
    x = torch.as_tensor(initial).detach().clone()
    if not x.is_floating_point() or x.ndim != 1 or not torch.isfinite(x).all():
        raise ValueError('initial parameters must be a finite floating vector')
    lo = torch.as_tensor(lower, dtype=x.dtype, device=x.device)
    hi = torch.as_tensor(upper, dtype=x.dtype, device=x.device)
    if lo.shape != x.shape or hi.shape != x.shape or not torch.isfinite(lo).all() or not torch.isfinite(hi).all() or (lo > hi).any() or (x < lo).any() or (x > hi).any():
        raise ValueError('invalid box bounds or initial point')
    x.requires_grad_(True)
    optimizer = torch.optim.Adam([x], lr=learning_rate)
    history = []
    for step in range(steps + 1):
        optimizer.zero_grad()
        value = objective(x)
        if value.ndim != 0 or not torch.isfinite(value):
            raise ValueError('objective must be a finite scalar')
        grad, = torch.autograd.grad(value, x)
        if not torch.isfinite(grad).all():
            raise ValueError('objective gradient must be finite')
        history.append({'step': step, 'parameters': x.detach().cpu().tolist(),
                        'objective': float(value.detach().cpu()),
                        'gradient': grad.detach().cpu().tolist()})
        if step < steps:
            x.grad = -grad
            optimizer.step()
            with torch.no_grad():
                x.clamp_(min=lo, max=hi)
    return history


def optimize_black_box(objective: Any, initial: Any, *, lower: Any, upper: Any,
                       evaluations: int, seed: int, method: str) -> list[dict[str, Any]]:
    """Run a reproducible random or differential-evolution soft-objective search."""
    import numpy as np
    import torch

    x = torch.as_tensor(initial).detach()
    lo = np.asarray(lower, dtype=float)
    hi = np.asarray(upper, dtype=float)
    if (x.ndim != 1 or not x.is_floating_point() or lo.shape != tuple(x.shape)
            or hi.shape != lo.shape or not np.isfinite(lo).all() or not np.isfinite(hi).all()
            or np.any(lo >= hi) or not torch.isfinite(x).all()
            or np.any(x.cpu().numpy() < lo) or np.any(x.cpu().numpy() > hi)):
        raise ValueError('invalid initial point or bounds')
    if isinstance(evaluations, bool) or not isinstance(evaluations, int) or evaluations < 1:
        raise ValueError('positive evaluation budget required')
    if method not in ('random', 'de') or (method == 'de' and evaluations < 5):
        raise ValueError('invalid method or DE budget')
    rng = np.random.default_rng(seed)
    history = []

    def evaluate(vector: Any) -> float:
        if len(history) >= evaluations:
            raise RuntimeError('evaluation budget exhausted')
        vector = np.asarray(vector, dtype=float)
        with torch.no_grad():
            value = objective(torch.as_tensor(vector, dtype=x.dtype, device=x.device))
        if value.ndim != 0 or not torch.isfinite(value):
            raise ValueError('objective must be a finite scalar')
        score = float(value.detach().cpu())
        history.append({'step': len(history), 'parameters': vector.tolist(), 'objective': score})
        return score

    if method == 'random':
        evaluate(x.cpu().numpy())
        for _ in range(evaluations - 1):
            evaluate(rng.uniform(lo, hi))
    else:
        population_size = min(5, evaluations)
        population = rng.uniform(lo, hi, size=(population_size, len(lo)))
        population[0] = x.cpu().numpy()
        scores = np.array([evaluate(v) for v in population])
        while len(history) < evaluations:
            for i in range(population_size):
                if len(history) == evaluations:
                    break
                pool = np.delete(np.arange(population_size), i)
                a, b, c = rng.choice(pool, size=3, replace=False)
                mutant = np.clip(population[a] + 0.8 * (population[b] - population[c]), lo, hi)
                mask = rng.random(len(lo)) < 0.7
                mask[rng.integers(len(lo))] = True
                trial = np.where(mask, mutant, population[i])
                score = evaluate(trial)
                if score > scores[i]:
                    population[i], scores[i] = trial, score
    return history
