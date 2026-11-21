#!/usr/bin/env bash
# One physical refinement per array task with an immutable candidate manifest.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_INPUTS:?}"
: "${PHC2D_RESULTS:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
: "${SLURM_ARRAY_TASK_ID:?}"
lower_band="${PHC2D_LOWER_BAND:-7}"
frequency="${PHC2D_FREQUENCY:-0.57}"
source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
printf -v candidate 'candidate_%04d' "$SLURM_ARRAY_TASK_ID"
python -m phc2d.inverse.generative_mpb refine \
  --mask "$PHC2D_INPUTS/$candidate.npy" --output "$PHC2D_RESULTS/$candidate" \
  --lower-band "$lower_band" --frequency "$frequency" --base-resolution 128 \
  --resolution-levels 160 192 --grid-sides 9 17 25 33 --fine-sampling-gate
