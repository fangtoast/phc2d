"""Per-structure wavevector derivatives for continuous band models."""
from __future__ import annotations

from typing import Any

import hashlib
from pathlib import Path

import numpy as np


def query_frequency_slopes(model: Any, structures: Any, points: Any, scale: Any, *, create_graph: bool):
    """Return d omega / d k for each structure, point, band and coordinate.

    The query head evaluates every point independently, so a unit tangent for
    one coordinate gives the diagonal pointwise Jacobian in one JVP. The
    caller supplies the per-band physical-frequency normalization scale.
    """
    import torch

    if points.ndim != 3 or points.shape[0] != structures.shape[0] or points.shape[-1] != 2:
        raise ValueError('points must have shape (batch, points, 2)')
    latent = model.encode_structure(structures)
    return query_head_slopes(model.head, latent, points, scale, create_graph=create_graph)


def query_head_slopes(head: Any, latent: Any, points: Any, scale: Any, *, create_graph: bool):
    """Differentiate a pointwise query head on a reusable structure encoding."""
    import torch

    if points.ndim != 3 or points.shape[0] != latent.shape[0] or points.shape[-1] != 2:
        raise ValueError('points must have shape (batch, points, 2)')
    slopes = []
    for axis in range(2):
        tangent = torch.zeros_like(points)
        tangent[..., axis] = 1
        _, derivative = torch.autograd.functional.jvp(
            lambda k: head(latent, k), points, tangent, create_graph=create_graph
        )
        slopes.append(derivative * scale)
    return torch.stack(slopes, dim=-1)


def masked_regression_loss(prediction: Any, target: Any, valid: Any, scale: Any):
    """Mean squared error in per-band units over finite, explicitly valid labels."""
    import torch

    if prediction.shape != target.shape or valid.shape != target.shape:
        raise ValueError('prediction, target and mask shapes must match')
    if not bool(torch.isfinite(scale).all()) or not bool((scale > 0).all()):
        raise ValueError('per-band scales must be finite and positive')
    mask = valid.to(dtype=torch.bool) & torch.isfinite(target)
    safe_target = torch.where(mask, target, prediction.detach())
    squared = ((prediction - safe_target) / scale).square()
    return squared.sum() / mask.sum().clamp_min(1)


def load_supervision(path: Path, train_ids: Any, dataset_sha256: str, expected_sha256: str):
    """Align a frozen sparse supervision bundle with the training split."""
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(chunk)
    if digest.hexdigest() != expected_sha256:
        raise ValueError('supervision bundle hash mismatch')
    with np.load(path, allow_pickle=False) as f:
        ids = np.asarray(f['cell_ids'], dtype=np.int64)
        points = np.asarray(f['k_points'], dtype=np.float32)
        freq = np.asarray(f['frequency'], dtype=np.float32)
        freq_mask = np.asarray(f['frequency_mask'], dtype=bool)
        slope = np.asarray(f['slopes'], dtype=np.float32)
        slope_mask = np.asarray(f['slope_mask'], dtype=bool)
        source_hash = str(f['dataset_sha256'].item())
    if source_hash != dataset_sha256 or len(np.unique(ids)) != len(ids):
        raise ValueError('invalid supervision identity')
    if points.ndim != 3 or points.shape[0] != len(ids) or points.shape[-1] != 2:
        raise ValueError('invalid supervision points')
    if freq.ndim != 3 or freq.shape[:2] != points.shape[:2] or freq.shape != freq_mask.shape:
        raise ValueError('invalid supervision frequencies')
    if slope.shape != freq.shape + (2,) or slope_mask.shape != slope.shape or not np.isfinite(points).all():
        raise ValueError('invalid supervision slopes')
    train_ids = np.asarray(train_ids, dtype=np.int64)
    positions = {int(cell): i for i, cell in enumerate(train_ids)}
    if len(positions) != len(train_ids) or any(int(cell) not in positions for cell in ids):
        raise ValueError('supervision must contain only unique training structures')
    result = {'present': np.zeros(len(train_ids), dtype=bool)}
    for name, values, fill in (('k_points', points, 0), ('frequency', freq, np.nan),
                               ('frequency_mask', freq_mask, False), ('slopes', slope, np.nan),
                               ('slope_mask', slope_mask, False)):
        result[name] = np.full((len(train_ids),) + values.shape[1:], fill, dtype=values.dtype)
        for i, cell in enumerate(ids):
            result[name][positions[int(cell)]] = values[i]
    result['present'][[positions[int(cell)] for cell in ids]] = True
    return result
