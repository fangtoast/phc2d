"""Build a neighborhood-separated geometry pilot using existing analytic primitives.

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
from phc2d.data.generative_geometry import geometry_fingerprint
from phc2d.data.pcsel_geometry import pcsel_primitives, certify_pcsel_clearance
from phc2d.generators.full_cell import build_full_cell_structure_spec


def make_dataset(config, output):
    output=Path(output)
    if output.exists(): raise FileExistsError(output)
    rng=np.random.default_rng(config['seed']); size=int(config['grid_size'])
    masks=[]; records=[]; ids=[]; families=[]; splits=[]; fingerprints=set(); attempts=0
    names=('train','val','test')
    for split_index,split in enumerate(names):
        for family,counts in config['counts'].items():
            for index in range(counts[split_index]):
                sid=f"{config.get('sample_prefix','')}{family}_{split}_{index:03d}"
                for _ in range(10000):
                    attempts+=1
                    if family.startswith('q01'):
                        fr=config['neighborhoods'][family+'_fraction']
                        f=float(rng.uniform(*fr)); sr=config['neighborhoods']['q01_shape_s'][split_index]
                        raw={'f':f,'s':float(rng.uniform(*sr)),'delta':float(rng.uniform(*config['neighborhoods']['q01_delta']))}
                        p={'shape':'Q01','air_fraction':f,'raw':raw,'primitives':pcsel_primitives('Q01',raw)}
                        if certify_pcsel_clearance(p)<config['min_clearance']:continue
                        kind='analytic_pcsel_v1'
                    else:
                        intervals=config['neighborhoods']['circle_fraction'] if family=='circle' else (config['neighborhoods']['ellipse_fraction'],)*3
                        f=float(rng.uniform(*intervals[split_index]));angle=(0,0) if family=='circle' else config['neighborhoods']['ellipse_angle'][split_index]
                        p={'shape':family,'air_fraction':f,'center':[0.,0.],
                           'aspect_ratio':1. if family=='circle' else float(rng.uniform(*config['neighborhoods']['ellipse_aspect'])),
                           'angle_deg':0. if family=='circle' else float(rng.uniform(*angle))}
                        kind='analytic_single_hole_v1'
                    spec=build_full_cell_structure_spec(sample_id=sid,family=kind,material_kind='binary',payload=p,
                        epsilon_air=1.,epsilon_material=8.9,metadata={'pilot_family':family,'split':split,'seed':config['seed']})
                    try: mask=spec.rasterize((size,size)).astype(np.uint8)
                    except ValueError: continue
                    if abs(float((1-mask).mean())-f)>.015:continue
                    sig=geometry_fingerprint(mask)
                    if sig in fingerprints:continue
                    if any(old_split!=split and np.mean(mask!=old)<config['cross_split_hamming_min'] for old,old_split in zip(masks,splits)):continue
                    fingerprints.add(sig);break
                else:raise RuntimeError(f'Cannot sample {sid} with split and dedup constraints')
                masks.append(mask);records.append(json.dumps(spec.to_mapping(),sort_keys=True));ids.append(sid);families.append(family);splits.append(split)
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('xb') as f:
        np.savez_compressed(f,binary_mask=np.stack(masks),sample_id=np.array(ids),base_id=np.array(ids),family_id=np.array(families),split=np.array(splits),structure_json=np.array(records),seed=np.array(config['seed']))
    return {'count':len(ids),'attempts':attempts,'split_counts':{s:splits.count(s) for s in names},'cross_split_hamming_min':config['cross_split_hamming_min']}


def main():
    p=argparse.ArgumentParser();p.add_argument('--config',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    print(json.dumps(make_dataset(yaml.safe_load(a.config.read_text(encoding='utf8')),a.output),indent=2))

if __name__=='__main__':main()
