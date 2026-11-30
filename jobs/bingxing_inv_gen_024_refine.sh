#!/usr/bin/env bash
set -euo pipefail

: "${PHC2D_ROOT:?}"
: "${PHC2D_MASK:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"

source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]] || exit 2
mkdir -p "$PHC2D_OUTPUT"
python -m phc2d.replay.generated_masks refine --mask "$PHC2D_MASK" \
  --output "$PHC2D_OUTPUT" --lower-band 4 --frequency 0.57 \
  --base-resolution 64 --resolution-levels 96 128 --grid-sides 9 17 25 \
  2>&1 | tee "${PHC2D_LOG_PATH:-${PHC2D_OUTPUT}.log}"
