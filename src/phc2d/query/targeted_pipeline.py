"""Targeted candidate selection and matched physical-review execution."""
from __future__ import annotations

import time

from phc2d.query.targeted_search import nominate_targeted, review_targeted


class CountingPredictor:
    """Track frequency points and derivative calls separately for one model."""

    def __init__(self, predict, gradient, *, gradient_frequency_points=1, batch_gradient=None):
        self.predict, self.derivative = predict, gradient
        self.batch_derivative = batch_gradient
        self.gradient_frequency_points = gradient_frequency_points
        self.frequency_points = 0
        self.gradient_calls = 0
        self.gradient_batches = 0

    def frequencies(self, points):
        self.frequency_points += len(points)
        return self.predict(points)

    def gradient(self, point, band):
        self.gradient_calls += 1
        self.gradient_batches += 1
        return self.derivative(point, band)

    def gradients(self, points, bands):
        if self.batch_derivative is None:
            raise ValueError('batched gradients are not configured')
        self.gradient_calls += len(points)
        self.gradient_batches += 1
        return self.batch_derivative(points, bands)

    def snapshot(self):
        return {'frequency_points': self.frequency_points, 'gradient_calls': self.gradient_calls,
                'gradient_batches': self.gradient_batches,
                'gradient_internal_frequency_points': self.gradient_calls*self.gradient_frequency_points}


def evaluate_case(predict, physical_predict, coarse_k, lower_band, *, review_budget,
                  value_and_gradient=None, synchronize=lambda: None):
    """Return model-only and physical-review results without reading MPB truth.

    The caller includes per-structure encoding and transfers in a surrounding
    wall-clock measurement. Here explicit synchronization measures the two
    computational stages and retains actual query counts.
    """
    synchronize()
    started = time.perf_counter()
    nomination = nominate_targeted(predict, coarse_k, lower_band, review_budget=review_budget,
                                   value_and_gradient=value_and_gradient)
    synchronize()
    nominated = time.perf_counter()
    physical = review_targeted(physical_predict, nomination, lower_band)
    synchronize()
    finished = time.perf_counter()
    return {'nomination': nomination, 'physical_review': physical,
            'timing_seconds': {'nomination': nominated-started, 'physical_review': finished-nominated}}
