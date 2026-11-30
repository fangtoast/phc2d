#!/usr/bin/env bash
# Run the six affected EXP-FWD-010 joint evaluation cells on N40.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.

set -euo pipefail
PHC2D_ROOT="${PHC2D_ROOT:-$HOME/run/phc2d}"
source "$PHC2D_ROOT/jobs/paracloud_gpu_common.sh"
: "${PHC2D_FWD010_EVAL_DIR:?PHC2D_FWD010_EVAL_DIR is required}"
PYTHONPATH="$PHC2D_ROOT/src" python -m phc2d.workflows.forward.multidomain.joint_evaluation run \
  --campaign-dir "$PHC2D_FWD010_EVAL_DIR" --repository-root "$PHC2D_ROOT" --device cuda:0
