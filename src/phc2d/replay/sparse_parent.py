"""Independent sparse measurements for parent-spectrum calibration."""
from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter

import numpy as np

from phc2d.data.full_cell_grid import build_full_bz_grid


def parent_grid(side: int, *, boundary: bool) -> np.ndarray:
    """Append the three missing square-BZ anchors once, keeping Gamma in the grid."""
    points, _ = build_full_bz_grid(side)
    if boundary:
        return np.vstack((points, [[-.5, 0.], [0., -.5], [-.5, -.5]]))
    return points


def measure_parent(mask: np.ndarray, output: Path, *, side: int, boundary: bool,
                   resolution: int, lower_band: int, workers: int, solve_stage) -> dict:
    """Time a fresh MPB solve and reduce the band pair to one signed-gap center."""
    points = parent_grid(side, boundary=boundary)
    if output.exists():
        raise FileExistsError(f"timed measurement requires a fresh path: {output}")
    start = perf_counter()
    bands, _ = solve_stage(mask, points, output, resolution=resolution,
                           stage=f"parent_{len(points)}", k_workers=workers)
    elapsed = perf_counter() - start
    stats = json.loads((output / "worker_summary.json").read_text())
    if stats["resumed_count"] or stats["failed_count"]:
        raise ValueError("incomplete or resumed timing sample")
    if (bands.ndim != 2 or len(bands) != len(points) or not np.isfinite(bands).all()
            or not 1 <= lower_band < bands.shape[1]):
        raise ValueError("invalid sparse spectrum")
    lo = float(bands[:, lower_band - 1].max())
    hi = float(bands[:, lower_band].min())
    return dict(lower=lo, upper=hi, center=(lo + hi) / 2, points=len(points),
                stage_seconds=elapsed, workers=stats["workers_resolved"])


def calibrate_parent(proxy, centers):
    """Translate both predicted bands by the same per-parent scalar."""
    import torch

    if proxy.ndim != 3 or proxy.shape[-1] != 2 or centers.shape != proxy.shape[:1]:
        raise ValueError("expected [parent, k, 2] and one center per parent")
    if not torch.isfinite(centers).all():
        raise ValueError("missing parent center")
    midpoint = (proxy[..., 0].amax(-1) + proxy[..., 1].amin(-1)) / 2
    return proxy + (centers - midpoint)[:, None, None]
