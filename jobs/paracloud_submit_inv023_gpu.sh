#!/usr/bin/env bash
# Submit or plan one isolated EXP-INV-023 GPU stage on N40/N56.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail

mode="${1:-}"
stage="${2:-}"
[[ "$mode" == probe || "$mode" == submit ]] || { echo 'usage: probe|submit STAGE' >&2; exit 2; }
case "$stage" in throughput|prior|conditional|sampling) ;; *) echo 'invalid stage' >&2; exit 2 ;; esac

root="${PHC2D_ROOT:-$HOME/run/phc2d}"
config="${PHC2D_INV023_CONFIG:-$root/configs/research/generative_inverse_remote.yaml}"
data="${PHC2D_INV023_DATA:?Set PHC2D_INV023_DATA on the remote host}"
run_dir="${PHC2D_INV023_OUTPUT:?Set PHC2D_INV023_OUTPUT on the remote host}"
stage_seconds="${PHC2D_INV023_GPU_SECONDS:-600}"
partition="${PHC2D_INV023_PARTITION:-gpu_4090}"
cpus="${PHC2D_INV023_CPUS:-6}"
[[ -f "$config" && -d "$data" ]] || { echo 'config/data missing' >&2; exit 3; }

if [[ "$mode" == submit && "${PHC2D_REMOTE_SUBMIT:-}" != YES ]]; then
  echo 'set PHC2D_REMOTE_SUBMIT=YES for an actual remote submission' >&2
  exit 4
fi

if [[ "$stage" == prior || "$stage" == conditional || "$stage" == sampling ]]; then
  mkdir -p "$(dirname "$run_dir")"
else
  mkdir -p "$run_dir"
fi
output="$run_dir"
if [[ "$stage" == throughput ]]; then
  output="$run_dir/throughput.json"
fi
job_name="inv023_${stage}_$(date +%Y%m%d%H%M%S)"
export_args="ALL,PHC2D_INV023_STAGE=$stage,PHC2D_INV023_CONFIG=$config,PHC2D_INV023_DATA=$data,PHC2D_INV023_OUTPUT=$output,PHC2D_INV023_GPU_SECONDS=$stage_seconds"
if [[ "$stage" == conditional ]]; then
  : "${PHC2D_INV023_PRIOR_CHECKPOINT:?Set PHC2D_INV023_PRIOR_CHECKPOINT}"
  : "${PHC2D_INV023_TARGETS:?Set PHC2D_INV023_TARGETS}"
  export_args+=",PHC2D_INV023_PRIOR_CHECKPOINT=$PHC2D_INV023_PRIOR_CHECKPOINT,PHC2D_INV023_TARGETS=$PHC2D_INV023_TARGETS,PHC2D_INV023_TARGET_SAMPLING_PROBABILITY=${PHC2D_INV023_TARGET_SAMPLING_PROBABILITY:-0.5}"
  if [[ -n "${PHC2D_INV023_INITIAL_CHECKPOINT:-}" ]]; then
    export_args+=",PHC2D_INV023_INITIAL_CHECKPOINT=$PHC2D_INV023_INITIAL_CHECKPOINT"
  fi
  if [[ -n "${PHC2D_INV023_FOCUS_PAIRS:-}" ]]; then
    export_args+=",PHC2D_INV023_FOCUS_PAIRS=$PHC2D_INV023_FOCUS_PAIRS"
  fi
  if [[ -n "${PHC2D_INV023_FOCUS_PROBABILITY:-}" ]]; then
    export_args+=",PHC2D_INV023_FOCUS_PROBABILITY=$PHC2D_INV023_FOCUS_PROBABILITY"
  fi
fi
if [[ "$stage" == sampling ]]; then
  : "${PHC2D_INV023_CHECKPOINT:?Set PHC2D_INV023_CHECKPOINT}"
  : "${PHC2D_INV023_TARGETS:?Set PHC2D_INV023_TARGETS}"
  : "${PHC2D_INV023_RESOURCE_LEDGER:?Set PHC2D_INV023_RESOURCE_LEDGER}"
  : "${PHC2D_INV023_PRIOR_METRICS:?Set PHC2D_INV023_PRIOR_METRICS}"
  export_args+=",PHC2D_INV023_CHECKPOINT=$PHC2D_INV023_CHECKPOINT,PHC2D_INV023_TARGETS=$PHC2D_INV023_TARGETS,PHC2D_INV023_RESOURCE_LEDGER=$PHC2D_INV023_RESOURCE_LEDGER,PHC2D_INV023_PRIOR_METRICS=$PHC2D_INV023_PRIOR_METRICS,PHC2D_INV023_SEED=${PHC2D_INV023_SEED:-20261119},PHC2D_INV023_COUNT=${PHC2D_INV023_COUNT:-64}"
  if [[ -n "${PHC2D_INV023_PAIRS:-}" ]]; then
    export_args+=",PHC2D_INV023_PAIRS=$PHC2D_INV023_PAIRS"
  fi
  if [[ -n "${PHC2D_INV023_PAIR_ONLY:-}" ]]; then
    export_args+=",PHC2D_INV023_PAIR_ONLY=$PHC2D_INV023_PAIR_ONLY"
  fi
fi
if [[ "$mode" == probe ]]; then
  sbatch --test-only -p "$partition" --gres=gpu:1 -c "$cpus" -t 00:10:00 \
    --job-name "$job_name" --export="$export_args" \
    "$root/jobs/paracloud_inv022_remote_gpu.sh"
else
  sbatch -p "$partition" --gres=gpu:1 -c "$cpus" -t 08:00:00 \
    --job-name "$job_name" --export="$export_args" \
    -o "$run_dir.slurm-%j.out" -e "$run_dir.slurm-%j.err" \
    "$root/jobs/paracloud_inv022_remote_gpu.sh"
fi
