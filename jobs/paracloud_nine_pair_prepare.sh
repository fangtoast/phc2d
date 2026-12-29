#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_BASE:?}"
: "${PHC2D_PYTHON:?}"
: "${PHC2D_RUNTIME_SITE:?}"
: "${PHC2D_SCORE_SHA:?}"
: "${PHC2D_ASSIGNMENT_SHA:?}"
: "${PHC2D_GEOMETRY_SHA:?}"
: "${PHC2D_IDENTITY_SHA:?}"
: "${PHC2D_STRUCTURE_SHA:?}"
: "${PHC2D_COARSE_SHA:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
work="$PHC2D_BASE/qry006_prepare_attempt_${SLURM_JOB_ID:?}"
mkdir "$work"
"$PHC2D_PYTHON" -u -m phc2d.query.geometry_source_provenance \
  --geometry "$PHC2D_BASE/qry006_candidates/geometry.npz" \
  --identities "$PHC2D_BASE/qry006_candidates/blind_roster.jsonl" \
  --structures "$PHC2D_BASE/qry006_candidates/structures.jsonl" \
  --geometry-sha256 "$PHC2D_GEOMETRY_SHA" --identity-sha256 "$PHC2D_IDENTITY_SHA" \
  --structure-sha256 "$PHC2D_STRUCTURE_SHA" --output "$work/geometry_proof.json"
"$PHC2D_PYTHON" -u -m phc2d.query.nine_pair_lock \
  --development-score "$PHC2D_BASE/qry005_remote_score/results.json" \
  --score-sha256 "$PHC2D_SCORE_SHA" --output "$work/protocol.json"
protocol_sha=$(sha256sum "$work/protocol.json" | cut -d ' ' -f 1)
"$PHC2D_PYTHON" -u -m phc2d.query.nine_pair_inputs \
  --protocol "$work/protocol.json" --protocol-sha256 "$protocol_sha" \
  --assignment "$PHC2D_BASE/qry006_frozen_random.json" --assignment-sha256 "$PHC2D_ASSIGNMENT_SHA" \
  --geometry "$PHC2D_BASE/qry006_candidates/geometry.npz" --geometry-sha256 "$PHC2D_GEOMETRY_SHA" \
  --coarse-archive "$PHC2D_BASE/qry006_coarse_candidates.tar.gz" --coarse-sha256 "$PHC2D_COARSE_SHA" \
  --output "$work/inputs"
"$PHC2D_PYTHON" -c 'import json,sys; sys.exit(0 if json.load(open(sys.argv[1]))["status"]=="frozen_geometry_only" else 2)' "$work/inputs/manifest.json"
for target in "$PHC2D_BASE/qry006_protocol.json" "$PHC2D_BASE/qry006_prediction_inputs" "$PHC2D_BASE/qry006_geometry_proof.json"; do
  [[ ! -e "$target" ]] || { echo "refusing to overwrite $target" >&2; exit 1; }
done
mv "$work/protocol.json" "$PHC2D_BASE/qry006_protocol.json"
mv "$work/inputs" "$PHC2D_BASE/qry006_prediction_inputs"
mv "$work/geometry_proof.json" "$PHC2D_BASE/qry006_geometry_proof.json"
