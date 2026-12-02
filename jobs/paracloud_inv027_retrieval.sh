#!/usr/bin/env bash
# Freeze first-stage equal-budget retrieval controls in parallel.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_DEV_DATA:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
python - <<'PY'
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os
import yaml
from phc2d.inverse.generative.retrieval_baselines import freeze, retrieval_roster
from phc2d.workflows.inverse.conditional_generation.verified_replay import freeze_retrieval, merge_pools

root = Path(os.environ['PHC2D_ROOT'])
output = Path(os.environ['PHC2D_OUTPUT'])
output.mkdir(parents=True, exist_ok=False)
config = root / 'configs/research/exp_inv_027_v51_unet_frequency.yaml'
request_set = os.environ.get('PHC2D_REQUEST_SET', 'first')
with config.open(encoding='utf8') as handle:
    requests = retrieval_roster(yaml.safe_load(handle), request_set)
def make(item):
    index, entry = item
    band, frequency = entry['condition']['lower_band'], entry['condition']['frequency']
    source = output / f'request_{index:02d}'
    freeze(Path(os.environ['PHC2D_DEV_DATA']), source, source_manifest_sha256='5480d3d6ee23be2586962a58f8069b29fe4dcd6491332b41c02cb0594cc4f5df',
           geometry_sha256='6056615315a34ac4b67ca1b177a6a481fca76c03bfa2b42b8806c436c3ed00fd',
           lower_band=band, frequency=frequency, count=64, seed=entry['seed'])
    pools = []
    for method in ('retrieval', 'retrieval_warp'):
        target = output / f'frozen_{index:02d}_{method}'
        freeze_retrieval(source, config, target, method=method, shards=1, request_set=request_set)
        pools.append(target / 'pool')
    return pools
with ProcessPoolExecutor(max_workers=min(6, int(os.environ['SLURM_CPUS_PER_TASK']))) as executor:
    pools = [path for pair in executor.map(make, enumerate(requests)) for path in pair]
print(merge_pools(pools, output / 'merged', shards=16), flush=True)
PY
