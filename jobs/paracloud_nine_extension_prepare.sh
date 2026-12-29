#!/bin/bash -l
set -euo pipefail
: "${PHC2D_ROOT:?}" "${PHC2D_BASE:?}" "${PHC2D_PYTHON:?}" "${PHC2D_RUNTIME_SITE:?}"
: "${PHC2D_PROTOCOL_SHA:?}" "${PHC2D_ASSIGNMENT_SHA:?}"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE:$HOME/run/inv-gen-edge-20261118/runtime-pypi"
export LD_LIBRARY_PATH="$PHC2D_RUNTIME_SITE/torch/lib:${LD_LIBRARY_PATH:-}"
export _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata_x86_64_conda_linux_gnu
work="$PHC2D_BASE/qry006_extension_prepare_attempt_${SLURM_JOB_ID:?}"
mkdir "$work"
protocol="$PHC2D_BASE/qry006_prepare_attempt_2103336/protocol.json"
[[ "$(sha256sum "$protocol" | cut -d ' ' -f 1)" == "$PHC2D_PROTOCOL_SHA" ]]
"$PHC2D_PYTHON" -u -m phc2d.query.nine_pair_source_merge \
  --sources "$PHC2D_BASE/qry006_candidates" "$PHC2D_BASE/qry006_extension_4096" \
  --coarse-archives "$PHC2D_BASE/qry006_coarse_candidates.tar.gz" "$PHC2D_BASE/qry006_extension_4096_coarse.tar.gz" \
  --hash-manifest "$PHC2D_BASE/qry006_extension_hashes.json" --assignment "$PHC2D_BASE/qry006_frozen_random.json" \
  --assignment-sha256 "$PHC2D_ASSIGNMENT_SHA" --output "$work/source"
read -r geometry identity structures assignment coarse < <("$PHC2D_PYTHON" -c 'import json,sys; d=json.load(open(sys.argv[1])); print(*(d[k] for k in ("geometry","identities","structures","assignment","coarse")))' "$work/source/source-manifest.json")
"$PHC2D_PYTHON" -u -m phc2d.query.geometry_source_provenance \
  --geometry "$work/source/geometry.npz" --identities "$work/source/blind_roster.jsonl" --structures "$work/source/structures.jsonl" \
  --geometry-sha256 "$geometry" --identity-sha256 "$identity" --structure-sha256 "$structures" --output "$work/geometry_proof.json"
"$PHC2D_PYTHON" -u -m phc2d.query.nine_pair_inputs \
  --protocol "$protocol" --protocol-sha256 "$PHC2D_PROTOCOL_SHA" --assignment "$work/source/assignment.json" \
  --assignment-sha256 "$assignment" --geometry "$work/source/geometry.npz" --geometry-sha256 "$geometry" \
  --coarse-archive "$work/source/coarse-evidence.tar.gz" --coarse-sha256 "$coarse" --output "$work/inputs"
"$PHC2D_PYTHON" -c 'import json,sys; sys.exit(0 if json.load(open(sys.argv[1]))["status"]=="frozen_geometry_only" else 2)' "$work/inputs/manifest.json"
for target in "$PHC2D_BASE/qry006_combined_source" "$PHC2D_BASE/qry006_protocol.json" "$PHC2D_BASE/qry006_prediction_inputs" "$PHC2D_BASE/qry006_geometry_proof.json"; do
  [[ ! -e "$target" ]] || { echo "refusing to overwrite $target" >&2; exit 1; }
done
mv "$work/source" "$PHC2D_BASE/qry006_combined_source"
cp "$protocol" "$PHC2D_BASE/qry006_protocol.json"
mv "$work/inputs" "$PHC2D_BASE/qry006_prediction_inputs"
mv "$work/geometry_proof.json" "$PHC2D_BASE/qry006_geometry_proof.json"
