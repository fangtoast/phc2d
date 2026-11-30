"""Reconstruct the verified geometry and frozen predictor for inverse-design campaigns.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from typing import Any

from phc2d.artifacts.verified_json import read_checked_json
from phc2d.data.full_cell_spec import FullCellStructureSpec
from phc2d.inverse.differentiable_runtime import configure_design_runtime
from phc2d.surrogates import FrozenBandAdapter


def load_design_inputs(config: dict[str, Any], source_path: str, checkpoint_path: str,
                       *, device: str) -> tuple[Any, Any, dict[str, Any]]:
    """Load and verify the frozen surrogate and a source under the design contract."""
    import torch
    runtime_info = configure_design_runtime(config['runtime'], device=device)
    source_mapping, _ = read_checked_json(source_path, config['source_sha256'])
    source = FullCellStructureSpec.from_mapping(source_mapping)
    predictor = FrozenBandAdapter(checkpoint_path, sha256=config['checkpoint_sha256'], device=device)
    payload = torch.load(checkpoint_path, map_location='cpu', weights_only=True)
    if (predictor.model_name != 'global_local_band_operator_v1'
            or predictor.k_points_sha256 != config['k_points_sha256']
            or predictor.input_shape != (config['input_resolution'],)*2
            or predictor.output_shape != tuple(config['output_shape'])
            or payload['model_params'].get('local_kernel') != config['local_kernel']
            or payload['resolved_config']['experiment']['domain'] != config['dataset_domain']
            or payload['resolved_config']['experiment']['seed'] != config['model_seed']
            or payload['model_identity']['architecture_fingerprint'] != config['architecture_fingerprint']
            or any(payload['resolved_config']['runtime'].get(key) != value
                   for key, value in config['runtime'].items())
            or source.epsilon_air != config['solver_config']['epsilon_air']
            or source.epsilon_material != config['solver_config']['epsilon_material']):
        raise ValueError('checkpoint identity or input contract mismatch')
    return source, predictor, runtime_info
