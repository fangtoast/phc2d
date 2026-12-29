#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_DATA:?}"
: "${PHC2D_ROSTER:?}"
: "${PHC2D_MODEL:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_POINTS:?}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
options=()
if [[ "${PHC2D_SLOPES:-0}" == 1 ]]; then options+=(--with-slopes); fi
if [[ -n "${PHC2D_LIMIT:-}" ]]; then options+=(--limit "$PHC2D_LIMIT"); fi
exec "$PHC2D_PYTHON" -u -m phc2d.query.f_eigen_supervision \
  --data "$PHC2D_DATA" --roster "$PHC2D_ROSTER" --model "$PHC2D_MODEL" \
  --output "$PHC2D_OUTPUT" --points-per-structure "$PHC2D_POINTS" "${options[@]}"
