#!/bin/bash -l
# Freeze physics-supervision wavevectors from training data only.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_DATASET:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_PYTHON:?}"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src"
exec "$PHC2D_PYTHON" -u -m phc2d.query.supervision_roster \
  --dataset "$PHC2D_DATASET" --output "$PHC2D_OUTPUT" \
  --sha256 7d2c6bef128c7ee61e0c5ca0eb9561b95992ccf8e53f325274c4889752ea86b6 \
  --seed 20261228 --per-stratum 128
