"""Draw continuous training conditions inside individually certified band gaps."""
from __future__ import annotations

import math

import numpy as np

from phc2d.data.gap_certified_intervals import certified_interval


def sample(records: list[dict], *, split: str, count: int, seed: int,
           margin_fraction: float = .1,
           excluded_intervals: dict[int, list[tuple[float, float]]] | None = None) -> list[dict]:
    """Balance verified pairs and lineage groups; do not create structural identities.

    Edge uncertainty is removed before the optional fractional interior margin.
    The caller explicitly chooses the split and is responsible for keeping a
    development split out of formal validation or training claims.
    """
    if count < 0 or not split or not 0 <= margin_fraction < .5:
        raise ValueError('invalid sampling request')
    exclusions = excluded_intervals or {}
    for band, intervals in exclusions.items():
        if band < 1 or any(not math.isfinite(a) or not math.isfinite(b) or a >= b for a, b in intervals):
            raise ValueError('invalid excluded frequency interval')
    pairs: dict[int, dict[str, list[tuple[int, list[tuple[float, float]]]]]] = {}
    for index, row in enumerate(records):
        if row['split'] != split:
            continue
        group, valid = row['group'], row['valid_pairs']
        if (not group or not valid or row['lower_band'] not in valid or len(valid) != len(set(valid))
                or any(not isinstance(band, int) or band < 1 for band in valid)):
            raise ValueError('invalid verified interval or lineage')
        for band in valid:
            lower, upper, uncertainty = certified_interval(row, band)
            if lower + uncertainty >= upper - uncertainty:
                raise ValueError('invalid verified interval or lineage')
            low, high = lower + uncertainty, upper - uncertainty
            width = high - low
            segments = [(low + margin_fraction * width, high - margin_fraction * width)]
            for left, right in sorted(exclusions.get(band, [])):
                segments = [(a, min(b, left)) for a, b in segments if a < min(b, left)] + [
                    (max(a, right), b) for a, b in segments if max(a, right) < b]
            if segments:
                pairs.setdefault(band, {}).setdefault(group, []).append((index, segments))
    if not pairs and count:
        raise ValueError('split contains no verified intervals')
    rng = np.random.default_rng(seed)
    output = []
    bands = sorted(pairs)
    for _ in range(count):
        band = int(rng.choice(bands))
        group = str(rng.choice(sorted(pairs[band])))
        choices = pairs[band][group]
        index, segments = choices[int(rng.integers(len(choices)))]
        widths = np.asarray([high - low for low, high in segments])
        low, high = segments[int(rng.choice(len(segments), p=widths / widths.sum()))]
        output.append({'record_index': index, 'mask_key': records[index]['mask_key'],
                       'group': group, 'lower_band': band,
                       'target_frequency': float(rng.uniform(np.nextafter(low, high), high))})
    return output
