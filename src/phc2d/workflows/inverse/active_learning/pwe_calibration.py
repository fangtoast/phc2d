"""Evaluate fixed binary masks with the finite PWE edge operator."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.physics.bloch_edges import BlochEdgeOperator


def evaluate(masks: np.ndarray, *, lower_band: int, cutoff: int, k_grid_side: int,
             batch_size: int, device: str) -> tuple[np.ndarray, np.ndarray]:
    import torch

    values = np.asarray(masks)
    if values.ndim != 3 or values.shape[1] != values.shape[2] or not np.isin(values, (0, 1)).all() or batch_size < 1:
        raise ValueError('binary square masks and a positive batch size are required')
    points, _ = build_full_bz_grid(k_grid_side)
    operator = BlochEdgeOperator(values.shape[1:], points, cutoff=cutoff, lower_band=lower_band)
    edges, indices = [], []
    with torch.no_grad():
        for chunk in np.array_split(values, np.arange(batch_size, len(values), batch_size)):
            if not len(chunk):
                continue
            x = torch.as_tensor(chunk, dtype=torch.float32, device=device)
            found, k_indices, _ = operator.evaluate(x)
            edges.append(found.cpu().numpy()); indices.append(k_indices.cpu().numpy())
    return np.concatenate(edges), np.concatenate(indices)


def run(input_path: Path, output: Path, *, lower_band: int, cutoff: int,
        k_grid_side: int, batch_size: int, device: str) -> dict:
    if output.exists():
        raise FileExistsError(output)
    with np.load(input_path, allow_pickle=False) as data:
        masks = data['binary_mask']
    edges, indices = evaluate(masks, lower_band=lower_band, cutoff=cutoff,
                              k_grid_side=k_grid_side, batch_size=batch_size, device=device)
    output.mkdir(parents=True)
    np.savez_compressed(output / 'edges.npz', edges=edges, k_indices=indices)
    result = {'input_sha256': file_sha256(input_path), 'edges_sha256': file_sha256(output / 'edges.npz'),
              'count': len(edges), 'lower_band': lower_band, 'cutoff': cutoff, 'k_grid_side': k_grid_side}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input', type=Path, required=True); p.add_argument('--output', type=Path, required=True)
    p.add_argument('--lower-band', type=int, required=True); p.add_argument('--cutoff', type=int, required=True)
    p.add_argument('--k-grid-side', type=int, required=True); p.add_argument('--batch-size', type=int, default=8)
    p.add_argument('--device', default='cuda'); a = p.parse_args()
    print(json.dumps(run(a.input, a.output, lower_band=a.lower_band, cutoff=a.cutoff,
                         k_grid_side=a.k_grid_side, batch_size=a.batch_size, device=a.device)))


if __name__ == '__main__':
    main()
