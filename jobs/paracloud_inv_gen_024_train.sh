#!/usr/bin/env bash
set -euo pipefail

: "${PHC2D_ROOT:?Set isolated deployment root}"
: "${PHC2D_INV_GEN_CONFIG:?Set resolved training config}"
: "${PHC2D_INV_GEN_OUTPUT:?Set unique output directory}"
: "${PHC2D_EXPECTED_COMMIT:?Set deployed source commit}"

export PHC2D_GPU_PLATFORM=n56
source "$PHC2D_ROOT/jobs/paracloud_gpu_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]] || { echo 'deployment mismatch' >&2; exit 2; }

mkdir -p "$PHC2D_INV_GEN_OUTPUT"
profile="$PHC2D_INV_GEN_OUTPUT/gpu_profile.csv"
if command -v nvidia-smi >/dev/null 2>&1; then
  nvidia-smi --query-gpu=timestamp,index,uuid,name,utilization.gpu,memory.used,memory.total,power.draw,temperature.gpu \
    --format=csv,noheader -l 10 > "$profile" &
  monitor_pid=$!
else
  monitor_pid=''
fi
cleanup() { if [[ -n "$monitor_pid" ]]; then kill "$monitor_pid" >/dev/null 2>&1 || true; fi; }
trap cleanup EXIT

export PHC2D_INV_GEN_OUTPUT
python -m phc2d.inverse.generative_train --config "$PHC2D_INV_GEN_CONFIG" \
  2>&1 | tee "$PHC2D_INV_GEN_OUTPUT/run.log"
