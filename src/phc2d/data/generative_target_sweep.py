"""Parameterized geometry sweep for the INV-GEN target-coverage pilot.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import numpy as np
import yaml

from phc2d.data.pcsel_geometry import pcsel_primitives, certify_pcsel_clearance
from phc2d.generators.full_cell import build_full_cell_structure_spec


def generate(config: dict, output: Path) -> None:
    """Generate exploratory cells with independent parameters and immutable output."""
    if output.exists():
        raise FileExistsError(output)
    rng = np.random.default_rng(config['seed'])
    grid_size = int(config['grid_size'])
    if grid_size < 1:
        raise ValueError('grid_size must be positive')
    records, masks, ids, families, splits = [], [], [], [], []
    seen_masks = set()
    for family in config['families']:
        for i in range(config['per_family']):
            sample_id = f"{config.get('sample_prefix', '')}{family}_{i:04d}"
            for attempt in range(2000):
                fraction = float(rng.uniform(*config['air_fraction']))
                if family in ('circle', 'ellipse'):
                    p = dict(shape=family, air_fraction=fraction, center=[0., 0.],
                             aspect_ratio=1. if family == 'circle' else float(rng.uniform(1., 2.)),
                             angle_deg=0. if family == 'circle' else float(rng.uniform(0., 45.)))
                    kind = 'analytic_single_hole_v1'
                else:
                    raw = {'f': fraction}
                    if family == 'Q01':
                        raw.update(s=float(rng.uniform(.55, .95)), delta=float(rng.uniform(0., .03)))
                    p = dict(shape=family, air_fraction=fraction, raw=raw,
                             primitives=pcsel_primitives(family, raw))
                    if certify_pcsel_clearance(p) < config['min_clearance']:
                        continue
                    kind = 'analytic_pcsel_v1'
                spec = build_full_cell_structure_spec(sample_id=sample_id, family=kind,
                    material_kind='binary', payload=p, epsilon_air=1., epsilon_material=8.9,
                    metadata={'pilot_family':family, 'seed':config['seed'], 'sweep':'target_coverage_v1'})
                try:
                    mask = spec.rasterize((grid_size, grid_size)).astype(np.uint8)
                except ValueError:
                    continue
                if abs(float((1-mask).mean())-fraction) > .015:
                    continue
                key = mask.tobytes()
                if config.get('deduplicate_raster', False) and key in seen_masks:
                    continue
                seen_masks.add(key)
                break
            else:
                raise RuntimeError(f'No valid geometry for {sample_id}')
            ids.append(sample_id); families.append(family); masks.append(mask)
            splits.append('development' if i < config['development_per_family'] else 'validation')
            records.append(json.dumps(spec.to_mapping(), sort_keys=True))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('xb') as f:
        np.savez_compressed(f, binary_mask=np.stack(masks), sample_id=np.asarray(ids),
            base_id=np.asarray(ids), family_id=np.asarray(families), split=np.asarray(splits),
            structure_json=np.asarray(records), seed=np.asarray(config['seed']))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    with args.config.open(encoding='utf-8') as f:
        config = yaml.safe_load(f)
    generate(config, args.output)


if __name__ == '__main__':
    main()
