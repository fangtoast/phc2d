#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_CONFIG:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_HEAD:?}"
: "${PHC2D_SEED:?}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
if [[ -n "${PHC2D_GUARD_ROOT:-}" ]]; then
  "$PHC2D_PYTHON" - <<'PY'
import json, os
from pathlib import Path
root = Path(os.environ['PHC2D_GUARD_ROOT'])
rows = [json.loads((root / f'{head}_seed0' / 'results.json').read_text()) for head in ('dense', 'k_conditioned')]
assert all(r['epochs_completed'] == r['requested_epochs'] == 300 and not r['test_labels_loaded'] for r in rows)
assert rows[0]['initial_backbone_sha256'] == rows[1]['initial_backbone_sha256']
assert rows[0]['dataset_sha256'] == rows[1]['dataset_sha256']
print('Paired seed-zero completion and initialization verified', flush=True)
PY
fi
resume_args=()
if [[ "${PHC2D_RESUME:-0}" == 1 ]]; then resume_args=(--resume); fi
exec "$PHC2D_PYTHON" -u -m phc2d.query.paired_full_cell_training \
  --config "$PHC2D_CONFIG" --head "$PHC2D_HEAD" --seed "$PHC2D_SEED" \
  --output "$PHC2D_OUTPUT" "${resume_args[@]}"
