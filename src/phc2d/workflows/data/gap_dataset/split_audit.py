"""Audit frozen candidate splits against prior periodic geometries.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import json
import multiprocessing
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.periodic_geometry import periodic_d4_matches, periodic_d4_reference_index

_COUNTS = _FFT = _MASKS = None
_REFERENCE_COUNT = _MAX_PIXELS = 0


def _worker(index: int) -> dict:
    matches = periodic_d4_matches(_MASKS[index], _COUNTS, _FFT, max_pixels=_MAX_PIXELS,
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
    _COUNTS, _FFT = periodic_d4_reference_index(np.concatenate((prior, masks)))
    with multiprocessing.get_context('fork').Pool(min(workers, stop - start)) as process:
        rows = process.map(_worker, range(start, stop))
    result = {'excluded_sha256': file_sha256(excluded), 'pool_sha256': frozen['candidate_sha256'],
              'frozen_manifest_sha256': file_sha256(pool / 'manifest.json'),
              'prior_reference_count': _REFERENCE_COUNT, 'max_fraction': max_fraction,
              'max_pixels': _MAX_PIXELS, 'start': start, 'stop': stop, 'candidates': rows}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def split_audit_main():
    p = argparse.ArgumentParser(description='Screen split candidates for small periodic-D4 raster differences.')
    p.add_argument('--excluded', type=Path, required=True)
    p.add_argument('--pool', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--start', type=int, required=True)
    p.add_argument('--stop', type=int, required=True)
    p.add_argument('--max-fraction', type=float, required=True)
    p.add_argument('--workers', type=int, required=True)
    a = p.parse_args()
    r = audit(a.excluded, a.pool, a.output, start=a.start, stop=a.stop,
              max_fraction=a.max_fraction, workers=a.workers)
    print(json.dumps({'candidates': len(r['candidates']), 'with_matches': sum(bool(x['matches']) for x in r['candidates'])}))
