#!/usr/bin/env bash
set -euo pipefail

: "${PHC2D_ROOT:?Set isolated deployment root}"
: "${PHC2D_DATASET:?Set immutable generated dataset}"
: "${PHC2D_OUTPUT:?Set unique MPB output directory}"
: "${PHC2D_EXPECTED_COMMIT:?Set deployed source commit}"
: "${PHC2D_PER_FAMILY:?Set number of base structures per family}"
: "${SLURM_CPUS_PER_TASK:?Set allocated CPU count}"
: "${SLURM_MEM_PER_NODE:?Set allocated node memory}"

source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]] || { echo 'deployment mismatch' >&2; exit 2; }
mkdir -p "$PHC2D_OUTPUT"
workers="${PHC2D_WORKERS:-1}"
if (( workers < 1 || workers > SLURM_CPUS_PER_TASK )); then
  echo 'PHC2D_WORKERS must be within the allocated CPU count' >&2
  exit 2
fi
if (( workers > 1 )); then
  : "${PHC2D_WORKER_MEMORY_MIB:?Measured per-worker memory budget is required}"
  : "${PHC2D_SETUP_RESERVE_MIB:?Measured setup reserve is required}"
fi
python -m phc2d.replay.generated_masks labels --dataset "$PHC2D_DATASET" \
  --output "$PHC2D_OUTPUT" --workers "$workers" --per-family "$PHC2D_PER_FAMILY" \
  --lower-band "${PHC2D_LOWER_BAND:-4}" --frequency "${PHC2D_FREQUENCY:-0.57}" \
  2>&1 | tee "${PHC2D_LOG_PATH:-${PHC2D_OUTPUT}.log}"
