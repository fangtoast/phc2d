"""Encoding of optional bandgap conditions for two-stage diffusion.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import math
import numpy as np
from phc2d.data.target_specs import InverseTargetSpec
from phc2d.data.multiband_targets import sampled_edge_bounds


def encode_bandgap_target(target: InverseTargetSpec | None, *, num_bands: int,
                          frequency_scale: float = 1.0, gap_scale: float = 1.0) -> np.ndarray:
    """Encode band pair, optional continuous values and explicit presence flags."""
    if num_bands < 2 or frequency_scale <= 0 or gap_scale <= 0:
        raise ValueError('invalid band count or scale')
    result = np.zeros(num_bands - 1 + 4, dtype=np.float32)
    if target is None:
        return result
    lower, upper = target.band_indices
    if upper != lower + 1 or lower < 1 or upper > num_bands:
        raise ValueError('target must name an available adjacent band pair')
    result[lower - 1] = 1.0
    for offset, value, scale in ((0, target.target_frequency, frequency_scale),
                                 (2, target.target_gap, gap_scale)):
        if value is not None:
            if not math.isfinite(value) or value < 0:
                raise ValueError('condition values must be finite and non-negative')
            result[num_bands - 1 + offset] = value / scale
            result[num_bands + offset] = 1.0
    return result


def positive_gap_records(bands: np.ndarray, *, min_width: float = 0.0) -> list[dict]:
    """Extract every sampled-BZ adjacent positive gap from frequency-sorted bands."""
    values = np.asarray(bands)
    if values.ndim != 3 or values.shape[1] == 0 or values.shape[2] < 2:
        raise ValueError('bands must have shape [samples,k,bands]')
    if not np.isfinite(values).all() or np.any(np.diff(values, axis=-1) < -1e-6):
        raise ValueError('bands must be finite and frequency sorted')
    if not math.isfinite(min_width) or min_width < 0:
        raise ValueError('min_width must be finite and non-negative')
    lower = values[:, :, :-1].max(axis=1)
    upper = values[:, :, 1:].min(axis=1)
    samples, pairs = np.nonzero((upper > lower) & ((upper - lower) >= min_width))
    return [{'sample_index': int(i), 'lower_band': int(j + 1),
             'lower_edge': float(lower[i, j]), 'upper_edge': float(upper[i, j])}
            for i, j in zip(samples, pairs)]


def encode_bandgap_targets(targets, *, num_bands: int, frequency_scale: float = 1.0,
                           gap_scale: float = 1.0) -> np.ndarray:
    """Build a batch containing unconditional and adjacent-band conditions."""
    encode_bandgap_target(None, num_bands=num_bands, frequency_scale=frequency_scale, gap_scale=gap_scale)
    encoded = [encode_bandgap_target(item, num_bands=num_bands,
                                    frequency_scale=frequency_scale, gap_scale=gap_scale)
               for item in targets]
    if not encoded:
        return np.empty((0, num_bands + 3), dtype=np.float32)
    return np.stack(encoded)


def sample_multiband_conditions(bands: np.ndarray, sample_indices: np.ndarray, *,
                                count: int, rng: np.random.Generator,
                                min_width: float = 0.0,
                                frequency_margin: float = 0.1) -> tuple[np.ndarray, np.ndarray]:
    """Sample supported band pairs uniformly and frequencies within their sampled gaps.

    Indices refer to the supplied complete band array.  The caller provides the
    split membership; samples outside that membership cannot be returned.  The
    result reflects sampled k points and is not a converged physical certificate.
    """
    values = np.asarray(bands)
    indices = np.asarray(sample_indices, dtype=np.int64)
    if values.ndim != 3 or values.shape[1] == 0 or values.shape[2] < 2:
        raise ValueError('bands must have shape [samples,k,bands]')
    if indices.ndim != 1 or np.any(indices < 0) or np.any(indices >= len(values)):
        raise ValueError('sample indices must identify samples in bands')
    if count < 0 or not 0 <= frequency_margin < 0.5:
        raise ValueError('invalid count or frequency margin')
    records = positive_gap_records(values[indices], min_width=min_width)
    by_pair: dict[int, list[dict]] = {}
    for record in records:
        by_pair.setdefault(record['lower_band'], []).append(record)
    if not by_pair and count:
        raise ValueError('no positive gaps in the specified split')
    pairs = np.asarray(sorted(by_pair), dtype=np.int64)
    selected = np.empty(count, dtype=np.int64)
    conditions = np.zeros((count, values.shape[2] + 3), dtype=np.float32)
    for i in range(count):
        pair = int(rng.choice(pairs))
        choices = by_pair[pair]
        record = choices[int(rng.integers(len(choices)))]
        lower, upper = record['lower_edge'], record['upper_edge']
        frequency = rng.uniform(lower + frequency_margin * (upper - lower),
                                upper - frequency_margin * (upper - lower))
        target = InverseTargetSpec(target_id='sampled', objective_type='target_frequency_gap',
                                   band_indices=(pair, pair + 1), target_frequency=frequency)
        selected[i] = indices[record['sample_index']]
        conditions[i] = encode_bandgap_target(target, num_bands=values.shape[2])
    return selected, conditions


class BalancedGapPool:
    """Cache split-local gaps and balance band pairs then frequency bins."""

    def __init__(self, bands: np.ndarray, sample_indices: np.ndarray, *, min_width: float = 0.0,
                 frequency_bins: int = 5, groups: np.ndarray | None = None,
                 edge_bounds: tuple[np.ndarray, np.ndarray] | None = None):
        values = np.asarray(bands)
        indices = np.asarray(sample_indices, dtype=np.int64)
        if indices.ndim != 1 or np.any(indices < 0) or np.any(indices >= len(values)):
            raise ValueError("sample indices must identify samples in bands")
        if frequency_bins < 1:
            raise ValueError("frequency_bins must be positive")
        self.num_bands = values.shape[-1]
        self.indices = indices
        self._target_cache: dict[tuple, list[np.ndarray]] = {}
        self.groups = np.arange(len(values)).astype(str) if groups is None else np.asarray(groups).astype(str)
        if self.groups.shape != (len(values),):
            raise ValueError("groups must contain one label per sample")
        if edge_bounds is None:
            records = positive_gap_records(values[indices], min_width=min_width)
            self.lower = values[:, :, :-1].max(axis=1)
            self.upper = values[:, :, 1:].min(axis=1)
        else:
            lower, upper = sampled_edge_bounds(values, edge_bounds)
            self.lower, self.upper = lower, upper
            selected_lower, selected_upper = lower[indices], upper[indices]
            samples, pairs = np.nonzero((selected_upper > selected_lower)
                                        & ((selected_upper - selected_lower) >= min_width))
            records = [{"sample_index": int(i), "lower_band": int(j + 1),
                        "lower_edge": float(selected_lower[i, j]), "upper_edge": float(selected_upper[i, j])}
                       for i, j in zip(samples, pairs)]
        pairs: dict[int, list[tuple[int, float, float]]] = {}
        for row in records:
            pairs.setdefault(row["lower_band"], []).append(
                (int(indices[row["sample_index"]]), row["lower_edge"], row["upper_edge"]))
        self.bins: dict[int, list[np.ndarray]] = {}
        for pair, items in pairs.items():
            array = np.asarray(items)
            centers = (array[:, 1] + array[:, 2]) / 2
            edges = np.linspace(centers.min(), centers.max(), frequency_bins + 1)
            labels = np.searchsorted(edges[1:-1], centers, side="right")
            self.bins[pair] = [array[labels == i] for i in range(frequency_bins)
                               if np.any(labels == i)]

    def sample(self, count: int, rng: np.random.Generator, *,
               frequency_margin: float = .1) -> tuple[np.ndarray, np.ndarray]:
        if count < 0 or not 0 <= frequency_margin < .5:
            raise ValueError("invalid count or frequency margin")
        if count and not self.bins:
            raise ValueError("no positive gaps in the specified split")
        pairs = sorted(self.bins)
        indices = np.empty(count, dtype=np.int64)
        conditions = np.zeros((count, self.num_bands + 3), dtype=np.float32)
        for i in range(count):
            pair = int(rng.choice(pairs))
            bins = self.bins[pair]
            group = bins[int(rng.integers(len(bins)))]
            group_names = self.groups[group[:, 0].astype(np.int64)]
            chosen_group = rng.choice(np.unique(group_names))
            choices = group[group_names == chosen_group]
            sample, lower, upper = choices[int(rng.integers(len(choices)))]
            frequency = rng.uniform(lower + frequency_margin * (upper - lower),
                                    upper - frequency_margin * (upper - lower))
            indices[i] = int(sample)
            conditions[i, pair - 1] = 1.
            conditions[i, self.num_bands - 1] = frequency
            conditions[i, self.num_bands] = 1.
        return indices, conditions

    def sample_targets(self, count: int, rng: np.random.Generator,
                       targets: list[float], *, margin: float) -> tuple[np.ndarray, np.ndarray]:
        """Sample frozen targets evenly, then seed groups, within this split."""
        if len(targets) != self.num_bands - 1 or count < 0 or margin < 0:
            raise ValueError("invalid target sampling request")
        key = (*targets, margin)
        if key not in self._target_cache:
            choices = []
            for pair, frequency in enumerate(targets):
                ids = self.indices[(self.lower[self.indices, pair] + margin < frequency)
                                   & (self.upper[self.indices, pair] - margin > frequency)]
                if not len(ids):
                    raise ValueError("target has no positive samples in this split")
                choices.append(ids)
            self._target_cache[key] = choices
        choices = self._target_cache[key]
        indices = np.empty(count, dtype=np.int64)
        conditions = np.zeros((count, self.num_bands + 3), dtype=np.float32)
        for i in range(count):
            pair = int(rng.integers(len(targets)))
            ids = choices[pair]
            names = self.groups[ids]
            chosen_group = rng.choice(np.unique(names))
            indices[i] = rng.choice(ids[names == chosen_group])
            conditions[i, pair] = 1.
            conditions[i, self.num_bands - 1] = targets[pair]
            conditions[i, self.num_bands] = 1.
        return indices, conditions

    def sample_targets_for_pairs(self, count: int, rng: np.random.Generator,
                                 targets: list[float], pairs: list[int], *,
                                 margin: float) -> tuple[np.ndarray, np.ndarray]:
        """Sample frozen target conditions from a selected subset of band pairs."""
        if not pairs or any(pair < 1 or pair > len(targets) for pair in pairs):
            raise ValueError("pairs must be valid one-based target indices")
        indices = np.empty(count, dtype=np.int64)
        conditions = np.zeros((count, self.num_bands + 3), dtype=np.float32)
        for i in range(count):
            pair = int(rng.choice(pairs))
            frequency = float(targets[pair - 1])
            ids = self.indices[(self.lower[self.indices, pair - 1] + margin < frequency)
                               & (self.upper[self.indices, pair - 1] - margin > frequency)]
            if not len(ids):
                raise ValueError(f"target has no positive samples for pair {pair}")
            names = self.groups[ids]
            chosen_group = rng.choice(np.unique(names))
            indices[i] = rng.choice(ids[names == chosen_group])
            conditions[i, pair - 1] = 1.
            conditions[i, self.num_bands - 1] = frequency
            conditions[i, self.num_bands] = 1.
        return indices, conditions
