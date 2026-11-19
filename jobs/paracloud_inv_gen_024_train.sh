#!/usr/bin/env bash
set -euo pipefail

: "${PHC2D_ROOT:?Set isolated deployment root}"
: "${PHC2D_INV_GEN_CONFIG:?Set resolved training config}"
: "${PHC2D_INV_GEN_OUTPUT:?Set unique output directory}"
: "${PHC2D_EXPECTED_COMMIT:?Set deployed source commit}"

export PHC2D_GPU_PLATFORM=n56
default_env="${PHC2D_ENV:-/data/run01/scxl892/envs/phc2d_gpu_cu128}"
if [[ -x "$default_env/bin/python" ]]; then
  export PHC2D_ENV="$default_env"
  source "$PHC2D_ROOT/jobs/paracloud_gpu_common.sh"
else
  : "${PHC2D_RUNTIME_PYTHONPATH:?Set a deployed runtime package directory when PHC2D_ENV is unavailable}"
  PHC2D_PYTHON="${PHC2D_PYTHON:-python3}"
  module purge >/dev/null 2>&1 || true
  module load "${PHC2D_CUDA_MODULE:-cuda/12.8}"
  export PATH="$PHC2D_RUNTIME_PYTHONPATH/bin:$PATH"
  export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_PYTHONPATH"
  runtime_library_paths=()
  IFS=':' read -r -a runtime_roots <<< "$PHC2D_RUNTIME_PYTHONPATH"
  for runtime_root in "${runtime_roots[@]}"; do
    [[ -d "$runtime_root/torch/lib" ]] && runtime_library_paths+=("$runtime_root/torch/lib")
    if [[ -d "$runtime_root/nvidia" ]]; then
      while IFS= read -r library_path; do
        runtime_library_paths+=("$library_path")
      done < <(find "$runtime_root/nvidia" -mindepth 2 -maxdepth 3 -type d -name lib -print)
    fi
  done
  if (( ${#runtime_library_paths[@]} )); then
    export LD_LIBRARY_PATH="$(IFS=:; echo "${runtime_library_paths[*]}"):${LD_LIBRARY_PATH:-}"
  fi
  export PHC2D_LIGHT_IMPORT=1
  export PHC2D_CLUSTER_ID="paracloud_n56"
  export PHC2D_DEPLOYED_GIT_COMMIT="$(tr -d '[:space:]' < "$PHC2D_ROOT/DEPLOYED_GIT_COMMIT")"
  cd "$PHC2D_ROOT"
  "$PHC2D_PYTHON" -c "import torch; assert torch.cuda.is_available(); print('CUDA:', torch.__version__, torch.version.cuda, torch.cuda.get_device_name(0))"
fi
export PHC2D_LIGHT_IMPORT="${PHC2D_LIGHT_IMPORT:-1}"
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
"${PHC2D_PYTHON:-python}" -m phc2d.inverse.generative_train --config "$PHC2D_INV_GEN_CONFIG" \
  2>&1 | tee "$PHC2D_INV_GEN_OUTPUT/run.log"
