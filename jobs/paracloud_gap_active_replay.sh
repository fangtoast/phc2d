#!/usr/bin/env bash
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_DATA:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_STRATEGY:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
export PHC2D_GPU_PLATFORM=n56
source "$PHC2D_ROOT/jobs/paracloud_gpu_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
python -u -m phc2d.inverse.gap_active_replay --data "$PHC2D_DATA" \
  --output "$PHC2D_OUTPUT" --strategy "$PHC2D_STRATEGY" --device cuda
