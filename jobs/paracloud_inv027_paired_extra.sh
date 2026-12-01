#!/usr/bin/env bash
# Complete unresolved paired candidates while retaining the original replay.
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
coarse="$PHC2D_UNET_RUN/coarse_summary.json"
case "$PHC2D_STAGE" in
  prepare)
    python -m phc2d.workflows.inverse.conditional_generation.paired_completion prepare \
      --pool "$pool" --coarse "$coarse" --initial-inputs "$PHC2D_UNET_RUN/dense_inputs" \
      --initial-scores "$PHC2D_UNET_RUN/dense_scores.json" --summary "$PHC2D_UNET_RUN/physical_summary.json" \
      --output "$PHC2D_UNET_RUN/paired_extra_inputs"
    ;;
  summarize)
    : "${PHC2D_DEV_DATA:?}"
    bundle="$PHC2D_UNET_RUN/paired_completed"
    python -m phc2d.workflows.inverse.conditional_generation.paired_completion combine \
      --initial-inputs "$PHC2D_UNET_RUN/dense_inputs" --initial-results "$PHC2D_UNET_RUN/dense_results" \
      --extra-inputs "$PHC2D_UNET_RUN/paired_extra_inputs" --extra-results "$PHC2D_UNET_RUN/paired_extra_results" \
      --output "$bundle"
    python -m phc2d.workflows.inverse.conditional_generation.verified_replay score-shared-dense \
      --inputs "$bundle/inputs" --results "$bundle/results" --output "$bundle/dense_scores.json" > "$bundle/score.log"
    python -m phc2d.workflows.inverse.conditional_generation.verified_replay summarize-shared \
      --pool "$pool" --coarse-summary "$coarse" --dense-inputs "$bundle/inputs" --dense-scores "$bundle/dense_scores.json" \
      --output "$bundle/physical_summary.json" > "$bundle/summarize.log"
    for spec in '3 0.44 0.49' '4 0.54 0.59' '7 0.56 0.59'; do
      read -r band first second <<< "$spec"
      python -m phc2d.inverse.generative.paired_diagnostics --summary "$bundle/physical_summary.json" \
        --lower-band "$band" --frequencies "$first" "$second" --output "$bundle/paired_b${band}.json"
    done
    python -m phc2d.inverse.generative.geometry_diagnostics --mode novelty --source "$pool/candidates.npz" \
      --pool-manifest "$pool/manifest.json" --summary "$bundle/physical_summary.json" --data "$PHC2D_DEV_DATA" \
      --dataset-manifest-sha256 5480d3d6ee23be2586962a58f8069b29fe4dcd6491332b41c02cb0594cc4f5df \
      --geometry-sha256 6056615315a34ac4b67ca1b177a6a481fca76c03bfa2b42b8806c436c3ed00fd \
      --workers "${SLURM_CPUS_PER_TASK:-1}" --output "$bundle/novelty.json"
    ;;
  *) echo 'Unknown paired supplement stage' >&2; exit 2 ;;
esac
