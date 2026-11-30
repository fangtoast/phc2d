#!/usr/bin/env bash
set -euo pipefail
: "${PHC2D_ROOT:?}" "${PHC2D_DATA:?}" "${PHC2D_OUTPUT:?}" "${PHC2D_STRATEGY:?}"
: "${PHC2D_EXPECTED_COMMIT:?}" "${PHC2D_RUNTIME_SITE:?}" "${PHC2D_SEED:?}"
export PHC2D_GPU_PLATFORM=n56 PHC2D_DEFER_CUDA_CHECK_TO_RUNNER=1
source "$PHC2D_ROOT/jobs/paracloud_gpu_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE"
python -c "import torch; assert torch.cuda.is_available(); print(torch.__version__, torch.cuda.get_device_name(0))"
python -u -m phc2d.workflows.inverse.active_learning.classifier_comparison --data "$PHC2D_DATA" --output "$PHC2D_OUTPUT" \
  --strategy "$PHC2D_STRATEGY" --seed "$PHC2D_SEED" --device cuda --band 3 --frequency 0.46 \
  --model-kind convnext --epochs 30 --positive-weight 10
