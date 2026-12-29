#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}" "${PHC2D_BASE:?}" "${PHC2D_PYTHON:?}" "${PHC2D_RUNTIME_SITE:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
input="$PHC2D_BASE/nine_throughput_preflight_2102817"
model="${PHC2D_FIXED:?Set the EXP-QRY-003 dense_seed0 directory}"
eigen="${PHC2D_EIGEN:?Set the EXP-PHY-014 Arm2_KineticSingle_Edge directory}"
sha=$(sha256sum "$model/model.pt" | cut -d ' ' -f 1)
exec "$PHC2D_PYTHON" -u -m phc2d.query.nine_pair_batch \
  --roster "$input/roster.json" --geometry "$input/geometry.npz" \
  --model-dir "$model" --model-sha256 "$sha" --eigen-dir "$eigen" \
  --eigen-sha256 b65b23fb8305b491059def804ea9c286e0d0f1b4d75c1366a571974e0f5cc4a6 \
  --reviewer-gate failed --strategy gradient --budgets 16 32 64 --include-full-eigen \
  --output "$PHC2D_BASE/nine_fixed_gradient_preflight_${SLURM_JOB_ID:?}"
