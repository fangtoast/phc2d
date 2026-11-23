"""Read a band's certified interval without confusing it with another band.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import math


def certified_interval(record: dict, lower_band: int) -> tuple[float, float, float]:
    """Return lower edge, upper edge, and error for an explicitly certified pair."""
    if lower_band not in record['valid_pairs']:
        raise ValueError('band is not certified for this structure')
    labels = record.get('pair_labels', {})
    label = labels.get(str(lower_band))
    if label is None:
        primary = record.get('lower_band')
        if primary is not None and primary != lower_band:
            raise ValueError('missing interval for certified secondary band')
        if primary is None and record['valid_pairs'] != [lower_band]:
            raise ValueError('ambiguous legacy interval')
        label = record
    try:
        lower, upper, uncertainty = (float(label[key]) for key in ('lower', 'upper', 'uncertainty'))
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError('invalid certified interval') from exc
    if not all(math.isfinite(x) for x in (lower, upper, uncertainty)) or uncertainty < 0:
        raise ValueError('invalid certified interval')
    if label is not record and record.get('lower_band') == lower_band:
        try:
            primary = tuple(float(record[key]) for key in ('lower', 'upper', 'uncertainty'))
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError('invalid primary interval') from exc
        if primary != (lower, upper, uncertainty):
            raise ValueError('primary interval conflicts with pair label')
    return lower, upper, uncertainty


def validate_secondary_spectrum(record: dict, lower_band: int, geometry_group) -> None:
    """Verify a secondary spectrum and its certificate against its cell record."""
    import json
    import numpy as np

    path = f'certified_pairs/{lower_band}'
    if path not in geometry_group:
        raise ValueError('secondary certified spectrum missing')
    extra = geometry_group[path]
    raw = json.loads(extra.attrs['record_json'])
    label = record['pair_labels'][str(lower_band)]
    lower, upper, uncertainty = certified_interval(record, lower_band)
    points, bands = extra['k_points'][:], extra['bands'][:]
    if (raw['lower_band'] != lower_band or raw['valid_pairs'] != [lower_band]
            or not raw.get('numerical_gate') or upper - lower <= 2 * uncertainty
            or raw['mask_key'] != record['mask_key'] or raw['group'] != record['group']
            or raw['split'] != record['split'] or certified_interval(raw, lower_band) != (lower, upper, uncertainty)
            or raw['refinement_sha256'] != label['refinement_sha256']
            or extra.attrs['batch_manifest_sha256'] != label['batch_manifest_sha256']
            or points.ndim != 2 or points.shape[1] != 2 or bands.ndim != 2
            or bands.shape[0] != len(points) or bands.shape[1] <= lower_band
            or not np.isfinite(points).all() or not np.isfinite(bands).all()
            or not np.isclose(bands[:, lower_band - 1].max(), lower, atol=1e-7, rtol=0)
            or not np.isclose(bands[:, lower_band].min(), upper, atol=1e-7, rtol=0)):
        raise ValueError('secondary spectrum differs from certified interval')
