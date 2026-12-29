#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_CASE_ROOT:?}"
: "${PHC2D_DATA:?Set the path to full_cell_binary_fourier_k5_bz9_10000_xingyi_v1.h5}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export PHC2D_BATCHED_CUSOLVER="$PHC2D_RUNTIME_SITE/nvidia/cusolver/lib/libcusolver.so.11"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
roster="${PHC2D_ROSTER:-$PHC2D_CASE_ROOT/independent_roster.json}"
reference="${PHC2D_REFERENCE:-$PHC2D_CASE_ROOT/reference}"
query="${PHC2D_QUERY_CHECKPOINT:-$PHC2D_CASE_ROOT/train_seed0/model.pt}"
output="${PHC2D_COMPARISON_OUTPUT:-$PHC2D_CASE_ROOT/comparison}"
test -f "$reference/results.json" || { echo 'required reference not staged'; exit 3; }
exec "$PHC2D_PYTHON" -u -m phc2d.query.compare_full_cell \
  --data "$PHC2D_DATA" \
  --roster "$roster" \
  --reference "$reference" \
  --fixed "$PHC2D_CASE_ROOT/fixed_checkpoint" \
  --query "$query" \
  --eigen "$PHC2D_CASE_ROOT/eigen_checkpoint" \
  --output "$output"
