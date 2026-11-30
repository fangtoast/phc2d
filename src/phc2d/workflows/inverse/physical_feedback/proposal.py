"""Command for one frozen feedback proposal.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

from phc2d.inverse.feedback.proposal import propose_corrected_design


def main() -> None:
    """Run one frozen feedback version from an explicitly configured observation batch."""
    from phc2d.data.full_cell_spec import FullCellStructureSpec
    from phc2d.artifacts.verified_json import read_checked_json
    from phc2d.surrogates import FrozenBandAdapter
    from phc2d.inverse.differentiable_runtime import configure_design_runtime

    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('config', 'source', 'checkpoint', 'observations', 'output'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--device', default='cpu')
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists():
        raise FileExistsError(output)
    config_raw = Path(args.config).read_bytes()
    config = json.loads(config_raw)
    runtime_info = configure_design_runtime(config['runtime'], device=args.device)
    source_raw, _ = read_checked_json(args.source, config['source_sha256'])
    source = FullCellStructureSpec.from_mapping(source_raw)
    predictor = FrozenBandAdapter(args.checkpoint, sha256=config['checkpoint_sha256'], device=args.device)
    if (predictor.model_name != 'global_local_band_operator_v1'
            or predictor.k_points_sha256 != config['k_points_sha256']
            or predictor.input_shape != (config['input_resolution'],)*2):
        raise ValueError('feedback checkpoint contract mismatch')
    observation_payload, observation_digest = read_checked_json(args.observations, config['observations_sha256'])
    observations = observation_payload['observations']
    result = propose_corrected_design(source, predictor, observations, config=config)
    result.update(config_sha256=hashlib.sha256(config_raw).hexdigest(),
                  observation_file_sha256=observation_digest,
                  source_sha256=config['source_sha256'], checkpoint_sha256=predictor.checkpoint_sha256,
                  runtime=runtime_info, code_commit=os.environ.get('PHC2D_DEPLOYED_GIT_COMMIT'), device=args.device)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x', encoding='utf8') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)


if __name__ == '__main__':
    main()
