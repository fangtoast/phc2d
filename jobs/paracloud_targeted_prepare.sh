#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_SELECTION:?}"
: "${PHC2D_SELECTION_SHA:?}"
: "${PHC2D_GEOMETRY_FIRST:?}"
: "${PHC2D_GEOMETRY_SECOND:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
exec "$PHC2D_PYTHON" -u -m phc2d.query.targeted_inputs \
  --selection "$PHC2D_SELECTION" --selection-sha256 "$PHC2D_SELECTION_SHA" \
  --geometries "$PHC2D_GEOMETRY_FIRST" "$PHC2D_GEOMETRY_SECOND" --output "$PHC2D_OUTPUT"
