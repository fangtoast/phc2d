#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_BASE:?}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
: "${PHC2D_EIGEN:?}"
: "${PHC2D_EIGEN_SHA:?}"
: "${PHC2D_FIXED:?}"
: "${PHC2D_QUERY:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
work="$PHC2D_BASE/nine_throughput_preflight_${SLURM_JOB_ID:?}"
mkdir "$work"
export PHC2D_WORK="$work"
"$PHC2D_PYTHON" - <<'PY'
import hashlib, json, os
from pathlib import Path
import numpy as np
root=Path(os.environ['PHC2D_BASE']);out=Path(os.environ['PHC2D_WORK'])
with np.load(root/'qry005_roster_preflight/geometry.npz',allow_pickle=False) as data:
    images=data['material_area_fraction_grid_64'][:8]
if len(images)!=8: raise ValueError('throughput preflight requires eight development structures')
p=out/'geometry.npz';np.savez_compressed(p,area=images)
rows=[{'cell':i,'image_index':i,'group':'preflight'} for i in range(len(images))]
(out/'roster.json').write_text(json.dumps({'geometry_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'rows':rows}))
PY
fixed_sha=$(sha256sum "$PHC2D_FIXED/model.pt" | cut -d ' ' -f 1)
query_sha=$(sha256sum "$PHC2D_QUERY/model.pt" | cut -d ' ' -f 1)
for item in fixed_grid query_grid query_gradient; do
  case "$item" in
    fixed_grid) model="$PHC2D_FIXED"; sha="$fixed_sha"; strategy=grid; extra=(--include-full-eigen);;
    query_grid) model="$PHC2D_QUERY"; sha="$query_sha"; strategy=grid; extra=();;
    *) model="$PHC2D_QUERY"; sha="$query_sha"; strategy=gradient; extra=();;
  esac
  start=$(date +%s)
  "$PHC2D_PYTHON" -u -m phc2d.query.nine_pair_batch \
    --roster "$work/roster.json" --geometry "$work/geometry.npz" \
    --model-dir "$model" --model-sha256 "$sha" --eigen-dir "$PHC2D_EIGEN" \
    --eigen-sha256 "$PHC2D_EIGEN_SHA" --reviewer-gate failed --strategy "$strategy" \
    --output "$work/$item" --budgets 16 32 64 "${extra[@]}"
  end=$(date +%s)
  printf '%s %s\n' "$item" "$((end-start))" >> "$work/wall_seconds.txt"
done
cat "$work/wall_seconds.txt"
