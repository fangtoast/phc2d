#!/usr/bin/env bash
# Run the frozen same-wavevector MPB development calibration.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_ROSTER:?}"
: "${PHC2D_OUTPUT:?}"
: "${SLURM_CPUS_PER_TASK:?}"
source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
python -u -m phc2d.workflows.physics.f_eigen_calibration \
  --roster "$PHC2D_ROSTER" --output "$PHC2D_OUTPUT" --workers "$SLURM_CPUS_PER_TASK"
