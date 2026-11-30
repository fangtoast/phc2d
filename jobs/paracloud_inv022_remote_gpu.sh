#!/usr/bin/env bash
# Run one EXP-INV-023 diffusion stage on an immutable remote GPU deployment.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail

PHC2D_GPU_PLATFORM="${PHC2D_GPU_PLATFORM:-n40}"
PHC2D_ROOT="${PHC2D_ROOT:-$HOME/run/phc2d}"
source "$PHC2D_ROOT/jobs/paracloud_gpu_common.sh"

: "${PHC2D_INV023_STAGE:?Set throughput, prior, conditional, or sampling}"
: "${PHC2D_INV023_CONFIG:?Set the remote resolved config path}"
: "${PHC2D_INV023_DATA:?Set the isolated data directory}"
: "${PHC2D_INV023_OUTPUT:?Set the isolated stage output directory}"
: "${PHC2D_INV023_GPU_SECONDS:?Set the stage GPU ceiling}"

case "$PHC2D_INV023_STAGE" in
  throughput)
    python -m phc2d.inverse.generative.band_training --stage throughput \
      --config "$PHC2D_INV023_CONFIG" --data "$PHC2D_INV023_DATA" \
      --output "$PHC2D_INV023_OUTPUT" --gpu-seconds "$PHC2D_INV023_GPU_SECONDS"
    ;;
  prior)
    python -m phc2d.inverse.generative.band_training --stage prior \
      --config "$PHC2D_INV023_CONFIG" --data "$PHC2D_INV023_DATA" \
      --output "$PHC2D_INV023_OUTPUT" --gpu-seconds "$PHC2D_INV023_GPU_SECONDS"
    ;;
  conditional)
    : "${PHC2D_INV023_PRIOR_CHECKPOINT:?Set the prior checkpoint}"
    : "${PHC2D_INV023_TARGETS:?Set the frozen target manifest}"
    python -m phc2d.inverse.generative.band_training --stage conditional \
      --config "$PHC2D_INV023_CONFIG" --data "$PHC2D_INV023_DATA" \
      --output "$PHC2D_INV023_OUTPUT" --gpu-seconds "$PHC2D_INV023_GPU_SECONDS" \
      --prior-checkpoint "$PHC2D_INV023_PRIOR_CHECKPOINT" \
      --targets "$PHC2D_INV023_TARGETS" \
      --target-sampling-probability "${PHC2D_INV023_TARGET_SAMPLING_PROBABILITY:-0.5}" \
      ${PHC2D_INV023_INITIAL_CHECKPOINT:+--initial-conditional-checkpoint "$PHC2D_INV023_INITIAL_CHECKPOINT"} \
      ${PHC2D_INV023_FOCUS_PAIRS:+--focus-pairs ${PHC2D_INV023_FOCUS_PAIRS//:/ }} \
      ${PHC2D_INV023_FOCUS_PROBABILITY:+--focus-probability "$PHC2D_INV023_FOCUS_PROBABILITY"}
    ;;
  sampling)
    : "${PHC2D_INV023_CHECKPOINT:?Set the conditional checkpoint}"
    : "${PHC2D_INV023_TARGETS:?Set the frozen target manifest}"
    : "${PHC2D_INV023_RESOURCE_LEDGER:?Set the resource ledger}"
    : "${PHC2D_INV023_PRIOR_METRICS:?Set prior metrics}"
    sampling_pairs="${PHC2D_INV023_PAIRS//:/ }"
    python -m phc2d.inverse.generative.band_sampling \
      --checkpoint "$PHC2D_INV023_CHECKPOINT" --targets "$PHC2D_INV023_TARGETS" \
      --output "$PHC2D_INV023_OUTPUT" --config "$PHC2D_INV023_CONFIG" \
      --resource-ledger "$PHC2D_INV023_RESOURCE_LEDGER" \
      --prior-metrics "$PHC2D_INV023_PRIOR_METRICS" \
      --gpu-seconds "$PHC2D_INV023_GPU_SECONDS" \
      --seed "${PHC2D_INV023_SEED:-20261119}" \
      --count "${PHC2D_INV023_COUNT:-64}" \
      ${PHC2D_INV023_PAIRS:+--pairs $sampling_pairs} \
      ${PHC2D_INV023_PAIR_ONLY:+--pair-only}
    ;;
  *) echo "unsupported stage: $PHC2D_INV023_STAGE" >&2; exit 2 ;;
esac
