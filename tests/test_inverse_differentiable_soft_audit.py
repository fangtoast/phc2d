"""Check post-selection soft/hard diagnostics preserve candidate identity.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import copy
import pytest

torch = pytest.importorskip('torch')
from phc2d.generators.full_cell_latent import generate_unified_fourier_binary
from phc2d.inverse.selection import rank_hard_trajectory
from phc2d.inverse.diagnostics.soft_geometry import audit_locked_soft


def test_soft_audit_keeps_locked_geometry_and_records_full_spectrum():
    class Predictor:
        device = torch.device('cpu')
        def predict_tensor(self, image):
            value = image.mean(dim=(1, 2))
            return torch.stack((0.2 + 0.1*value, 0.7 + 0.1*value), dim=1).unsqueeze(1)
    source = generate_unified_fourier_binary('source', master_seed=12, material_fraction_bin=1,
                                             config={'fourier_cutoff': 3, 'audit_resolution': 32})
    params = [source.parameters['modes'][0]['cos'], source.parameters['threshold']]
    ranked = rank_hard_trajectory(source, Predictor(), [{'fourier_parameters': params}]*2,
        coefficient_keys=[(0, 'cos')], max_mode_radius=1, raster_method='master_block_mean_v1',
        source_resolution=64, input_resolution=16, material_fraction_bounds=(0, 1),
        lower_band=1, target_frequency=0.5)
    lock = {'records': [{'label': 'center', 'candidate': ranked['candidates'][0]},
                        {'label': 'duplicate', 'candidate': ranked['candidates'][1]},
                        {'label': 'missing', 'candidate': None}]}
    config = {'coefficient_keys': [[0, 'cos']], 'source_resolution': 64, 'input_resolution': 16,
              'temperature': 0.2, 'lower_band': 1, 'target_frequency': 0.5}
    report = audit_locked_soft(lock, Predictor(), config)
    assert [row['status'] for row in report['roles']] == ['computed', 'computed', 'not_eligible']
    assert report['roles'][0]['soft_exact_margin'] == pytest.approx(report['roles'][1]['soft_exact_margin'])
    assert len(report['roles'][0]['soft_bands']) == 1
    broken = copy.deepcopy(lock)
    broken['records'][0]['candidate']['master_grid_sha256'] = 'incorrect'
    with pytest.raises(ValueError, match='geometry'):
        audit_locked_soft(broken, Predictor(), config)


def test_campaign_cli_authenticates_exact_bytes_and_k_grid(tmp_path, monkeypatch):
    import hashlib
    import json
    import sys
    from types import SimpleNamespace

    import numpy as np
    import pytest

    from phc2d.workflows.inverse.candidate_audit import soft_predictions

    def store(name, payload):
        path = tmp_path / name
        raw = json.dumps(payload).encode("utf-8")
        path.write_bytes(raw)
        return path, hashlib.sha256(raw).hexdigest()

    points = [[0.25, 0.0]]
    grid_hash = hashlib.sha256(np.asarray(points, dtype=np.float32).tobytes()).hexdigest()
    config, config_hash = store("config", {"runtime": {}, "k_points_sha256": grid_hash, "checkpoint_sha256": "ckpt"})
    campaign, campaign_hash = store("campaign", {"base_config_sha256": config_hash})
    lock, _ = store("lock", {"manifest_sha256": campaign_hash, "k_points": points})
    output = tmp_path / "result.json"
    monkeypatch.setattr(sys, "argv", ["audit", "--config", str(config), "--lock", str(lock),
                        "--campaign-manifest", str(campaign), "--checkpoint", "model", "--output", str(output)])
    monkeypatch.setattr(soft_predictions, "configure_design_runtime", lambda *args, **kwargs: {})
    monkeypatch.setattr(soft_predictions, "FrozenBandAdapter", lambda *args, **kwargs:
                        SimpleNamespace(k_points_sha256=grid_hash, checkpoint_sha256="ckpt"))
    monkeypatch.setattr(soft_predictions, "audit_locked_soft", lambda *args: {})
    soft_predictions.main()
    assert json.loads(output.read_bytes())["k_points_sha256"] == grid_hash
    campaign.write_bytes(campaign.read_bytes() + b" ")
    with pytest.raises(ValueError, match="campaign lock"):
        soft_predictions.main()
