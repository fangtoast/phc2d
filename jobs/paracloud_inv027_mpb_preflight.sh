#!/usr/bin/env bash
# Measure 16 coarse masks and four independent dense refinements on M9.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_INPUTS:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
mkdir -p "$PHC2D_OUTPUT"
/usr/bin/time -v -o "$PHC2D_OUTPUT/coarse.time" python -m phc2d.replay.generated_masks coarse \
  --input "$PHC2D_INPUTS/coarse.npz" --output "$PHC2D_OUTPUT/coarse" --workers 16 --lower-band 4 --frequency 0.57 --grid-side 9
pids=()
for i in 0 1 2 3; do
  printf -v candidate 'candidate_%04d' "$i"
  /usr/bin/time -v -o "$PHC2D_OUTPUT/$candidate.time" python -m phc2d.replay.generated_masks refine \
    --mask "$PHC2D_INPUTS/$candidate.npy" --output "$PHC2D_OUTPUT/$candidate" --lower-band 4 --frequency 0.57 \
    --base-resolution 128 --resolution-levels 160 192 --grid-sides 9 17 25 33 --fine-sampling-gate &
  pids+=("$!")
done
status=0
for pid in "${pids[@]}"; do
  wait "$pid" || status=1
done
exit "$status"
