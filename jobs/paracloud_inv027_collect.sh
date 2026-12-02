#!/usr/bin/env bash
# Collect frozen coarse shards or score completed shared dense refinements.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_UNET_RUN:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
: "${PHC2D_STAGE:?}"
source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
pool="$PHC2D_UNET_RUN/merged/pool"
inputs="$PHC2D_UNET_RUN/merged/inputs"
selection="$PHC2D_UNET_RUN/merged/selection"
coarse="$PHC2D_UNET_RUN/coarse_summary.json"
dense="$PHC2D_UNET_RUN/dense_inputs"
scores="$PHC2D_UNET_RUN/dense_scores.json"
case "$PHC2D_STAGE" in
  prepare)
    python -m phc2d.workflows.data.gap_acquisition.online_batch collect --inputs "$inputs" --selection "$selection" \
      --pool "$pool" --results "$PHC2D_UNET_RUN/coarse" --output "$coarse" --experiment-id EXP-INV-027 \
      --lower-band 3 --frequency 0.44 --frequency 0.49
    python - "$inputs/manifest.json" "$PHC2D_UNET_RUN/coarse" "$coarse" "$PHC2D_ROOT" "$PHC2D_ENV_ARCHIVE_SHA256" <<'PY'
from dataclasses import asdict
import json, pathlib, sys
from phc2d.replay.generated_masks import solver_config
from phc2d.replay.protocol_identity import solver_protocol_identity
rows = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf8'))['shards']
for row in rows:
    identity = json.loads((pathlib.Path(sys.argv[2]) / f"shard_{row['index']:02d}" / 'identity.json').read_text(encoding='utf8'))
    if identity['solver'] != asdict(solver_config(64)):
        raise ValueError('coarse solver protocol differs from frozen TE full-cell contract')
summary_path = pathlib.Path(sys.argv[3])
summary = json.loads(summary_path.read_text(encoding='utf8'))
summary['solver_protocol'] = solver_protocol_identity(pathlib.Path(sys.argv[4]), sys.argv[5])
summary_path.write_text(json.dumps(summary, indent=2), encoding='utf8')
PY
    python -m phc2d.workflows.inverse.conditional_generation.verified_replay prepare-shared-dense \
      --pool "$pool" --coarse-summary "$coarse" --output "$dense"
    ;;
  summarize)
    : "${PHC2D_DEV_DATA:?}"
    python -m phc2d.workflows.inverse.conditional_generation.verified_replay score-shared-dense \
      --inputs "$dense" --results "$PHC2D_UNET_RUN/dense_results" --output "$scores"
    python -m phc2d.workflows.inverse.conditional_generation.verified_replay summarize-shared \
      --pool "$pool" --coarse-summary "$coarse" --dense-inputs "$dense" --dense-scores "$scores" \
      --output "$PHC2D_UNET_RUN/physical_summary.json"
    pair_args=()
    if [[ "${PHC2D_WITHOUT_PAIR_ONLY:-0}" == 1 ]]; then pair_args+=(--without-pair-only); fi
    for spec in '3 0.44 0.49' '4 0.54 0.59' '7 0.56 0.59'; do
      read -r band first second <<< "$spec"
      python -m phc2d.inverse.generative.paired_diagnostics --summary "$PHC2D_UNET_RUN/physical_summary.json" \
        --lower-band "$band" --frequencies "$first" "$second" --output "$PHC2D_UNET_RUN/paired_b${band}.json" "${pair_args[@]}"
    done
    python -m phc2d.inverse.generative.geometry_diagnostics --mode novelty --source "$pool/candidates.npz" \
      --pool-manifest "$pool/manifest.json" --summary "$PHC2D_UNET_RUN/physical_summary.json" \
      --data "$PHC2D_DEV_DATA" \
      --dataset-manifest-sha256 5480d3d6ee23be2586962a58f8069b29fe4dcd6491332b41c02cb0594cc4f5df \
      --geometry-sha256 6056615315a34ac4b67ca1b177a6a481fca76c03bfa2b42b8806c436c3ed00fd \
      --workers "${SLURM_CPUS_PER_TASK:-1}" \
      --output "$PHC2D_UNET_RUN/novelty.json"
    ;;
  *) echo 'Unknown collection stage' >&2; exit 2 ;;
esac
