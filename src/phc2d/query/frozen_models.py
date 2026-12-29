"""Load a matched query model and a hash-pinned physical reviewer."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml


def file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def load_query_model(model_dir, *, model_sha256=None, smoke=False):
    """Load one completed query checkpoint with its training normalization."""
    import torch
    from phc2d.models.band.factorized_operator import build_global_local_band_operator_v1

    model_dir = Path(model_dir)
    checkpoint = model_dir/'model.pt'
    model_hash = file_sha256(checkpoint)
    if not smoke and (not model_sha256 or model_hash != model_sha256):
        raise ValueError('formal search requires the frozen model checkpoint hash')
    completion = json.loads((model_dir/'results.json').read_text(encoding='utf8'))
    if not smoke and (completion['epochs_completed'] != 300 or completion['requested_epochs'] != 300):
        raise ValueError('formal search requires a complete frozen model')
    payload = torch.load(checkpoint, map_location='cpu', weights_only=False)
    if payload['dataset_sha256'] != completion['dataset_sha256']:
        raise ValueError('model checkpoint and completion dataset mismatch')
    model = build_global_local_band_operator_v1(**payload['model_args'])
    model.load_state_dict(payload['state_dict'], strict=True)
    model = model.eval().cuda()
    kind = payload['model_args']['head_kind']
    if kind not in ('dense', 'k_conditioned'):
        raise ValueError('unsupported frozen model head')
    return {'model': model, 'mean': payload['target_mean'], 'std': payload['target_std'],
            'kind': kind, 'model_hash': model_hash, 'model_epoch': int(payload['epoch']),
            'dataset_sha256': completion['dataset_sha256'], 'seed': int(completion['seed']),
            'initial_backbone_sha256': completion['initial_backbone_sha256']}


def load_frozen_models(model_dir, eigen_dir, image_shape, k_points, *, eigen_sha256,
                       model_sha256=None, smoke=False):
    """Return a query model and physical reviewer after provenance checks."""
    import torch
    from phc2d.forward.checkpoints import load_full_cell_checkpoint
    from phc2d.models.registry import build_model

    eigen_dir = Path(eigen_dir)
    result = load_query_model(model_dir, model_sha256=model_sha256, smoke=smoke)
    if file_sha256(eigen_dir/'model.pt') != eigen_sha256:
        raise ValueError('physical reviewer checkpoint hash mismatch')
    config = yaml.safe_load((eigen_dir/'config.resolved.yaml').read_text(encoding='utf8'))
    eigen_payload = load_full_cell_checkpoint(eigen_dir/'model.pt', device='cpu', torch=torch)
    eigen = build_model(config['model']['name'], input_shape=tuple(image_shape),
                        output_shape=tuple(eigen_payload['output_shape']), k_points=k_points,
                        **config['model']['params'])
    eigen.load_state_dict(eigen_payload['state_dict'], strict=True)
    eigen = eigen.eval().cuda()
    result['eigen'] = eigen
    return result
