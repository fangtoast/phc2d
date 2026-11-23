#!/usr/bin/env bash
set -euo pipefail

: "${PHC2D_ROOT:?Set deployment root}"
: "${PHC2D_INPUT:?Set candidate pool}" 
: "${PHC2D_OUTPUT:?Set output directory}"
: "${PHC2D_EXPECTED_COMMIT:?Set deployed source commit}"
: "${PHC2D_LOWER_BAND:?Set lower band}"
: "${PHC2D_FREQUENCY:?Set target frequency}"

source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]] || { echo 'deployment mismatch' >&2; exit 2; }
mkdir -p "$PHC2D_OUTPUT"
workers="${PHC2D_WORKERS:-1}"
python -m phc2d.inverse.generative_mpb coarse --input "$PHC2D_INPUT" \
  --output "$PHC2D_OUTPUT" --workers "$workers" \
  --lower-band "$PHC2D_LOWER_BAND" --frequency "$PHC2D_FREQUENCY" \
  --grid-side "${PHC2D_GRID_SIDE:-9}" \
  2>&1 | tee "${PHC2D_LOG_PATH:-${PHC2D_OUTPUT}.log}"
