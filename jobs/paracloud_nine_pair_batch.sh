#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_BASE:?}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
: "${PHC2D_MODEL:?}"
: "${PHC2D_MODEL_SHA:?}"
: "${PHC2D_EIGEN:?}"
: "${PHC2D_EIGEN_SHA:?}"
: "${PHC2D_PROTOCOL_SHA:?}"
: "${PHC2D_OUTPUT:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
[[ "$(sha256sum "$PHC2D_BASE/qry006_protocol.json" | cut -d ' ' -f 1)" == "$PHC2D_PROTOCOL_SHA" ]]
strategy=$("$PHC2D_PYTHON" -c 'import json,sys; print(json.load(open(sys.argv[1]))["strategy"])' "$PHC2D_BASE/qry006_protocol.json")
options=()
if [[ "${PHC2D_INCLUDE_FULL_EIGEN:-0}" == 1 ]]; then options+=(--include-full-eigen); fi
exec "$PHC2D_PYTHON" -u -m phc2d.query.nine_pair_batch \
  --roster "$PHC2D_BASE/qry006_prediction_inputs/roster.json" \
  --geometry "$PHC2D_BASE/qry006_prediction_inputs/geometry.npz" \
  --model-dir "$PHC2D_MODEL" --model-sha256 "$PHC2D_MODEL_SHA" \
  --eigen-dir "$PHC2D_EIGEN" --eigen-sha256 "$PHC2D_EIGEN_SHA" \
  --strategy "$strategy" --reviewer-gate "${PHC2D_REVIEWER_GATE:-not_evaluated}" \
  --output "$PHC2D_OUTPUT" "${options[@]}"
