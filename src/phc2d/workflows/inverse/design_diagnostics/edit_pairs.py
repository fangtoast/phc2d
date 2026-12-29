"""Common-grid responses and dense labels for matched periodic edits."""
import hashlib
import io
import json
from pathlib import Path

import numpy as np


def aligned_pair(data, queries, lower_band):
    """Align a stored MPB spectrum by coordinates, keeping dense edges separate."""
    with np.load(io.BytesIO(data)) as z:
        points = z['k_points']
        pair = z['bands'][:, lower_band-1:lower_band+1]
    lookup = {tuple(k): i for i, k in enumerate(points)}
    indices = [lookup[tuple(k)] for k in queries]
    return pair[indices], (float(pair[:, 0].max()), float(pair[:, 1].min()))


def verified_endpoint(data, record, queries, band):
    """Return the two spectra, dense extrema, numerical error and convergence flag."""
    aligned, edges = aligned_pair(data, queries, band)
    last = record['sampled_grids_and_refinement'][-1]
    if edges != (last['lower_edge_frequency'], last['upper_edge_frequency']):
        raise ValueError('stored edges and spectrum disagree')
    return aligned, edges, record['sampling_error'] + record['resolution_error'], record['numerical_gate']


def child_endpoint(path: Path, mask, queries, band):
    ident = json.loads((path / 'identity.json').read_text())
    if (ident['lower_band'] != band
            or hashlib.sha256(mask.tobytes()).hexdigest() != ident['mask_sha256']):
        raise ValueError('cell or band mismatch')
    return verified_endpoint((path / 'refined_spectrum.npz').read_bytes(),
                             json.loads((path / 'refinement.json').read_text()), queries, band)


def action_summary(edges, error, converged, frequency, actions):
    """Return per-parent choice outcomes, excluding unresolved triplets from regret."""
    lower, upper = np.moveaxis(np.asarray(edges), -1, 0)
    m = np.minimum(frequency - lower, upper - frequency)
    indices = np.arange(len(m))
    choice = m[indices, actions]
    complete = np.all(converged, axis=1)
    error = np.asarray(error)
    gains = choice - m[:, 0]
    bound = error[indices, actions] + error[:, 0]
    hit = m > error
    miss = m < -error
    selected = hit[indices, actions]
    best = m.max(axis=1)
    return {
        'total': len(m), 'complete': int(complete.sum()),
        'regret': float((best - choice)[complete].mean()) if complete.any() else None,
        'gain': float(gains[complete].mean()) if complete.any() else None,
        'improved': int(((gains > bound) & complete).sum()),
        'worse': int(((gains < -bound) & complete).sum()),
        'best': int(((choice == best) & complete).sum()),
        'initial_hits': int((hit[:, 0] & complete).sum()),
        'retained': int((hit[:, 0] & selected & complete).sum()),
        'initial_misses': int((miss[:, 0] & complete).sum()),
        'repaired': int((miss[:, 0] & selected & complete).sum()),
    }


def edit_scores(model, method, masks, lower, queries, parent, frequencies, scale, sigma):
    """Score original and edited cells from geometry and a measured or proxy parent."""
    import torch
    from phc2d.models.band.edit_response import response_edges

    size, options = masks.shape[:2]
    a = masks[:, :1].expand_as(masks)[:, 1:].flatten(0, 1)
    b = masks[:, 1:].flatten(0, 1)
    bands = lower.repeat_interleave(options - 1)
    ref = parent.repeat_interleave(options - 1, dim=0)
    original = torch.stack(response_edges(parent, 0), dim=-1)
    if method == 'direct':
        edited = original[:, None] + model(a, b, bands, queries[:1]).reshape(size, -1, 2) * scale
    else:
        if method in ('siamese', 'forward'):
            both = torch.cat([a, b])
            r, t = model(both, torch.zeros_like(both), bands.repeat(2), queries).chunk(2)
            delta = (t - r) * (sigma if method == 'forward' else scale)
        elif method in ('ordered', 'response'):
            delta = model(a, b, bands, queries) * scale
        else:
            raise ValueError(method)
        edited = torch.stack(response_edges(ref, delta), dim=-1).reshape(size, -1, 2)
    edges = torch.cat([original[:, None], edited], dim=1)
    return torch.minimum(frequencies - edges[..., :1], edges[..., 1:] - frequencies)


def paired_regret(margins, actions, reference, complete, *, seed, draws=10000):
    """Bootstrap method minus reference regret, resampling intact parent families."""
    m = np.asarray(margins)
    def chosen(indices):
        return np.take_along_axis(m, np.asarray(indices)[:, None, :], axis=1)[:, 0]
    diff = (chosen(reference) - chosen(actions))[np.asarray(complete, bool)].mean(axis=1)
    if not len(diff):
        return {'families': 0, 'difference': None, 'interval': None}
    sampled = np.random.default_rng(seed).choice(diff, size=(draws, len(diff)))
    return {'families': len(diff), 'difference': float(diff.mean()),
            'interval': np.quantile(sampled.mean(axis=1), [.025, .975]).tolist()}
