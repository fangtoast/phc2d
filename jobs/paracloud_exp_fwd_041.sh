#!/bin/bash -l
# One Slurm task owns one complete paired training arm.
set -euo pipefail
export PHC2D_ROOT="$PWD" PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
export MPLCONFIGDIR="${SLURM_TMPDIR:-/tmp}/phc041mpl-$SLURM_JOB_ID"
source "$PHC2D_ROOT/jobs/paracloud_gpu_common.sh"
echo "phase=$PHC2D_STAGE index=$SLURM_ARRAY_TASK_ID node=$SLURM_JOB_NODELIST"
exec python -u -m phc2d.workflows.forward.training_studies.band_pair_parallel "$PHC2D_SUITE" "$PHC2D_STAGE"
