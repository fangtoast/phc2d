#!/usr/bin/env bash
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_DATA:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_STRATEGY:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
: "${PHC2D_RUNTIME_SITE:?}"
export PHC2D_GPU_PLATFORM=n56
export PHC2D_DEFER_CUDA_CHECK_TO_RUNNER=1
source "$PHC2D_ROOT/jobs/paracloud_gpu_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
export PYTHONPATH="$PHC2D_ROOT/src:$PHC2D_RUNTIME_SITE"
python -c "import torch; assert torch.cuda.is_available(); print(torch.__version__, torch.cuda.get_device_name(0))"
target_args=()
if [[ -n "${PHC2D_TARGET_CONDITION:-}" ]]; then
  target_args+=(--target "$PHC2D_TARGET_CONDITION")
fi
python -u -m phc2d.workflows.inverse.active_learning.edge_comparison --data "$PHC2D_DATA" \
  --output "$PHC2D_OUTPUT" --strategy "$PHC2D_STRATEGY" --device cuda \
  --model-kind "${PHC2D_MODEL_KIND:-lifted_cnn}" --epochs "${PHC2D_EPOCHS:-15}" \
  --seed "${PHC2D_SEED:-20261121}" --positive-weight "${PHC2D_POSITIVE_WEIGHT:-1}" \
  --target-band-weight "${PHC2D_TARGET_BAND_WEIGHT:-1}" "${target_args[@]}"
