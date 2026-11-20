#!/usr/bin/env bash
set -euo pipefail

: "${PHC2D_ROOT:?}"
: "${PHC2D_MASK:?}"
: "${PHC2D_OUTPUT:?}"
: "${PHC2D_EXPECTED_COMMIT:?}"

source "$PHC2D_ROOT/jobs/paracloud_m9_common.sh"
[[ "$PHC2D_DEPLOYED_GIT_COMMIT" == "$PHC2D_EXPECTED_COMMIT" ]] || exit 2
mkdir -p "$PHC2D_OUTPUT"
python - "$PHC2D_MASK" "$PHC2D_OUTPUT" <<'PY' 2>&1 | tee "${PHC2D_LOG_PATH:-${PHC2D_OUTPUT}.log}"
import json
import sys
from pathlib import Path
import numpy as np
from phc2d.data.k_path import build_square_gxm_reduced_spec, generate_k_points_from_spec
from phc2d.inverse.generative_mpb import solve_mask_stage

mask = np.load(sys.argv[1], allow_pickle=False).astype(np.uint8)
output = Path(sys.argv[2])
spec = build_square_gxm_reduced_spec(n_total=81)
points = generate_k_points_from_spec(spec)
bands, payload = solve_mask_stage(mask, points, output / "solver", resolution=64, stage="gamma_x_m_gamma")
np.savez_compressed(output / "spectrum.npz", k_points=points, bands=bands)
(output / "path.json").write_text(json.dumps({
    "k_path_id": spec.k_path_id,
    "nodes": spec.node_indices,
    "sample_count": len(points),
    "solver": payload,
}, indent=2) + "\n", encoding="utf-8")
PY
