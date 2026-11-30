#!/usr/bin/env bash
# Execute six disjoint frozen EXP-INV-022 target groups on an M9 allocation.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail
: "${PHC2D_ROOT:?Frozen deployed checkout is required}"
: "${PHC2D_WORK:?Frozen input and unique output directory are required}"
: "${SLURM_CPUS_PER_TASK:?Allocated CPU count is required}"
test "$SLURM_CPUS_PER_TASK" -ge 6
source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
python -u -m phc2d.workflows.inverse.conditional_generation.band_replay \
  --inputs "$PHC2D_WORK/inputs" --output "$PHC2D_WORK/replay" \
  --targets "$PHC2D_WORK/targets.json" --protocol "$PHC2D_WORK/protocol.json" \
  --pairs 4 5 6 7 8 9 --workers 6
