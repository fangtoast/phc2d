"""Record soft/hard surrogate predictions for preselected inverse candidates.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from phc2d.inverse.diagnostics.soft_geometry import audit_locked_soft
from phc2d.inverse.differentiable_runtime import configure_design_runtime
from phc2d.surrogates import FrozenBandAdapter


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('config', 'lock', 'checkpoint', 'output'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--campaign-manifest')
    parser.add_argument('--device', default='cpu')
    args = parser.parse_args()
    config_raw, lock_raw = Path(args.config).read_bytes(), Path(args.lock).read_bytes()
    config, lock = json.loads(config_raw), json.loads(lock_raw)
    runtime_info = configure_design_runtime(config['runtime'], device=args.device)
    config_sha = hashlib.sha256(config_raw).hexdigest()
    if args.campaign_manifest:
        campaign_raw = Path(args.campaign_manifest).read_bytes()
        campaign = json.loads(campaign_raw)
        points = np.ascontiguousarray(lock['k_points'], dtype=np.float32)
        if (hashlib.sha256(campaign_raw).hexdigest() != lock.get('manifest_sha256')
                or campaign.get('base_config_sha256') != config_sha
                or hashlib.sha256(points.tobytes()).hexdigest() != config['k_points_sha256']):
            raise ValueError('campaign lock and configuration differ')
        k_sha, checkpoint_sha = config['k_points_sha256'], config['checkpoint_sha256']
    else:
        if lock['config_sha256'] != config_sha or lock['precision_contract'] != runtime_info['contract']:
            raise ValueError('lock and configuration differ')
        k_sha, checkpoint_sha = lock['k_points_sha256'], lock['checkpoint_sha256']
    predictor = FrozenBandAdapter(args.checkpoint, sha256=config['checkpoint_sha256'], device=args.device)
    if predictor.k_points_sha256 != k_sha or predictor.checkpoint_sha256 != checkpoint_sha:
        raise ValueError('locked model or k-point identity mismatch')
    report = audit_locked_soft(lock, predictor, config)
    report.update(lock_sha256=hashlib.sha256(lock_raw).hexdigest(), config_sha256=config_sha,
                  checkpoint_sha256=checkpoint_sha, k_points_sha256=k_sha,
                  runtime=runtime_info)
    with Path(args.output).open('x', encoding='utf8') as stream:
        json.dump(report, stream, indent=2, allow_nan=False)


if __name__ == '__main__':
    main()
