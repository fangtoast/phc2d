#!/usr/bin/env bash
# Coarse-score a frozen shard without opening reserved-frequency results.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_INPUTS:?}"
: "${PHC2D_RESULTS:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
: "${PHC2D_MANIFEST_SHA256:?}"
: "${SLURM_ARRAY_TASK_ID:?}"
: "${SLURM_CPUS_PER_TASK:?}"
source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
printf '%s  %s\n' "$PHC2D_MANIFEST_SHA256" "$PHC2D_INPUTS/manifest.json" | sha256sum -c
printf -v shard 'shard_%02d' "$SLURM_ARRAY_TASK_ID"
expected="$(python - "$PHC2D_INPUTS/manifest.json" "$SLURM_ARRAY_TASK_ID" <<'PY'
import json, sys
with open(sys.argv[1], encoding='utf8') as handle:
    rows = json.load(handle)['shards']
index = int(sys.argv[2])
if index >= len(rows) or rows[index]['index'] != index:
    raise ValueError('coarse shard identity mismatch')
print(rows[index]['sha256'])
PY
)"
printf '%s  %s\n' "$expected" "$PHC2D_INPUTS/$shard.npz" | sha256sum -c
python -u -m phc2d.replay.generated_masks coarse --input "$PHC2D_INPUTS/$shard.npz" \
  --output "$PHC2D_RESULTS/$shard" --workers "$SLURM_CPUS_PER_TASK" \
  --lower-band 3 --frequency 0.44 --grid-side 9
