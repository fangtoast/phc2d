"""Generate locally corrected Fourier proposals from physical observations.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from typing import Any, Mapping, Sequence

import numpy as np

from phc2d.inverse.search.fourier import optimize_corrected_fourier_adam, optimize_corrected_fourier_black_box
from phc2d.inverse.selection import rank_hard_trajectory
from phc2d.inverse.feedback.observations import select_local_observations
from phc2d.inverse.feedback.correction import fit_composite_edge_correction
from phc2d.surrogates import predict_bands_torch


def propose_corrected_design(source: Any, predictor: Any, observations: Sequence[Mapping[str, Any]], *,
                             config: Mapping[str, Any]) -> dict[str, Any]:
    """Fit one frozen local correction and propose an eligible hard geometry.

    The caller provides authenticated, already-gated physical observations from
    this feedback run. This function never reads final physical test results and
    never invokes the solver. Ranking uses corrected soft objectives among hard
    geometries that pass the unchanged GL validity screen.
    """
    center = config['center']
    radius = float(config['radius'])
    local = select_local_observations(
        observations, center=center, radius=radius, actual_checkpoint=predictor.checkpoint_sha256,
        expected_checkpoint=config['checkpoint_sha256'], surrogate_contract=config['surrogate_contract_sha256'],
        physical_contract=config['comparison_contract_sha256'],
    )
    correction = fit_composite_edge_correction(local, center=center, radius=radius, ridge=config['ridge'])
    enabled = config.get('apply_correction', True)
    if not isinstance(enabled, bool):
        raise ValueError('apply_correction must be boolean')
    if not enabled:
        correction = replace(correction, coefficients=np.zeros_like(correction.coefficients))
    keys = tuple((int(i), str(component)) for i, component in config['coefficient_keys'])
    shared = dict(
        coefficient_keys=keys, scales=config['scales'], lower=config['lower'], upper=config['upper'],
        master_resolution=config['source_resolution'], input_resolution=config['input_resolution'],
        temperature=config['temperature'], lower_band=config['lower_band'],
        target_frequency=config['target_frequency'], beta=config['beta'])
    method = config.get('method', 'adam')
    if method == 'adam':
        history = optimize_corrected_fourier_adam(source, predictor, correction, **shared,
            learning_rate=config['learning_rate'], steps=config['steps'])
    elif method in ('de', 'random'):
        history = optimize_corrected_fourier_black_box(source, predictor, correction, **shared,
            evaluations=config['steps'] + 1, seed=config['seed'], method=method)
    else:
        raise ValueError('unknown corrected proposal method')
    screening = rank_hard_trajectory(source, predictor, history, coefficient_keys=keys,
        max_mode_radius=config['max_mode_radius'], raster_method='master_block_mean_v1',
        source_resolution=config['source_resolution'], input_resolution=config['input_resolution'],
        material_fraction_bounds=tuple(config['material_fraction_bounds']),
        lower_band=config['lower_band'], target_frequency=config['target_frequency'])
    eligible = [row['index'] for row in screening['candidates'] if row['status'] == 'surrogate_only']
    best = max(eligible, key=lambda i: (history[i]['objective'], -i)) if eligible else None
    observations_raw = json.dumps(list(observations), sort_keys=True, separators=(',', ':'),
                                  allow_nan=False).encode('utf8')
    prediction = None
    if best is not None:
        prediction = _predict_selected_edges(source, predictor, correction, history[best],
                                             screening['candidates'][best], keys, config)
    return {'status': 'proposal_ready' if best is not None else 'no_valid_candidate', 'method': method,
            'evidence_scope': 'feedback_surrogate_proposal_only',
            'observation_sha256': hashlib.sha256(observations_raw).hexdigest(),
            'correction': {'center': correction.center.tolist(), 'radius': correction.radius,
                'coefficients': correction.coefficients.tolist(), 'sample_count': correction.sample_count,
                'enabled': enabled, 'fitted_parameter_hashes': [row['parameter_hash'] for row in local],
                'comparison_contract_sha256': correction.comparison_contract_sha256,
                'surrogate_contract_sha256': correction.surrogate_contract_sha256},
            'history': history, 'hard_screening': screening, 'selected_index': best,
            'prefit_prediction': prediction}


def _predict_selected_edges(source, predictor, correction, entry, candidate, keys, config):
    """Record the smooth, exact and hard edges of the selected design before feedback."""
    import torch
    from phc2d.inverse.parameterizations.fourier import fourier_material_weight
    from phc2d.inverse.objectives import smooth_band_edges
    parameters = torch.as_tensor(entry['fourier_parameters'], dtype=torch.float64, device=predictor.device)
    point = torch.as_tensor(entry['parameters'], dtype=torch.float64, device=predictor.device)
    with torch.no_grad():
        raster = fourier_material_weight(source, parameters, coefficient_keys=keys,
            master_resolution=config['source_resolution'], output_resolution=config['input_resolution'],
            temperature=config['temperature'])
        bands = predict_bands_torch(predictor, raster.unsqueeze(0))
        smooth = smooth_band_edges(bands, lower_band=config['lower_band'], beta=config['beta'])[0]
        exact = torch.stack((bands[0, :, config['lower_band'] - 1].max(),
                             bands[0, :, config['lower_band']].min()))
        corrected = correction.correct_tensor(point, smooth)
    hard = np.asarray(candidate['bands'], dtype=np.float64)
    return {'point': entry['parameters'], 'soft_exact_edges': exact.cpu().tolist(),
                  'soft_smooth_edges': smooth.cpu().tolist(),
                  'hard_edges': [float(np.max(hard[:, config['lower_band'] - 1])),
                                 float(np.min(hard[:, config['lower_band']]))],
                  'corrected_smooth_edges': corrected.cpu().tolist(), 'extra_forward_calls': 1}
