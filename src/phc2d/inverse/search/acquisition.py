"""Acquire candidates from frozen classifier probabilities or band-edge ensembles."""

from __future__ import annotations

import numpy as np


def select_by_probability(probabilities, available, *, strategy, batch_size, rng):
    """Select without access to labels; retain random exploration for target."""
    probabilities = np.asarray(probabilities)
    available = np.asarray(available, dtype=np.int64)
    if probabilities.ndim != 2 or len(available) < batch_size or batch_size < 1:
        raise ValueError('invalid acquisition inputs')
    if strategy == 'random':
        return rng.choice(available, size=batch_size, replace=False)
    mean, uncertainty = probabilities.mean(axis=0), probabilities.std(axis=0)
    if strategy == 'uncertainty':
        return available[np.argsort(-uncertainty[available], kind='stable')[:batch_size]]
    if strategy != 'target' or batch_size % 4:
        raise ValueError('invalid target acquisition batch')
    promising = available[np.argsort(-mean[available], kind='stable')[:batch_size // 2]]
    rest = available[~np.isin(available, promising)]
    uncertain = rest[np.argsort(-uncertainty[rest], kind='stable')[:batch_size // 4]]
    rest = rest[~np.isin(rest, uncertain)]
    return np.concatenate((promising, uncertain, rng.choice(rest, size=batch_size // 4, replace=False)))


def select_by_edge(predictions, available, *, strategy, batch_size, rng, targets):
    """Choose candidates using predictions and RNG, never hidden labels."""
    predictions = np.asarray(predictions)
    available = np.asarray(available, dtype=np.int64)
    if predictions.ndim != 4 or predictions.shape[-1] != 2 or len(available) < batch_size:
        raise ValueError("invalid ensemble predictions or candidate pool")
    if strategy == "random":
        return rng.choice(available, size=batch_size, replace=False)
    margins = np.stack([np.minimum(frequency - predictions[:, :, band - 1, 0],
                                   predictions[:, :, band - 1, 1] - frequency)
                        for band, frequency in targets], axis=-1)
    mean = margins.mean(axis=0).max(axis=-1)
    uncertainty = margins.std(axis=0).max(axis=-1)
    if strategy == "uncertainty":
        return available[np.argsort(-uncertainty[available], kind="stable")[:batch_size]]
    if strategy != "target" or batch_size % 4:
        raise ValueError("target strategy requires a batch size divisible by four")
    promising = available[np.argsort(-mean[available], kind="stable")[:batch_size // 2]]
    remaining = available[~np.isin(available, promising)]
    uncertain = remaining[np.argsort(-uncertainty[remaining], kind="stable")[:batch_size // 4]]
    remaining = remaining[~np.isin(remaining, uncertain)]
    exploration = rng.choice(remaining, size=batch_size // 4, replace=False)
    return np.concatenate([promising, uncertain, exploration])
