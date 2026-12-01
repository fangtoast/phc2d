#!/usr/bin/env bash
# Run one frozen EXP-INV-027 model/seed and generate two independent batches.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_ENV:?}"
: "${PHC2D_DATA:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_PLAN_DIR:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
: "${PHC2D_MODEL:?}"
: "${SLURM_ARRAY_TASK_ID:?}"
source /etc/profile.d/modules.sh
export PHC2D_DEFER_CUDA_CHECK_TO_RUNNER=1
source "$PHC2D_ROOT/jobs/paracloud_gpu_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
export PYTHONPATH="$PHC2D_ROOT/src:${PHC2D_RUNTIME_PYTHONPATH:-}"
seeds=(20262381 20262382 20262383)
index="$SLURM_ARRAY_TASK_ID"
model="$PHC2D_MODEL"
if [[ "$model" == unet_ab ]]; then
  (( index < 6 )) || exit 2
  if (( index < 3 )); then model=unet_pair; else model=unet_frequency; index=$((index - 3)); fi
else
  (( index < 3 )) || exit 2
fi
seed="${seeds[$index]}"
plan="$PHC2D_PLAN_DIR/seed_${seed}.npz"
(cd "$PHC2D_PLAN_DIR" && sha256sum -c "seed_${seed}.sha256")
digest="$(sha256sum "$plan" | awk '{print $1}')"
config="$PHC2D_ROOT/configs/research/exp_inv_027_v51_${model}.yaml"
python - "$PHC2D_PLAN_DIR/seed_${seed}.audit.json" "$config" "$digest" "$seed" <<'PY'
import json, sys, yaml
with open(sys.argv[1], encoding='utf8') as handle:
    audit = json.load(handle)
with open(sys.argv[2], encoding='utf8') as handle:
    training = yaml.safe_load(handle)['training']
if (audit['condition_plan_sha256'] != sys.argv[3] or audit['seed'] != int(sys.argv[4])
        or audit['splits']['train']['count'] != training['steps'] * training['batch_size']
        or audit['splits']['validation']['count'] != training['validation_count']
        or any(n <= 0 for n in audit['splits']['train']['pair_counts'])):
    raise ValueError('condition plan audit does not match the formal run')
PY
run="$PHC2D_OUTPUT/${model}/seed_${seed}"
mkdir -p "$run"
python -u -m phc2d.inverse.generative.verified_diffusion train --data "$PHC2D_DATA" --config "$config" \
  --output "$run/training" --seed "$seed" --device cuda --condition-plan "$plan" --condition-plan-sha256 "$digest"
for offset in 0 32; do
  /usr/bin/time -p -o "$run/sampling_${offset}.time" python -u -m phc2d.inverse.generative.verified_diffusion generate --checkpoint "$run/training/checkpoint_best.pt" \
    --config "$config" --output "$run/samples_${offset}" --seed 20262401 --device cuda --batch-size 16 --noise-offset "$offset"
done
