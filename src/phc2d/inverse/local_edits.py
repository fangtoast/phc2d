"""Matched material edits on a periodic binary cell."""
import numpy as np


def neck_sites(material, span=4):
    """Find axial cross-sections narrower than the material on both sides.

    Use a continuous centre line across the periodic seam. Return material
    boundary sites and the minimum observed transverse width in pixels.
    """
    material = np.asarray(material, dtype=bool)
    widths = np.full(material.shape, np.inf)
    for axis in (0, 1):
        view = material if axis == 0 else material.T
        target = widths if axis == 0 else widths.T
        rows, cols = view.shape
        sections = np.zeros_like(view, dtype=int)
        runs = []
        for i, row in enumerate(view):
            for start in np.flatnonzero(row & ~np.roll(row, 1)):
                length = int(np.argmax(~np.roll(row, -start)))
                sections[i, (start + np.arange(length)) % cols] = length
                runs.append((i, int(start), length))
        for i, start, length in runs:
            j = (start + length // 2) % cols
            profile = sections[(i + np.arange(-span, span + 1)) % rows, j]
            if profile.min() == length and min(profile[0], profile[-1]) > length:
                for edge in (start, (start + length - 1) % cols):
                    target[i, edge] = min(target[i, edge], length)
    return widths


def matched_boundaries(mask, pixels, *, add, require_neck=False):
    """Select narrow and broad boundary patches by local material thickness.

    Thickness is estimated from the distance transform inside a fixed local
    window. Return None if the two disjoint patches cannot be distinguished.
    """
    from scipy.ndimage import distance_transform_edt, maximum_filter, minimum_filter

    material = np.asarray(mask, dtype=bool)
    if pixels < 1:
        raise ValueError("positive edit size required")
    h, w = material.shape
    interior = distance_transform_edt(np.tile(material, (3, 3)))[h:2*h, w:2*w]
    phase = ~material if add else material
    edge = phase & ~minimum_filter(phase, size=3, mode="wrap")
    radius = maximum_filter(interior, size=7, mode="wrap")
    sites = np.argwhere(edge)
    if len(sites) < 2 * pixels:
        return None
    widths = radius[edge]
    if require_neck:
        neck = neck_sites(material)
        if add:
            neck = minimum_filter(neck, size=3, mode="wrap")
        widths = neck[edge]
        if not np.isfinite(widths).any():
            return None
    start = sites[widths.argmin()]
    delta = abs(sites - start)
    dist = (np.minimum(delta, np.array([h, w]) - delta) ** 2).sum(1)
    far = dist >= min(h, w) ** 2 / 16
    if not far.any():
        return None
    if require_neck:
        far &= ~np.isfinite(widths)
        if not far.any():
            return None
    end = sites[np.where(far, radius[edge], -1).argmax()]
    if radius[tuple(start)] >= radius[tuple(end)]:
        return None
    choices = []
    yy, xx = np.indices(material.shape)
    for y, x in (start, end):
        dy, dx = abs(yy - y), abs(xx - x)
        distance = np.minimum(dy, h - dy)**2 + np.minimum(dx, w - dx)**2
        indices = np.argsort(np.where(phase, distance, np.inf), axis=None, kind="stable")[:pixels]
        if not phase.flat[indices].all() or distance.flat[indices].max() >= min(h, w)**2 / 64:
            return None
        child = material.copy()
        child.flat[indices] = add
        choices.append((child.astype(np.uint8), (int(y), int(x)), float(radius[y, x])))
    return choices
