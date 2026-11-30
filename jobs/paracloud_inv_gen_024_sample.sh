#!/usr/bin/env bash
set -euo pipefail

: "${PHC2D_ROOT:?Set isolated deployment root}"
: "${PHC2D_INV_GEN_CHECKPOINT:?Set checkpoint path}"
: "${PHC2D_INV_GEN_OUTPUT:?Set unique output directory}"
: "${PHC2D_INV_GEN_GUIDANCE:?Set plain or pwe guidance}"
: "${PHC2D_EXPECTED_COMMIT:?Set deployed source commit}"

default_env="${PHC2D_ENV:-/data/run01/scxl892/envs/phc2d_gpu_cu128}"
if [[ -x "$default_env/bin/python" ]]; then
  export PHC2D_ENV="$default_env"
  source "$PHC2D_ROOT/jobs/paracloud_gpu_common.sh"
else
  : "${PHC2D_RUNTIME_PYTHONPATH:?Set deployed runtime package directories}"
  PHC2D_PYTHON="${PHC2D_PYTHON:-python3}"
  module purge >/dev/null 2>&1 || true
  module load "${PHC2D_CUDA_MODULE:-cuda/12.8}"
  export PATH="$PHC2D_RUNTIME_PYTHONPATH/bin:$PATH"
  export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_PYTHONPATH"
  runtime_library_paths=()
  IFS=':' read -r -a runtime_roots <<< "$PHC2D_RUNTIME_PYTHONPATH"
  for runtime_root in "${runtime_roots[@]}"; do
    [[ -d "$runtime_root/torch/lib" ]] && runtime_library_paths+=("$runtime_root/torch/lib")
    while IFS= read -r library_path; do
      runtime_library_paths+=("$library_path")
    done < <(find "$runtime_root" -mindepth 2 -maxdepth 3 -type d -name lib -print)
  done
  if (( ${#runtime_library_paths[@]} )); then
    export LD_LIBRARY_PATH="$(IFS=:; echo "${runtime_library_paths[*]}"):${LD_LIBRARY_PATH:-}"
  fi
  export PHC2D_LIGHT_IMPORT=1
  export PHC2D_DEPLOYED_GIT_COMMIT="$(tr -d '[:space:]' < "$PHC2D_ROOT/DEPLOYED_GIT_COMMIT")"
fi
export PHC2D_LIGHT_IMPORT="${PHC2D_LIGHT_IMPORT:-1}"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]] || { echo 'deployment mismatch' >&2; exit 2; }

mkdir -p "$PHC2D_INV_GEN_OUTPUT"
export PHC2D_INV_GEN_OUTPUT
read -r -a sample_pairs <<< "${PHC2D_SAMPLE_PAIRS:-2 3 4}"
read -r -a sample_targets <<< "${PHC2D_SAMPLE_TARGET_FREQUENCIES:-0.47 0.52 0.57}"
trajectory_flag=()
[[ "${PHC2D_SAVE_TRAJECTORY:-0}" == "1" ]] && trajectory_flag+=(--save-trajectory)
"${PHC2D_PYTHON:-python3}" -m phc2d.inverse.generative.checkpoint_sampling \
  --checkpoint "$PHC2D_INV_GEN_CHECKPOINT" \
  --output "$PHC2D_INV_GEN_OUTPUT" \
  --pairs "${sample_pairs[@]}" \
  --target-frequencies "${sample_targets[@]}" \
  --count "${PHC2D_SAMPLE_COUNT:-8}" \
  --batch-size "${PHC2D_SAMPLE_BATCH_SIZE:-8}" \
  --seed "${PHC2D_SAMPLE_SEED:-20261120}" \
  --device "${PHC2D_SAMPLE_DEVICE:-cuda}" \
  --guidance "$PHC2D_INV_GEN_GUIDANCE" \
  --target-gap "${PHC2D_TARGET_GAP:-0.0}" \
  --pwe-step-size "${PHC2D_PWE_STEP_SIZE:-0.01}" \
  "${trajectory_flag[@]}" \
  2>&1 | tee "$PHC2D_INV_GEN_OUTPUT/run.log"
