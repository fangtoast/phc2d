#!/usr/bin/env bash
# Sample the frozen main/reserved roster from an already selected checkpoint.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_ENV:?}"
: "${PHC2D_CONFIG:?}"
: "${PHC2D_CHECKPOINT:?}"
: "${PHC2D_CHECKPOINT_SHA256:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
source /etc/profile.d/modules.sh
export PHC2D_DEFER_CUDA_CHECK_TO_RUNNER=1
source "$PHC2D_ROOT/jobs/paracloud_gpu_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
export PYTHONPATH="$PHC2D_ROOT/src:${PHC2D_RUNTIME_PYTHONPATH:-}"
printf '%s  %s\n' "$PHC2D_CHECKPOINT_SHA256" "$PHC2D_CHECKPOINT" | sha256sum -c
python - <<'PY'
import json, os, time
from pathlib import Path
import yaml
from phc2d.inverse.generative.verified_diffusion import generate
config_path = Path(os.environ['PHC2D_CONFIG'])
with config_path.open(encoding='utf8') as handle:
    config = yaml.safe_load(handle)
conditions = config['evaluation']['main_requests'] + config['evaluation']['reserved_requests']
if len(conditions) != 25:
    raise ValueError('frozen main and reserved roster must contain 25 requests')
root = Path(os.environ['PHC2D_OUTPUT'])
root.mkdir(parents=True, exist_ok=False)
for offset in (0, 32):
    started = time.monotonic()
    generate(Path(os.environ['PHC2D_CHECKPOINT']), root / f'samples_{offset}', conditions=conditions,
             count=32, seed=20262401, device='cuda', batch_size=16, expected_config=config, noise_offset=offset)
    (root / f'samples_{offset}.time.json').write_text(json.dumps({'elapsed_s': time.monotonic() - started}), encoding='utf8')
PY
