"""Screen split candidates for small periodic-D4 raster differences."""
from __future__ import annotations

import argparse
import json
import multiprocessing
from pathlib import Path

import numpy as np
from scipy import fft

from phc2d.data.full_cell_mixed import file_sha256


def reference_index(masks: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    masks = np.asarray(masks)
    if masks.ndim != 3 or masks.shape[1] != masks.shape[2] or not np.isin(masks, (0, 1)).all():
        raise ValueError('reference masks must be square binary grids')
    masks = masks.astype(np.uint8, copy=False)
    counts = masks.sum(axis=(1, 2), dtype=np.int64)
    transformed = fft.rfft2(masks.astype(np.float32), axes=(-2, -1), workers=1)
    return counts, transformed


def match_mask(mask: np.ndarray, counts: np.ndarray, transformed: np.ndarray, *,
               max_pixels: int, exclude_index: int | None = None, chunk: int = 128) -> list[dict]:
    """Find every reference within the pixel threshold under translations and D4."""
    mask = np.asarray(mask)
    if mask.ndim != 2 or mask.shape[0] != mask.shape[1] or max_pixels < 0 or chunk < 1:
        raise ValueError('invalid mask or threshold')
    if not np.isin(mask, (0, 1)).all() or len(counts) != len(transformed):
        raise ValueError('invalid reference index')
    mask = mask.astype(np.uint8, copy=False)
    side, total = mask.shape[0], int(mask.sum())
    eligible = np.flatnonzero(np.abs(counts - total) <= max_pixels)
    if exclude_index is not None:
        eligible = eligible[eligible != exclude_index]
    best = np.full(len(eligible), mask.size + 1, dtype=np.int64)
    for flipped in (False, True):
        base = np.fliplr(mask) if flipped else mask
        for turn in range(4):
            target = fft.rfft2(np.rot90(base, turn).astype(np.float32), workers=1)
            for start in range(0, len(eligible), chunk):
                ids = eligible[start:start + chunk]
                correlation = fft.irfft2(target * np.conj(transformed[ids]), s=mask.shape, axes=(-2, -1), workers=1)
                overlap = np.rint(correlation.max(axis=(-2, -1))).astype(np.int64)
                distance = total + counts[ids] - 2 * overlap
                best[start:start + len(ids)] = np.minimum(best[start:start + len(ids)], distance)
    return [{'reference_index': int(i), 'distance_pixels': int(d)}
            for i, d in zip(eligible, best) if d <= max_pixels]


_COUNTS = _FFT = _MASKS = None
_REFERENCE_COUNT = _MAX_PIXELS = 0


def _worker(index: int) -> dict:
    matches = match_mask(_MASKS[index], _COUNTS, _FFT, max_pixels=_MAX_PIXELS,
                         exclude_index=_REFERENCE_COUNT + index)
    return {'index': index, 'matches': matches}


def audit(excluded: Path, pool: Path, output: Path, *, start: int, stop: int,
          max_fraction: float, workers: int) -> dict:
    if output.exists():
        raise FileExistsError(output)
    frozen = json.loads((pool / 'manifest.json').read_text(encoding='utf8'))
    if file_sha256(pool / 'candidates.npz') != frozen['candidate_sha256']:
        raise ValueError('candidate pool identity mismatch')
    with np.load(excluded, allow_pickle=False) as z:
        prior = z['binary_mask']
    with np.load(pool / 'candidates.npz', allow_pickle=False) as z:
        masks = z['binary_mask']
    if (not 0 <= start < stop <= len(masks) or not 0 <= max_fraction < 1 or workers < 1
            or prior.shape[1:] != masks.shape[1:]):
        raise ValueError('invalid audit range or geometry')
    global _COUNTS, _FFT, _MASKS, _REFERENCE_COUNT, _MAX_PIXELS
    _REFERENCE_COUNT, _MASKS = len(prior), masks
    _MAX_PIXELS = int(np.floor(max_fraction * masks.shape[1] * masks.shape[2] + 1e-9))
    _COUNTS, _FFT = reference_index(np.concatenate((prior, masks)))
    with multiprocessing.get_context('fork').Pool(min(workers, stop - start)) as process:
        rows = process.map(_worker, range(start, stop))
    result = {'excluded_sha256': file_sha256(excluded), 'pool_sha256': frozen['candidate_sha256'],
              'frozen_manifest_sha256': file_sha256(pool / 'manifest.json'),
              'prior_reference_count': _REFERENCE_COUNT, 'max_fraction': max_fraction,
              'max_pixels': _MAX_PIXELS, 'start': start, 'stop': stop, 'candidates': rows}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--excluded', type=Path, required=True); p.add_argument('--pool', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True); p.add_argument('--start', type=int, required=True)
    p.add_argument('--stop', type=int, required=True); p.add_argument('--max-fraction', type=float, required=True)
    p.add_argument('--workers', type=int, required=True); a = p.parse_args()
    r = audit(a.excluded, a.pool, a.output, start=a.start, stop=a.stop,
              max_fraction=a.max_fraction, workers=a.workers)
    print(json.dumps({'candidates': len(r['candidates']), 'with_matches': sum(bool(x['matches']) for x in r['candidates'])}))


if __name__ == '__main__':
    main()
