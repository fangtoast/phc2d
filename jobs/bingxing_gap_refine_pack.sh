#!/usr/bin/env bash
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_INPUTS:?}"
: "${PHC2D_RESULTS:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
: "${PHC2D_START:?}"
: "${PHC2D_STOP:?}"
: "${PHC2D_LOWER_BAND:?}"
: "${PHC2D_FREQUENCY:?}"
: "${SLURM_CPUS_PER_TASK:?}"
source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
python -u -m phc2d.workflows.inverse.active_learning.refinement_batch --inputs "$PHC2D_INPUTS" \
  --output "$PHC2D_RESULTS" --start "$PHC2D_START" --stop "$PHC2D_STOP" \
  --workers "$SLURM_CPUS_PER_TASK" --lower-band "$PHC2D_LOWER_BAND" --frequency "$PHC2D_FREQUENCY"
