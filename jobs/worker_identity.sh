#!/usr/bin/env bash
# Record the shell script actually executed by Slurm and the paired code deployment.
set -euo pipefail
worker="${1:?worker script is required}"
deployment="${2:?deployment root is required}"
commit="${3:-}"
if [[ -z "$commit" && -f "$deployment/DEPLOYED_GIT_COMMIT" ]]; then
  commit="$(tr -d '[:space:]' < "$deployment/DEPLOYED_GIT_COMMIT")"
fi
if [[ -z "$commit" ]]; then
  commit="$(git -C "$deployment" rev-parse HEAD)"
fi
digest="$(sha256sum -- "$worker" | awk '{print $1}')"
if [[ -n "${PHC2D_SUBMITTED_WORKER_SHA256:-}" && "$digest" != "$PHC2D_SUBMITTED_WORKER_SHA256" ]]; then
  echo 'submitted worker SHA-256 mismatch' >&2
  exit 2
fi
printf 'worker_sha256=%s deployed_commit=%s job_id=%s\n' "$digest" "$commit" "${SLURM_JOB_ID:-}" >&2
