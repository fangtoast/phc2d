#!/usr/bin/env bash
# Freeze completed sample batches and merge exact duplicate masks.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_ENV:?}"
: "${PHC2D_FORMAL:?}"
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

root = Path(os.environ['PHC2D_ROOT'])
formal = Path(os.environ['PHC2D_FORMAL'])
output = Path(os.environ['PHC2D_OUTPUT'])
output.mkdir(parents=True, exist_ok=False)
models = os.environ.get('PHC2D_MODELS', 'unet_pair unet_frequency').split()
if not models or any(model not in ('unet_pair', 'unet_frequency', 'dit', 'cvae', 'seam_dit') for model in models):
    raise ValueError('invalid frozen model roster')
tasks = [(model, seed, offset) for model in models
         for seed in (20262381, 20262382, 20262383) for offset in (0, 32)]
def make(task):
    model, seed, offset = task
    run = formal / model / f'seed_{seed}'
    target = output / 'batches' / model / f'seed_{seed}' / f'samples_{offset}'
    freeze(run / f'samples_{offset}', run / 'training/checkpoint_best.pt',
           root / f'configs/research/exp_inv_027_v51_{model}.yaml', target, shards=1)
    return target / 'pool'
with ThreadPoolExecutor(max_workers=6) as executor:
    pools = list(executor.map(make, tasks))
print(merge_pools(pools, output / 'merged', shards=16), flush=True)
PY
