#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}" "${PHC2D_BASE:?}" "${PHC2D_PYTHON:?}" "${PHC2D_RUNTIME_SITE:?}"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
exec "$PHC2D_PYTHON" -u "$PHC2D_BASE/fline_qry006_extension_generate.py"
