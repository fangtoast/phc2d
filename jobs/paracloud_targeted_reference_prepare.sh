#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_BASE:?}"
: "${PHC2D_MODELS:?Set the EXP-QRY-003 directory containing dense_seed* and k_conditioned_seed*}"
: "${PHC2D_SELECTION_SHA:?}"
: "${PHC2D_COARSE_FIRST_SHA:?}"
: "${PHC2D_COARSE_SECOND_SHA:?}"
: "${PHC2D_FIRST_GEOMETRY_SHA:?}"
: "${PHC2D_FIRST_IDENTITY_SHA:?}"
: "${PHC2D_FIRST_STRUCTURE_SHA:?}"
: "${PHC2D_SECOND_GEOMETRY_SHA:?}"
: "${PHC2D_SECOND_IDENTITY_SHA:?}"
: "${PHC2D_SECOND_STRUCTURE_SHA:?}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
work="$PHC2D_BASE/qry005_reference_prepare_attempt_${SLURM_JOB_ID:?}"
mkdir "$work"
"$PHC2D_PYTHON" -u -m phc2d.query.geometry_source_provenance \
  --geometry "$PHC2D_BASE/qry005_candidates_512/geometry.npz" \
  --identities "$PHC2D_BASE/qry005_candidates_512/blind_roster.jsonl" \
  --structures "$PHC2D_BASE/qry005_candidates_512/structures.jsonl" \
  --geometry-sha256 "$PHC2D_FIRST_GEOMETRY_SHA" --identity-sha256 "$PHC2D_FIRST_IDENTITY_SHA" \
  --structure-sha256 "$PHC2D_FIRST_STRUCTURE_SHA" --output "$work/first_geometry_proof.json"
"$PHC2D_PYTHON" -u -m phc2d.query.geometry_source_provenance \
  --geometry "$PHC2D_BASE/qry005_extension/geometry.npz" \
  --identities "$PHC2D_BASE/qry005_extension/blind_roster.jsonl" \
  --structures "$PHC2D_BASE/qry005_extension/structures.jsonl" \
  --geometry-sha256 "$PHC2D_SECOND_GEOMETRY_SHA" --identity-sha256 "$PHC2D_SECOND_IDENTITY_SHA" \
  --structure-sha256 "$PHC2D_SECOND_STRUCTURE_SHA" --output "$work/second_geometry_proof.json"
predictions=(); models=()
for group in fixed continuous teacher_freq teacher_grad teacher_dense mpb_grad mpb_dense; do
  for seed in 0 1 2; do
    predictions+=("$PHC2D_BASE/qry005_search/${group}_seed${seed}")
    case "$group" in
      fixed) models+=("$PHC2D_MODELS/dense_seed${seed}");;
      continuous) models+=("$PHC2D_MODELS/k_conditioned_seed${seed}");;
      *) models+=("$PHC2D_BASE/${group}_seed${seed}");;
    esac
  done
done
"$PHC2D_PYTHON" -u -m phc2d.query.paired_training_provenance \
  --predictions "${predictions[@]}" --models "${models[@]}" --output "$work/training_provenance.json"
"$PHC2D_PYTHON" -u -m phc2d.workflows.physics.target_reference_inputs \
  --selection "$PHC2D_BASE/qry005_frozen_selection.json" --selection-sha256 "$PHC2D_SELECTION_SHA" \
  --structures "$PHC2D_BASE/qry005_candidates_512/structures.jsonl" "$PHC2D_BASE/qry005_extension/structures.jsonl" \
  --coarse-archives "$PHC2D_BASE/qry005_coarse_first.tar.gz" "$PHC2D_BASE/qry005_coarse_extension.tar.gz" \
  --coarse-sha256 "$PHC2D_COARSE_FIRST_SHA" "$PHC2D_COARSE_SECOND_SHA" \
  --predictions "${predictions[@]}" --output "$work/reference_inputs"
"$PHC2D_PYTHON" -u -m phc2d.workflows.physics.same_k_reference_inputs \
  --reference-roster "$work/reference_inputs/roster.json" \
  --predictions "${predictions[@]}" --output "$work/samek_inputs"
for kind in reference samek; do
  "$PHC2D_PYTHON" -u -m phc2d.workflows.physics.frozen_roster_shards \
    --roster "$work/${kind}_inputs/roster.json" --output "$work/${kind}_shards" --shard-size 32
done
for target in "$PHC2D_BASE/qry005_reference_inputs" "$PHC2D_BASE/qry005_samek_inputs" \
              "$PHC2D_BASE/qry005_reference_shards" "$PHC2D_BASE/qry005_samek_shards"; do
  [[ ! -e "$target" ]] || { echo "refusing to overwrite $target" >&2; exit 1; }
done
for kind in reference samek; do
  mv "$work/${kind}_inputs" "$PHC2D_BASE/qry005_${kind}_inputs"
  mv "$work/${kind}_shards" "$PHC2D_BASE/qry005_${kind}_shards"
done
