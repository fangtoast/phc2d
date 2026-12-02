#!/usr/bin/env bash
# Freeze all main and reserved samples without running physical evaluation.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_ENV:?}"
: "${PHC2D_FORMAL:?}"
: "${PHC2D_ROSTER:?}"
: "${PHC2D_MODEL:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
source /etc/profile.d/modules.sh
export PHC2D_DEFER_CUDA_CHECK_TO_RUNNER=1
source "$PHC2D_ROOT/jobs/paracloud_gpu_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
export PYTHONPATH="$PHC2D_ROOT/src:${PHC2D_RUNTIME_PYTHONPATH:-}"
python - <<'PY'
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
from phc2d.workflows.inverse.conditional_generation.verified_replay import freeze, merge_pools

model = os.environ['PHC2D_MODEL']
if model not in ('unet_frequency', 'seam_dit'):
    raise ValueError('invalid full-comparison model')
root = Path(os.environ['PHC2D_ROOT'])
formal = Path(os.environ['PHC2D_FORMAL'])
roster = Path(os.environ['PHC2D_ROSTER'])
output = Path(os.environ['PHC2D_OUTPUT'])
suffix = os.environ.get('PHC2D_ROSTER_SUFFIX', '')
request_set = os.environ.get('PHC2D_REQUEST_SET', 'all')
if request_set not in ('main', 'reserved', 'all'):
    raise ValueError('invalid frozen roster partition')
output.mkdir(parents=True, exist_ok=False)
tasks = [(seed, offset) for seed in (20262381, 20262382, 20262383) for offset in (0, 32)]
def make(task):
    seed, offset = task
    target = output / 'batches' / f'seed_{seed}' / f'samples_{offset}'
    freeze(roster / f'seed_{seed}{suffix}' / f'samples_{offset}',
           formal / f'seed_{seed}' / 'training/checkpoint_best.pt',
           root / f'configs/research/exp_inv_027_v51_{model}.yaml', target, shards=1, request_set=request_set)
    return target / 'pool'
with ThreadPoolExecutor(max_workers=6) as executor:
    pools = list(executor.map(make, tasks))
print(merge_pools(pools, output / 'merged', shards=16), flush=True)
PY
