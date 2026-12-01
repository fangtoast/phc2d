#!/usr/bin/env bash
# Check the cVAE logits loss and gradients under CUDA mixed precision.
# Author: fangtoast
# Email: fangtoast@foxmail.com
# Copyright (c) 2026 fangtoast. All rights reserved.
set -euo pipefail
: "${PHC2D_ROOT:?}"
: "${PHC2D_ENV:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"
source /etc/profile.d/modules.sh
export PHC2D_DEFER_CUDA_CHECK_TO_RUNNER=1
source "$PHC2D_ROOT/jobs/paracloud_gpu_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]]
export PYTHONPATH="$PHC2D_ROOT/src:${PHC2D_RUNTIME_PYTHONPATH:-}"
python - <<'PY'
import torch
from phc2d.models import build_model
from phc2d.inverse.generative.diffusion import vae_loss
torch.manual_seed(20262381)
model = build_model('conditional_vae_grid', input_shape=(1, 64, 64), condition_dim=13,
                    latent_dim=32, base_channels=32, depth=2).cuda()
values = torch.rand(64, 1, 64, 64, device='cuda')
condition = torch.rand(64, 13, device='cuda')
with torch.autocast(device_type='cuda', dtype=torch.float16):
    logits, mu, logvar = model(values, condition, logits=True)
    loss = vae_loss(logits, values, mu, logvar, beta=.01, from_logits=True)[0]
scaler = torch.amp.GradScaler('cuda')
optimizer = torch.optim.AdamW(model.parameters(), lr=.0002)
scaler.scale(loss).backward()
scaler.unscale_(optimizer)
assert torch.isfinite(loss)
assert all(torch.isfinite(p.grad).all() for p in model.parameters() if p.grad is not None)
print('cuda_amp_finite', float(loss.detach()), 'peak_bytes', torch.cuda.max_memory_allocated())
PY
