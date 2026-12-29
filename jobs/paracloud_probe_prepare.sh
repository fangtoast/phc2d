#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_BASE:?}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
: "${PHC2D_REFERENCE_HASHES:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
archives=()
for i in 000 001 002 003; do archives+=("$PHC2D_BASE/qry005_physical_archives/reference-$i-evidence.tar.gz"); done
read -r -a hashes <<< "$PHC2D_REFERENCE_HASHES"
exec "$PHC2D_PYTHON" -u -m phc2d.workflows.physics.probe_reference_inputs \
  --reference-roster "$PHC2D_BASE/qry005_reference_inputs/roster.json" \
  --reference-archives "${archives[@]}" --archive-sha256 "${hashes[@]}" \
  --output "$PHC2D_BASE/qry003_probe_inputs"
