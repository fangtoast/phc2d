#!/usr/bin/env bash
# Freeze remote diffusion candidates, then replay disjoint band-pair groups.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail

: "${PHC2D_ROOT:?Frozen deployed checkout is required}"
: "${PHC2D_WORK:?Frozen input and unique output directory are required}"
: "${PHC2D_DATASET:?Final geometry dataset is required}"
: "${PHC2D_PAIRS:?Colon-separated lower-band indices are required}"
: "${PHC2D_REFINE_LIMIT:=2}"
: "${SLURM_CPUS_PER_TASK:?Allocated CPU count is required}"
test "$SLURM_CPUS_PER_TASK" -ge 6
source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"

adapter="$PHC2D_WORK/training_adapter.npz"
python - "$PHC2D_DATASET" "$adapter" <<'PY'
import sys
import numpy as np
from pathlib import Path
source, destination = map(Path, sys.argv[1:])
with np.load(source) as data:
    masks = np.asarray(data["binary_mask"], dtype=np.uint8)
    split = np.asarray(data["split"])
np.savez_compressed(destination, binary_mask=masks,
                    idx_train=np.flatnonzero(split == "train"))
PY

pairs="${PHC2D_PAIRS//:/ }"
pairs="${pairs//,/ }"
for pair in $pairs; do
  source="$PHC2D_WORK/inputs/b${pair}_b$((pair + 1))/samples.npz"
  selection="$PHC2D_WORK/inputs/b${pair}_b$((pair + 1))/selection"
  python -m phc2d.inverse.generative.mask_selection \
    --source "$source" --training-data "$adapter" --output "$selection" \
    --budget 16 --min-component-pixels 4
  cp "$selection/selected.npz" "${PHC2D_WORK}/inputs/b${pair}_b$((pair + 1))/selected.npz"
done

python -u -m phc2d.workflows.inverse.conditional_generation.band_replay \
  --inputs "$PHC2D_WORK/inputs" --output "$PHC2D_WORK/replay" \
  --targets "$PHC2D_WORK/targets.json" --protocol "$PHC2D_WORK/protocol.json" \
  --pairs $pairs --workers 6 --refine-limit "$PHC2D_REFINE_LIMIT"
