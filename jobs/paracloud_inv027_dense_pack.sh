#!/usr/bin/env bash
# Run a shard of frozen mask/band refinements concurrently in one allocation.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_INPUTS:?}"
: "${PHC2D_RESULTS:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
: "${PHC2D_MANIFEST_SHA256:?}"
: "${PHC2D_SHARDS:?}"
: "${SLURM_ARRAY_TASK_ID:?}"
: "${SLURM_CPUS_PER_TASK:?}"
source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
printf '%s  %s\n' "$PHC2D_MANIFEST_SHA256" "$PHC2D_INPUTS/manifest.json" | sha256sum -c
mapfile -t bounds < <(python - "$PHC2D_INPUTS/manifest.json" "$PHC2D_SHARDS" "$SLURM_ARRAY_TASK_ID" <<'PY'
import json, sys
with open(sys.argv[1], encoding='utf8') as handle:
    n = len(json.load(handle)['candidates'])
shards, index = int(sys.argv[2]), int(sys.argv[3])
if not 1 <= shards <= n or not 0 <= index < shards:
    raise ValueError('invalid dense shard identity')
size, extra = divmod(n, shards)
start = index * size + min(index, extra)
print(start)
print(start + size + (index < extra))
PY
)
[[ ${#bounds[@]} == 2 ]] || exit 2
python -u -m phc2d.workflows.inverse.active_learning.refinement_batch --inputs "$PHC2D_INPUTS" \
  --output "$PHC2D_RESULTS" --start "${bounds[0]}" --stop "${bounds[1]}" --workers "$SLURM_CPUS_PER_TASK"
