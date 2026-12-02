#!/usr/bin/env bash
# Reuse verified physical solves across frozen EXP-INV-027 batches.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_PREVIOUS:?}"
: "${PHC2D_CURRENT:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
: "${PHC2D_STAGE:?}"
source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
previous_pool="$PHC2D_PREVIOUS/merged/pool"
current_pool="$PHC2D_CURRENT/merged/pool"
previous_summary="${PHC2D_PREVIOUS_SUMMARY:-$PHC2D_PREVIOUS/coarse_summary.json}"
previous_inputs="${PHC2D_PREVIOUS_INPUTS:-$PHC2D_PREVIOUS/merged/inputs}"
previous_dense_inputs="${PHC2D_PREVIOUS_DENSE_INPUTS:-$PHC2D_PREVIOUS/dense_inputs}"
previous_dense_results="${PHC2D_PREVIOUS_DENSE_RESULTS:-$PHC2D_PREVIOUS/dense_results}"
case "$PHC2D_STAGE" in
  plan)
    python -m phc2d.workflows.inverse.conditional_generation.coarse_cache plan \
      --previous-pool "$previous_pool" --previous-summary "$previous_summary" \
      --previous-inputs "$previous_inputs" --previous-results "$PHC2D_PREVIOUS/coarse" \
      --current-pool "$current_pool" --output "$PHC2D_CURRENT/cache" --shards 16 \
      --code-root "$PHC2D_ROOT" --environment-sha256 "$PHC2D_ENV_ARCHIVE_SHA256"
    ;;
  coarse)
    if [[ ! -e "$PHC2D_CURRENT/cache/inputs/manifest.json" ]]; then
      python -m phc2d.workflows.inverse.conditional_generation.coarse_cache combine \
        --cache "$PHC2D_CURRENT/cache/cache.json" --previous-pool "$previous_pool" \
        --previous-summary "$previous_summary" --current-pool "$current_pool" \
        --output "$PHC2D_CURRENT/coarse_summary.json"
      exit 0
    fi
    python -m phc2d.workflows.data.gap_acquisition.online_batch collect --inputs "$PHC2D_CURRENT/cache/inputs" \
      --selection "$PHC2D_CURRENT/cache/selection" --pool "$current_pool" --results "$PHC2D_CURRENT/coarse" \
      --output "$PHC2D_CURRENT/new_coarse.json" --experiment-id EXP-INV-027 --lower-band 3 --frequency 0.44 --frequency 0.49
    python - "$PHC2D_CURRENT/cache/inputs/manifest.json" "$PHC2D_CURRENT/coarse" "$PHC2D_CURRENT/new_coarse.json" "$PHC2D_ROOT" "$PHC2D_ENV_ARCHIVE_SHA256" <<'PY'
from dataclasses import asdict
import json, pathlib, sys
from phc2d.replay.generated_masks import solver_config
from phc2d.replay.protocol_identity import solver_protocol_identity
for row in json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf8'))['shards']:
    identity = json.loads((pathlib.Path(sys.argv[2]) / f"shard_{row['index']:02d}" / 'identity.json').read_text(encoding='utf8'))
    if identity['solver'] != asdict(solver_config(64)):
        raise ValueError('coarse solver protocol differs from frozen TE full-cell contract')
path = pathlib.Path(sys.argv[3])
summary = json.loads(path.read_text(encoding='utf8'))
summary['solver_protocol'] = solver_protocol_identity(pathlib.Path(sys.argv[4]), sys.argv[5])
path.write_text(json.dumps(summary, indent=2), encoding='utf8')
PY
    python -m phc2d.workflows.inverse.conditional_generation.coarse_cache combine \
      --cache "$PHC2D_CURRENT/cache/cache.json" --previous-pool "$previous_pool" \
      --previous-summary "$previous_summary" --current-pool "$current_pool" \
      --new-summary "$PHC2D_CURRENT/new_coarse.json" --output "$PHC2D_CURRENT/coarse_summary.json"
    ;;
  dense)
    python -m phc2d.workflows.inverse.conditional_generation.verified_replay prepare-shared-dense \
      --pool "$current_pool" --coarse-summary "$PHC2D_CURRENT/coarse_summary.json" --output "$PHC2D_CURRENT/dense_inputs"
    python -m phc2d.workflows.inverse.conditional_generation.dense_cache \
      --previous-inputs "$previous_dense_inputs" --previous-results "$previous_dense_results" \
      --current-inputs "$PHC2D_CURRENT/dense_inputs" --output "$PHC2D_CURRENT/dense_results"
    ;;
  *) echo 'Unknown incremental stage' >&2; exit 2 ;;
esac
