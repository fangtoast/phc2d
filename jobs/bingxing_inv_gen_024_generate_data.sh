#!/usr/bin/env bash
set -euo pipefail

: "${PHC2D_ROOT:?Set isolated deployment root}"
: "${PHC2D_OUTPUT:?Set output dataset path}"
: "${PHC2D_EXPECTED_COMMIT:?Set deployed source commit}"

source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]] || { echo 'deployment mismatch' >&2; exit 2; }
mkdir -p "$(dirname "$PHC2D_OUTPUT")"
python -m phc2d.data.parametric_geometry \
  --output "$PHC2D_OUTPUT" \
  --seed "${PHC2D_SEED:-20261119}" \
  --bases-per-family "${PHC2D_BASES_PER_FAMILY:-2000}" \
  --views-per-base "${PHC2D_VIEWS_PER_BASE:-1}" \
  2>&1 | tee "${PHC2D_LOG_PATH:-${PHC2D_OUTPUT}.log}"
