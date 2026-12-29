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
predictions=()
for group in fixed continuous teacher_grad; do
  for seed in 0 1 2; do predictions+=("$PHC2D_BASE/qry006_search/${group}_seed${seed}"); done
done
shopt -s nullglob
references=("$PHC2D_BASE"/qry006_physical_archives/reference-*-evidence.tar.gz)
read -r -a hashes <<< "$PHC2D_REFERENCE_HASHES"
[[ ${#references[@]} -gt 0 && ${#references[@]} -eq ${#hashes[@]} ]]
exec "$PHC2D_PYTHON" -u -m phc2d.query.nine_pair_score_batch \
  --predictions "${predictions[@]}" --reference-archives "${references[@]}" \
  --reference-sha256 "${hashes[@]}" --freeze-manifest "$PHC2D_BASE/qry006_reference_inputs/manifest.json" \
  --output "$PHC2D_BASE/qry006_remote_score"
