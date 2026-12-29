#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_BASE:?}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
exec "$PHC2D_PYTHON" -u -m phc2d.query.frequency_probe_summary \
  --seed-dirs "$PHC2D_BASE/qry003_probe_seed0" "$PHC2D_BASE/qry003_probe_seed1" "$PHC2D_BASE/qry003_probe_seed2" \
  --output "$PHC2D_BASE/qry003_probe_summary.json"
