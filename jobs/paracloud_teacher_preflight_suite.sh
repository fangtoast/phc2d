#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_DATA:?}"
: "${PHC2D_ROSTER:?}"
: "${PHC2D_MODELS:?}"
: "${PHC2D_AUDIT:?}"
: "${PHC2D_OUTPUT_ROOT:?}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
"$PHC2D_PYTHON" - <<'PY'
import json, os
from collections import Counter
rows = json.load(open(os.environ['PHC2D_AUDIT']))
counts = Counter(r['model'] for r in rows if r.get('max_g2') == 32 and not r.get('status'))
assert len(counts) == 4 and set(counts.values()) == {9}, counts
PY
"$PHC2D_PYTHON" -u -m phc2d.query.teacher_selection \
  --input "$PHC2D_AUDIT" --output "$PHC2D_OUTPUT_ROOT/teacher-selection.json"
teacher=$("$PHC2D_PYTHON" -c 'import json,sys; print(json.load(open(sys.argv[1]))["selected"]["model"])' "$PHC2D_OUTPUT_ROOT/teacher-selection.json")
for setting in slopes8 frequency8 frequency16 frequency32 frequency64; do
  options=()
  if [[ "$setting" == slopes8 ]]; then options+=(--with-slopes); fi
  points="${setting//[!0-9]/}"
  "$PHC2D_PYTHON" -u -m phc2d.query.f_eigen_supervision \
    --data "$PHC2D_DATA" --roster "$PHC2D_ROSTER" --model "$PHC2D_MODELS/$teacher" \
    --output "$PHC2D_OUTPUT_ROOT/$setting" --points-per-structure "$points" --limit 16 "${options[@]}"
done
