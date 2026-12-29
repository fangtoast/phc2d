"""Common periodic interpolation and gap metrics for physical-k comparisons."""
from __future__ import annotations

import numpy as np


def _periodic_grid(k_points, frequencies, query_points):
    k = np.asarray(k_points, dtype=float)
    y = np.asarray(frequencies, dtype=float)
    q = np.asarray(query_points, dtype=float)
    if k.ndim != 2 or k.shape[1] != 2 or y.ndim != 2 or len(y) != len(k) or q.ndim != 2 or q.shape[1] != 2:
        raise ValueError('expected k=(N,2), frequencies=(N,bands), query=(M,2)')
    if not all(np.isfinite(a).all() for a in (k, y, q)):
        raise ValueError('nonfinite interpolation input')
    axes = [np.unique(k[:, i]) for i in range(2)]
    if any(len(axis) < 2 for axis in axes) or len(k) != len(axes[0]) * len(axes[1]):
        raise ValueError('expected complete Cartesian grid')
    steps = [np.diff(axis) for axis in axes]
    if any(not np.allclose(d, d[0], atol=1e-8) for d in steps) or any(
        not np.isclose(d[0] * len(axis), 1., atol=1e-8) for d, axis in zip(steps, axes)
    ):
        raise ValueError('expected regular unit-periodic grid')
    grid = np.empty((len(axes[0]), len(axes[1]), y.shape[1]))
    ix, iy = (np.searchsorted(axes[i], k[:, i]) for i in range(2))
    if len(set(zip(ix.tolist(), iy.tolist()))) != len(k):
        raise ValueError('duplicate grid points')
    grid[ix, iy] = y
    u = [(q[:, i] - axes[i][0]) / steps[i][0] % len(axes[i]) for i in range(2)]
    return axes, grid, u


def periodic_bilinear(k_points, frequencies, query_points):
    """Interpolate a complete regular unit-periodic 2-D grid in physical k."""
    return PeriodicInterpolator(k_points, frequencies, kind='bilinear')(query_points)


def periodic_cubic(k_points, frequencies, query_points):
    """Use periodic cubic splines; possible overshoots remain visible to metrics."""
    return PeriodicInterpolator(k_points, frequencies, kind='cubic')(query_points)


class PeriodicInterpolator:
    """Cache a fixed grid and cubic coefficients across adaptive queries."""

    def __init__(self, k_points, frequencies, *, kind):
        self.axes, self.grid, _ = _periodic_grid(k_points, frequencies, np.empty((0, 2)))
        if kind not in ('bilinear', 'cubic'):
            raise ValueError('unknown interpolation kind')
        if kind == 'cubic':
            from scipy.ndimage import spline_filter
            if any(len(axis) < 4 for axis in self.axes):
                raise ValueError('cubic interpolation requires at least four points per axis')
            self.grid = np.stack([spline_filter(self.grid[:, :, i], order=3, mode='grid-wrap')
                                  for i in range(self.grid.shape[-1])], axis=-1)
        self.kind = kind

    def __call__(self, query_points):
        q = np.asarray(query_points, dtype=float)
        if q.ndim != 2 or q.shape[1] != 2 or not np.isfinite(q).all():
            raise ValueError('expected finite query=(M,2)')
        u = [(q[:, i] - self.axes[i][0]) / (self.axes[i][1] - self.axes[i][0]) % len(self.axes[i]) for i in range(2)]
        if self.kind == 'cubic':
            from scipy.ndimage import map_coordinates
            return np.stack([map_coordinates(self.grid[:, :, i], u, order=3, mode='grid-wrap', prefilter=False)
                             for i in range(self.grid.shape[-1])], axis=-1)
        x0, y0 = (np.floor(v).astype(int) for v in u)
        dx, dy = (u[i] - np.floor(u[i]) for i in range(2))
        x1, y1 = (x0 + 1) % len(self.axes[0]), (y0 + 1) % len(self.axes[1])
        return ((1-dx)*(1-dy))[:, None]*self.grid[x0, y0] + (dx*(1-dy))[:, None]*self.grid[x1, y0] + ((1-dx)*dy)[:, None]*self.grid[x0, y1] + (dx*dy)[:, None]*self.grid[x1, y1]


def gap_counts(reference_category, predicted_gap):
    """Count open/closed/unknown references; never turn unknown into negatives."""
    category = np.asarray(reference_category)
    gap = np.asarray(predicted_gap, dtype=float)
    if category.shape != gap.shape or not np.isin(category, ('A', 'B', 'C')).all() or not np.isfinite(gap).all():
        raise ValueError('invalid reference category or predicted gap')
    opened = gap > 0
    true_open, true_closed = category == 'A', category == 'B'
    def wilson(success, total):
        if not total:
            return None
        z = 1.959963984540054
        p = success / total
        denominator = 1 + z*z/total
        center = (p + z*z/(2*total)) / denominator
        margin = z * np.sqrt(p*(1-p)/total + z*z/(4*total*total)) / denominator
        return [float(max(0, center-margin)), float(min(1, center+margin))]
    recovered, false_open = int((opened & true_open).sum()), int((opened & true_closed).sum())
    n_open, n_closed = int(true_open.sum()), int(true_closed.sum())
    return {'true_open': n_open, 'true_closed': n_closed,
            'unknown': int((category == 'C').sum()), 'recovered': int((opened & true_open).sum()),
            'false_open': false_open,
            'recall': recovered / n_open if n_open else None, 'recall_wilson_95': wilson(recovered, n_open),
            'false_open_rate': false_open / n_closed if n_closed else None,
            'false_open_rate_wilson_95': wilson(false_open, n_closed)}


def adaptive_band_edges(predict, initial_k, lower_band, *, initial_step, levels=4):
    """Search predicted edges on the torus, never using reference edge locations."""
    from phc2d.physics.bz_gap_refinement import propose_gap_extrema_refinement_points

    points = np.asarray(initial_k, dtype=float)
    values = np.asarray(predict(points), dtype=float)
    if lower_band < 1 or values.ndim != 2 or lower_band >= values.shape[1] or len(points) != len(values):
        raise ValueError('invalid band or prediction shape')
    for level in range(1, levels + 1):
        new = propose_gap_extrema_refinement_points(points, values, step=initial_step / 2 ** level,
            lower_band_min_one_based=lower_band, lower_band_max_one_based=lower_band)
        if len(new):
            new_values = np.asarray(predict(new), dtype=float)
            if new_values.shape != (len(new), values.shape[1]) or not np.isfinite(new_values).all():
                raise ValueError('invalid prediction on refined wavevectors')
            points, values = np.vstack((points, new)), np.vstack((values, new_values))
    lower_index = int(values[:, lower_band - 1].argmax())
    upper_index = int(values[:, lower_band].argmin())
    lower, upper = float(values[lower_index, lower_band - 1]), float(values[upper_index, lower_band])
    return {'lower': lower, 'upper': upper, 'gap': upper - lower,
            'lower_k': points[lower_index].tolist(), 'upper_k': points[upper_index].tolist(),
            'query_count': len(points)}
