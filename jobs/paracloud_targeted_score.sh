#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_BASE:?}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
: "${PHC2D_REFERENCE_HASHES:?}"
: "${PHC2D_SAMEK_HASHES:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
predictions=(); references=(); samek=()
for group in fixed continuous teacher_freq teacher_grad teacher_dense mpb_grad mpb_dense; do
  for seed in 0 1 2; do predictions+=("$PHC2D_BASE/qry005_search/${group}_seed${seed}"); done
done
for i in 000 001 002 003; do
  references+=("$PHC2D_BASE/qry005_physical_archives/reference-$i-evidence.tar.gz")
  samek+=("$PHC2D_BASE/qry005_physical_archives/samek-$i-evidence.tar.gz")
done
read -r -a reference_hashes <<< "$PHC2D_REFERENCE_HASHES"
read -r -a samek_hashes <<< "$PHC2D_SAMEK_HASHES"
exec "$PHC2D_PYTHON" -u -m phc2d.query.targeted_score_batch \
  --predictions "${predictions[@]}" --reference-archives "${references[@]}" \
  --same-k-archives "${samek[@]}" --freeze-manifest "$PHC2D_BASE/qry005_reference_inputs/manifest.json" \
  --reference-sha256 "${reference_hashes[@]}" --same-k-sha256 "${samek_hashes[@]}" \
  --output "$PHC2D_BASE/qry005_remote_score"
