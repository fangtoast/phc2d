#!/usr/bin/env bash
# Measure v51 generative baseline training and sampling on one GPU.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail

: "${PHC2D_ROOT:?}"
: "${PHC2D_ENV:?}"
: "${PHC2D_DATA:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
: "${PHC2D_MODELS:?}"
source /etc/profile.d/modules.sh
export PHC2D_DEFER_CUDA_CHECK_TO_RUNNER=1
source "$PHC2D_ROOT/jobs/paracloud_gpu_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
export PYTHONPATH="$PHC2D_ROOT/src:${PHC2D_RUNTIME_PYTHONPATH:-}"
mkdir -p "$PHC2D_OUTPUT"
nvidia-smi > "$PHC2D_OUTPUT/gpu.txt"
python -c "import torch; assert torch.cuda.is_available(); print(torch.__version__, torch.version.cuda, torch.cuda.get_device_name())" > "$PHC2D_OUTPUT/runtime.txt"
for model in $PHC2D_MODELS; do
  config="$PHC2D_OUTPUT/${model}.yaml"
  python - "$PHC2D_ROOT/configs/research/exp_inv_027_v51_${model}.yaml" "$config" <<'PY'
import sys, yaml
with open(sys.argv[1], encoding='utf8') as handle:
    config = yaml.safe_load(handle)
config['training']['steps'] = 500
config['training']['retain_steps'] = [500]
config['evaluation']['raw_candidates_per_condition'] = 2
with open(sys.argv[2], 'x', encoding='utf8') as handle:
    yaml.safe_dump(config, handle, sort_keys=False)
PY
  python -u -m phc2d.inverse.generative.verified_diffusion train --data "$PHC2D_DATA" --config "$config" --output "$PHC2D_OUTPUT/${model}_train" --seed 20262381 --device cuda
  cp "$PHC2D_OUTPUT/${model}_train/metrics.json" "$PHC2D_OUTPUT/${model}_training_metrics.json"
  python -u -m phc2d.inverse.generative.verified_diffusion train --data "$PHC2D_DATA" --config "$config" --output "$PHC2D_OUTPUT/${model}_train" --seed 20262381 --device cuda --resume
  /usr/bin/time -p python -u -m phc2d.inverse.generative.verified_diffusion generate --checkpoint "$PHC2D_OUTPUT/${model}_train/checkpoint_best.pt" --config "$config" --output "$PHC2D_OUTPUT/${model}_samples" --seed 20262401 --device cuda --batch-size 2
done
