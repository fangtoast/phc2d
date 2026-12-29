"""Query mirrored wave-vector pairs, using only observed parent spectra for acquisition."""
from __future__ import annotations

import numpy as np


def partners(k):
    """Map k to -k modulo the reciprocal lattice, rejecting an incomplete grid."""
    def key(x):
        return tuple(np.rint(x.astype(float)*1e6).astype(int) % 1000000)
    lookup = {key(x): i for i, x in enumerate(k)}
    if len(lookup) != len(k):
        raise ValueError("duplicate periodic grid coordinates")
    opposite = np.array([lookup.get(key(-x), -1) for x in k])
    if np.min(opposite) < 0 or not np.array_equal(opposite[opposite], np.arange(len(k))):
        raise ValueError("grid lacks reciprocal partners")
    return opposite


def orbit_distances(x):
    """Distances between orbits, accounting for translations and inversion."""
    def square(d):
        return ((d - np.round(d))**2).sum(-1)
    return np.sqrt(np.minimum(square(x[:, None]-x), square(x[:, None]+x)))


class BandSampler:
    """Historical prior on representatives with separate lower and upper edge searches."""

    def __init__(self, k, support, training, config):
        self.cfg = config
        self.opposite = partners(k)
        self.support = np.asarray(support, dtype=int)
        self.reps = np.flatnonzero(np.arange(len(k)) <= self.opposite)
        if set(support) != set(self.opposite[support]):
            raise ValueError("starting support is not closed under inversion")
        self.base = np.flatnonzero(np.isin(self.reps, support))
        if (config["extra"] <= 0 or config["batch"] <= 0 or config["extra"] % config["batch"]
                or len(self.base)+config["extra"] > len(self.reps)):
            raise ValueError("invalid query budget")
        x = k[self.reps].astype(float)
        self.distance = orbit_distances(x)
        self._fit(x, training)
        self.fixed = {arm: self._fixed(arm) for arm in ("farthest", "historical")}

    def _fit(self, x, training):
        cfg = self.cfg
        if len(training) < 2 or not np.isfinite(training).all():
            raise ValueError("invalid historical samples")
        y = training[:, self.reps].astype(float)
        y -= y[:, self.base].mean(1, keepdims=True)
        # Both transformed band edges are maxima.
        y[..., 1] *= -1
        self.mean = y.mean(0)
        residual = (y - self.mean).transpose(2, 1, 0)
        def kernel(dx):
            dist2 = (np.sin(np.pi*dx)**2).sum(-1) / np.pi**2
            return np.exp(-dist2/(2*cfg["length"]**2))
        even = kernel(x[:, None]-x) + kernel(x[:, None]+x)
        self.cov = residual @ residual.transpose(0, 2, 1) / (len(y)-1)
        self.cov += cfg["residual_sd"]**2 * even
        self.historical = np.exp((y-y.max(1, keepdims=True))/cfg["residual_sd"]).mean(0)

    def _batch(self, scores, used):
        available = np.ones(len(self.reps), dtype=bool)
        available[used] = False
        spaced = available.copy()
        chosen = []
        for j in range(self.cfg["batch"]):
            pool = spaced if spaced.any() else available
            pos = int(np.argmax(np.where(pool, scores[:, j % 2], -np.inf)))
            chosen.append(pos)
            available[pos] = False
            spaced &= available & (self.distance[pos] >= self.cfg["separation"])
        return chosen

    def _fixed(self, arm):
        used = list(self.base)
        if arm == "farthest":
            nearest = self.distance[used].min(0)
            for _ in range(self.cfg["extra"]):
                nearest[used] = -np.inf
                pos = int(nearest.argmax())
                used.append(pos)
                nearest = np.minimum(nearest, self.distance[pos])
        else:
            for _ in range(self.cfg["extra"] // self.cfg["batch"]):
                used.extend(self._batch(self.historical, used))
        return np.asarray(used)

    def _scores(self, used, values):
        target = (values - values[:len(self.base)].mean(0)) * np.array([1., -1.])
        cross = self.cov[:, :, used]
        sub = cross[:, used, :] + np.eye(len(used)) * self.cfg["noise"]**2
        factor = np.linalg.cholesky(sub)
        projected = np.linalg.solve(factor, cross.transpose(0, 2, 1))
        obs = np.linalg.solve(factor, (target-self.mean[used]).T[..., None])
        mu = self.mean + (projected*obs).sum(1).T
        var = np.diagonal(self.cov, axis1=1, axis2=2) - (projected**2).sum(1)
        return mu + self.cfg["beta"]*np.sqrt(np.maximum(var.T, 0))

    def query(self, arm, observe):
        """Return actual queried indices, expanded indices and values in interpolation order."""
        if arm == "original":
            ids = self.support
            return ids, ids, observe(ids)
        if arm == "adaptive":
            used = list(self.base)
            values = observe(self.reps[used])
            for _ in range(self.cfg["extra"] // self.cfg["batch"]):
                new = self._batch(self._scores(used, values), used)
                used.extend(new)
                values = np.concatenate([values, observe(self.reps[new])])
            ids = self.reps[used]
        else:
            ids = self.reps[self.base if arm == "mirror" else self.fixed[arm]]
            values = observe(ids)
        if not np.isfinite(values).all() or len(np.unique(ids)) != len(ids):
            raise ValueError("invalid measured observations")
        # Preserve the original support order, including exact-distance tie breaking.
        extra = ids[len(self.base):]
        full = np.concatenate((self.support, extra, self.opposite[extra]))
        full = full[np.sort(np.unique(full, return_index=True)[1])]
        index = {int(j): i for i, pair in enumerate(zip(ids, self.opposite[ids])) for j in pair}
        return ids, full, values[[index[int(j)] for j in full]]
