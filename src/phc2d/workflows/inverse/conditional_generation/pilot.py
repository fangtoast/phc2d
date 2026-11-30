"""Physical labels and conditional DDPM pilot orchestration.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.replay.generated_masks import solver_config,gap_record
from phc2d.solvers.full_cell import solve_bands_for_periodic_binary_grid_mpb
from phc2d.solvers.mpb_parallel import MPBWorkerJob, MPBParallelConfig, run_mpb_worker_jobs


def label_masks(dataset, output, workers, lower_band, frequency):
    dataset=Path(dataset);output=Path(output);output.mkdir(parents=True,exist_ok=True)
    identity={'dataset_sha256':hashlib.sha256(dataset.read_bytes()).hexdigest(),'lower_band':lower_band,'frequency':frequency,'resolution':64,'grid_side':9,'bands':10,'workers':workers,'solver':'hard_binary_grid_mpb'}
    path=output/'identity.json'
    if path.exists():
        if json.loads(path.read_text())!=identity:raise ValueError('label identity mismatch')
    elif any(output.iterdir()):raise ValueError('nonempty output without identity')
    else:path.write_text(json.dumps(identity,indent=2))
    with np.load(dataset) as d:
        masks=d['binary_mask'];ids=d['sample_id'];splits=d['split'];families=d['family_id']
    points,_=build_full_bz_grid(9);cfg=solver_config(64)
    jobs=[MPBWorkerJob(sample_id=str(ids[i]),sample_index=i,split=str(splits[i]),rho=m,solver_input=m,k_points=points,solver_config=cfg) for i,m in enumerate(masks)]
    rows,summary=run_mpb_worker_jobs(jobs,config=MPBParallelConfig(workers=workers,min_workers=1,max_workers=workers,fail_fast=False),shard_dir=output/'shards',solver_fn=solve_bands_for_periodic_binary_grid_mpb)
    labels=[]
    for item in rows:
        row=item.shard_payload();row['family_id']=str(families[item.sample_index]);
        if item.bands is not None:row['gap']=gap_record(item.bands,lower_band,frequency)
        labels.append(row)
    (output/'labels.json').write_text(json.dumps(labels,indent=2));(output/'summary.json').write_text(json.dumps(summary,indent=2));return summary


def main():
    p=argparse.ArgumentParser();p.add_argument('--dataset',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--workers',type=int,default=1);p.add_argument('--lower-band',type=int,required=True);p.add_argument('--frequency',type=float,required=True);a=p.parse_args()
    print(json.dumps(label_masks(a.dataset,a.output,a.workers,a.lower_band,a.frequency),indent=2))

if __name__=='__main__':main()
