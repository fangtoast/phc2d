#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_BASE:?}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
: "${PHC2D_FIXED:?}"
: "${PHC2D_QUERY:?}"
: "${PHC2D_GUIDED:?}"
: "${PHC2D_FIXED_SHA:?}"
: "${PHC2D_QUERY_SHA:?}"
: "${PHC2D_GUIDED_SHA:?}"
: "${PHC2D_EIGEN:?}"
: "${PHC2D_EIGEN_SHA:?}"
: "${PHC2D_PROTOCOL_SHA:?}"
: "${PHC2D_OUTPUT:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
exec "$PHC2D_PYTHON" -u -m phc2d.query.nine_pair_timing \
  --roster "$PHC2D_BASE/qry006_timing_roster.json" \
  --geometry "$PHC2D_BASE/qry006_prediction_inputs/geometry.npz" \
  --protocol "$PHC2D_BASE/qry006_protocol.json" --protocol-sha256 "$PHC2D_PROTOCOL_SHA" \
  --fixed-dir "$PHC2D_FIXED" --fixed-sha256 "$PHC2D_FIXED_SHA" \
  --query-dir "$PHC2D_QUERY" --query-sha256 "$PHC2D_QUERY_SHA" \
  --guided-dir "$PHC2D_GUIDED" --guided-sha256 "$PHC2D_GUIDED_SHA" \
  --eigen-dir "$PHC2D_EIGEN" --eigen-sha256 "$PHC2D_EIGEN_SHA" --output "$PHC2D_OUTPUT"
