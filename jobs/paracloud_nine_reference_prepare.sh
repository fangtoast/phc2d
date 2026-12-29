#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_BASE:?}"
: "${PHC2D_MODELS:?Set the EXP-QRY-003 directory containing dense_seed* and k_conditioned_seed*}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
: "${PHC2D_ROSTER_SHA:?}"
: "${PHC2D_ASSIGNMENT_SHA:?}"
: "${PHC2D_COARSE_SHA:?}"
source_root="${PHC2D_SOURCE_ROOT:-$PHC2D_BASE/qry006_candidates}"
assignment_path="${PHC2D_ASSIGNMENT_PATH:-$PHC2D_BASE/qry006_frozen_random.json}"
coarse_path="${PHC2D_COARSE_PATH:-$PHC2D_BASE/qry006_coarse_candidates.tar.gz}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
work="$PHC2D_BASE/qry006_reference_prepare_attempt_${SLURM_JOB_ID:?}"
mkdir "$work"
predictions=(); models=()
for group in fixed continuous teacher_grad; do
  for seed in 0 1 2; do
    predictions+=("$PHC2D_BASE/qry006_search/${group}_seed${seed}")
    case "$group" in
      fixed) models+=("$PHC2D_MODELS/dense_seed${seed}");;
      continuous) models+=("$PHC2D_MODELS/k_conditioned_seed${seed}");;
      *) models+=("$PHC2D_BASE/${group}_seed${seed}");;
    esac
  done
done
"$PHC2D_PYTHON" -u -m phc2d.query.paired_training_provenance \
  --predictions "${predictions[@]}" --models "${models[@]}" --output "$work/training_provenance.json"
"$PHC2D_PYTHON" -u -m phc2d.workflows.physics.nine_pair_reference_inputs \
  --roster "$PHC2D_BASE/qry006_prediction_inputs/roster.json" --roster-sha256 "$PHC2D_ROSTER_SHA" \
  --assignment "$assignment_path" --assignment-sha256 "$PHC2D_ASSIGNMENT_SHA" \
  --structures "$source_root/structures.jsonl" \
  --coarse-archive "$coarse_path" --coarse-sha256 "$PHC2D_COARSE_SHA" \
  --predictions "${predictions[@]}" --output "$work/reference_inputs"
"$PHC2D_PYTHON" -u -m phc2d.workflows.physics.frozen_roster_shards \
  --roster "$work/reference_inputs/roster.json" --output "$work/reference_shards" \
  --shard-size 32 --preflight-field preflight_stratum
for target in "$PHC2D_BASE/qry006_reference_inputs" "$PHC2D_BASE/qry006_reference_shards"; do
  [[ ! -e "$target" ]] || { echo "refusing to overwrite $target" >&2; exit 1; }
done
mv "$work/reference_inputs" "$PHC2D_BASE/qry006_reference_inputs"
mv "$work/reference_shards" "$PHC2D_BASE/qry006_reference_shards"
