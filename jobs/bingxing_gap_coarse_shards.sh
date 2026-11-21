#!/usr/bin/env bash
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_INPUTS:?}"
: "${PHC2D_RESULTS:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
: "${SLURM_ARRAY_TASK_ID:?}"
source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
printf -v shard 'shard_%02d' "$SLURM_ARRAY_TASK_ID"
python -u -m phc2d.inverse.generative_mpb coarse --input "$PHC2D_INPUTS/$shard.npz" \
  --output "$PHC2D_RESULTS/$shard" --workers "$SLURM_CPUS_PER_TASK" \
  --lower-band 3 --frequency 0.46 --grid-side 9
