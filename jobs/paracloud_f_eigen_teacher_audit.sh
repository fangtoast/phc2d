#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_DATA:?}"
: "${PHC2D_REFERENCES:?}"
: "${PHC2D_MODELS:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
read -r -a cutoff_args <<< "${PHC2D_CUTOFFS:-32}"
exec "$PHC2D_PYTHON" -u -m phc2d.query.f_eigen_teacher_audit \
  --data "$PHC2D_DATA" --references "$PHC2D_REFERENCES" \
  --models "$PHC2D_MODELS/Arm1_OriginSingle_Edge" "$PHC2D_MODELS/Arm2_KineticSingle_Edge" \
           "$PHC2D_MODELS/Arm3_KineticTwoScale_MSE" "$PHC2D_MODELS/Arm4_KineticTwoScale_Edge" \
  --output "$PHC2D_OUTPUT" --cutoffs "${cutoff_args[@]}"
