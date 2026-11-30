"""Compute paired bootstrap intervals, ranks and multiplicity-adjusted tests."""

from __future__ import annotations

import math
from typing import Mapping, Sequence

import numpy as np


def _percentile(values: Sequence[float], q: float) -> float:
    return float(np.percentile(np.asarray(values, dtype=np.float64), q))


def _bootstrap_ci(values: Sequence[float], *, seed: int = 0, iterations: int = 10_000) -> tuple[float, float]:
    arr = np.asarray(values, dtype=np.float64)
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(arr), size=(iterations, len(arr)))
    means = np.mean(arr[draws], axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def _sign_test_paired(left: Sequence[float], right: Sequence[float]) -> float:
    delta = np.asarray(left) - np.asarray(right)
    positive = int(np.sum(delta > 0))
    negative = int(np.sum(delta < 0))
    n = positive + negative
    if n == 0:
        return 1.0
    tail = min(positive, negative)
    probability = sum(math.comb(n, k) for k in range(tail + 1)) / float(2**n)
    return min(1.0, 2.0 * probability)


def _holm_adjust(p_values: Mapping[str, float]) -> dict[str, float]:
    ordered = sorted(p_values.items(), key=lambda item: item[1])
    adjusted: dict[str, float] = {}
    running = 0.0
    total = len(ordered)
    for position, (name, value) in enumerate(ordered):
        running = max(running, min(1.0, (total - position) * float(value)))
        adjusted[name] = running
    return adjusted


def _spearman_permutation(left: Sequence[int], right: Sequence[int]) -> float:
    if len(left) != len(right) or set(left) != set(right):
        raise ValueError("rank permutations must contain the same candidate indices")
    n = len(left)
    if n < 2:
        return 1.0
    left_rank = {int(value): index for index, value in enumerate(left)}
    right_rank = {int(value): index for index, value in enumerate(right)}
    sum_squared = sum((left_rank[value] - right_rank[value]) ** 2 for value in left_rank)
    return float(1.0 - 6.0 * sum_squared / (n * (n * n - 1)))


def _mean_ci(values: Sequence[float], *, seed: int, iterations: int) -> tuple[float, float]:
    if not values:
        return float("nan"), float("nan")
    array = np.asarray(values, dtype=np.float64)
    if array.size == 1:
        value = float(array[0])
        return value, value
    rng = np.random.default_rng(int(seed))
    samples = rng.choice(array, size=(int(iterations), int(array.size)), replace=True).mean(axis=1)
    return float(np.quantile(samples, 0.025)), float(np.quantile(samples, 0.975))
