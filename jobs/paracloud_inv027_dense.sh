#!/usr/bin/env bash
# Refine a frozen mask/band pair once for all its target frequencies.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_INPUTS:?}"
: "${PHC2D_RESULTS:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
: "${SLURM_ARRAY_TASK_ID:?}"
source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
mapfile -t identity < <(python - "$PHC2D_INPUTS" "$SLURM_ARRAY_TASK_ID" <<'PY'
import hashlib, json, pathlib, sys
root, index = pathlib.Path(sys.argv[1]), int(sys.argv[2])
manifest = json.loads((root / 'manifest.json').read_text(encoding='utf8'))
row = manifest['candidates'][index]
if row['index'] != index or not row['frequencies']:
    raise ValueError('invalid shared refinement identity')
path = root / f'candidate_{index:04d}.npy'
if hashlib.sha256(path.read_bytes()).hexdigest() != row['file_sha256']:
    raise ValueError('refinement mask file hash mismatch')
print(path)
print(row['lower_band'])
print(row['frequencies'][0])
PY
)
[[ ${#identity[@]} == 3 ]] || exit 2
printf -v name 'candidate_%04d' "$SLURM_ARRAY_TASK_ID"
python -m phc2d.replay.generated_masks refine --mask "${identity[0]}" --output "$PHC2D_RESULTS/$name" \
  --lower-band "${identity[1]}" --frequency "${identity[2]}" --base-resolution 128 \
  --resolution-levels 160 192 --grid-sides 9 17 25 33 --fine-sampling-gate
