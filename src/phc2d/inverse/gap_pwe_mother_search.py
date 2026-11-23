"""Propose binary field variants with differentiable finite PWE guidance."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.physics.bloch_edges import BlochEdgeOperator
from phc2d.physics.guided_objective import target_band_objective


def optimize(masks: np.ndarray, *, lower_band: int, target_frequency: float, target_gap: float,
             cutoff: int, k_grid_side: int, steps: int, learning_rate: float,
             binary_penalty: float, tv_penalty: float, device: str,
             projection_mode: str = 'soft') -> tuple[np.ndarray, dict]:
    """Optimize soft fractions or binary forward values with a surrogate gradient.

    Straight-through gradients are approximations, not derivatives through the
    binary threshold. Both modes return the final thresholded raster.
    """
    import torch

    masks = np.asarray(masks)
    if (masks.ndim != 3 or masks.shape[1] != masks.shape[2] or not np.isin(masks, (0, 1)).all()
            or steps < 1 or learning_rate <= 0 or binary_penalty < 0 or tv_penalty < 0
            or projection_mode not in ('soft', 'straight_through')):
        raise ValueError('invalid binary masks or optimization settings')
    points, _ = build_full_bz_grid(k_grid_side)
    operator = BlochEdgeOperator(masks.shape[1:], points, cutoff=cutoff, lower_band=lower_band)
    initial = torch.as_tensor(masks, dtype=torch.float32, device=device)
    logits = torch.nn.Parameter((initial * 2 - 1) * 2.)
    optimizer = torch.optim.Adam([logits], lr=learning_rate)
    with torch.no_grad():
        before = operator.evaluate(initial)[0].cpu().numpy()
    for _ in range(steps):
        optimizer.zero_grad(set_to_none=True)
        fraction = torch.sigmoid(logits)
        projected = fraction
        if projection_mode == 'straight_through':
            hard = (fraction >= .5).to(fraction.dtype)
            projected = fraction + (hard - fraction).detach()
        edges = operator.evaluate(projected)[0]
        objective, _ = target_band_objective(edges, target_center=target_frequency, target_gap=target_gap)
        binary = (fraction * (1 - fraction)).mean(dim=(1, 2))
        tv = (fraction - fraction.roll(1, 1)).abs().mean(dim=(1, 2))
        tv += (fraction - fraction.roll(1, 2)).abs().mean(dim=(1, 2))
        loss = (objective + binary_penalty * binary + tv_penalty * tv).mean()
        if not torch.isfinite(loss):
            raise ValueError('nonfinite PWE loss')
        loss.backward()
        if not torch.isfinite(logits.grad).all():
            raise ValueError('nonfinite PWE gradient')
        optimizer.step()
    with torch.no_grad():
        fraction = torch.sigmoid(logits)
        soft = operator.evaluate(fraction)[0].cpu().numpy()
        hard = (fraction >= .5).to(torch.float32)
        after = operator.evaluate(hard)[0].cpu().numpy()
    return hard.cpu().numpy().astype(np.uint8), {'initial_edges': before.tolist(),
                                                  'soft_edges': soft.tolist(),
                                                  'binary_edges': after.tolist()}


def generate(pool: Path, parents: Path, output: Path, *, lower_band: int, target_frequency: float,
             target_gap: float, cutoff: int, k_grid_side: int, steps: int, learning_rate: float,
             binary_penalty: float, tv_penalty: float, device: str,
             preserve_frozen_split: bool = False, projection_mode: str = 'soft') -> dict:
    if output.exists():
        raise FileExistsError(output)
    source = json.loads((pool / 'manifest.json').read_text(encoding='utf8'))
    chosen = json.loads((parents / 'selection.json').read_text(encoding='utf8'))
    if (file_sha256(pool / 'candidates.npz') != source['candidate_sha256']
            or chosen['pool_sha256'] != source['candidate_sha256']
            or file_sha256(parents / 'parents.npz') != chosen['parents_sha256']):
        raise ValueError('parent identity mismatch')
    with np.load(parents / 'parents.npz') as z:
        masks, ids = z['binary_mask'], z['pool_index']
    with np.load(pool / 'candidates.npz') as z:
        if ids.tolist() != chosen['pool_indices'] or not np.array_equal(masks, z['binary_mask'][ids]):
            raise ValueError('parent mapping differs from source')
    if preserve_frozen_split and (source.get('schema') != 'phc2d.frozen_field_candidates.v1'
            or chosen.get('pool_manifest_sha256') != file_sha256(pool / 'manifest.json')):
        raise ValueError('frozen source manifest identity mismatch')
    if preserve_frozen_split and any(source['candidates'][int(i)]['split'] not in ('validation', 'test')
            or not source['candidates'][int(i)].get('group') for i in ids):
        raise ValueError('invalid frozen parent split or group')
    if not preserve_frozen_split and any(source['candidates'][int(i)]['split'] != 'development' for i in ids):
        raise ValueError('development proposals require development parents')
    hard, metrics = optimize(masks, lower_band=lower_band, target_frequency=target_frequency,
        target_gap=target_gap, cutoff=cutoff, k_grid_side=k_grid_side, steps=steps,
        learning_rate=learning_rate, binary_penalty=binary_penalty, tv_penalty=tv_penalty, device=device,
        projection_mode=projection_mode)
    rows = []
    for i, index in enumerate(ids):
        parent = source['candidates'][int(index)]
        split = parent['split'] if preserve_frozen_split else 'development'
        if preserve_frozen_split and (split not in ('validation', 'test') or not parent.get('group')):
            raise ValueError('invalid frozen parent split or group')
        if 'source' in parent and 'source_row' in parent:
            lineage = {'source': str(parent['source']), 'source_row': int(parent['source_row'])}
            group = f"{lineage['source']}:{lineage['source_row']}"
        elif 'seed' in parent:
            lineage = {'seed': int(parent['seed'])}
            group = f"field:{lineage['seed']}"
        else:
            raise ValueError('parent requires a source row or field seed')
        rows.append({'index': i, 'sample_id': f'pwe_{int(index):04d}', 'proposal': 'pwe_optimized_field',
                     'source_pool_index': int(index), **lineage, 'split': split,
                     'group': parent['group'] if preserve_frozen_split else group,
                     'parent_mask_key': parent['mask_key'], 'mask_key': hash_raster_content(hard[i], material_kind='binary')})
    output.mkdir(parents=True)
    np.savez_compressed(output / 'candidates.npz', binary_mask=hard)
    result = {'parent_pool_sha256': source['candidate_sha256'], 'parent_manifest_sha256': file_sha256(pool / 'manifest.json'),
              'preserve_frozen_split': preserve_frozen_split, 'parent_selection_sha256': file_sha256(parents / 'selection.json'),
              'candidate_sha256': file_sha256(output / 'candidates.npz'), 'settings': {'lower_band': lower_band,
              'target_frequency': target_frequency, 'target_gap': target_gap, 'cutoff': cutoff,
              'k_grid_side': k_grid_side, 'steps': steps, 'learning_rate': learning_rate,
              'binary_penalty': binary_penalty, 'tv_penalty': tv_penalty, 'projection_mode': projection_mode},
              'proxy_edges': metrics, 'candidates': rows}
    (output / 'manifest.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('pool', 'parents', 'output'):
        p.add_argument(f'--{name}', type=Path, required=True)
    p.add_argument('--lower-band', type=int, required=True); p.add_argument('--target-frequency', type=float, required=True)
    p.add_argument('--target-gap', type=float, required=True); p.add_argument('--cutoff', type=int, required=True)
    p.add_argument('--k-grid-side', type=int, required=True); p.add_argument('--steps', type=int, required=True)
    p.add_argument('--learning-rate', type=float, required=True); p.add_argument('--binary-penalty', type=float, required=True)
    p.add_argument('--tv-penalty', type=float, required=True); p.add_argument('--device', default='cuda')
    p.add_argument('--preserve-frozen-split', action='store_true')
    p.add_argument('--projection-mode', choices=('soft', 'straight_through'), default='soft')
    a = p.parse_args(); r = generate(a.pool, a.parents, a.output, lower_band=a.lower_band,
        target_frequency=a.target_frequency, target_gap=a.target_gap, cutoff=a.cutoff, k_grid_side=a.k_grid_side,
        steps=a.steps, learning_rate=a.learning_rate, binary_penalty=a.binary_penalty, tv_penalty=a.tv_penalty, device=a.device,
        preserve_frozen_split=a.preserve_frozen_split, projection_mode=a.projection_mode)
    print(json.dumps({'count': len(r['candidates']), 'candidate_sha256': r['candidate_sha256']}))


if __name__ == '__main__':
    main()
