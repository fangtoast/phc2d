import numpy as np
import pytest

from phc2d.query.comparison import adaptive_band_edges, gap_counts, periodic_bilinear, periodic_cubic


def test_periodic_interpolation_preserves_grid_and_wraps_boundaries():
    axis = np.array([-1/3, 0., 1/3])
    k = np.array([(x, y) for x in axis for y in axis])
    values = np.column_stack((np.arange(9.), np.arange(9.) * 2))
    assert np.allclose(periodic_bilinear(k, values, k), values)
    left = periodic_bilinear(k, values, [[-.5, 0.]])
    right = periodic_bilinear(k, values, [[.5, 0.]])
    assert np.allclose(left, right)


def test_interpolation_rejects_missing_or_repeated_points():
    with pytest.raises(ValueError):
        periodic_bilinear([[0, 0], [0, 1], [1, 0]], [[1], [1], [1]], [[0, 0]])


def test_periodic_cubic_matches_nodes_and_wraps():
    axis = np.arange(5) / 5 - .4
    k = np.array([(x, y) for x in axis for y in axis])
    values = np.sin(2 * np.pi * k[:, :1]) + np.cos(2 * np.pi * k[:, 1:])
    assert np.allclose(periodic_cubic(k, values, k), values)
    assert np.allclose(periodic_cubic(k, values, [[-.5, .1]]), periodic_cubic(k, values, [[.5, .1]]))


def test_gap_counts_keeps_unknown_out_of_denominator_and_handles_zero():
    result = gap_counts(['A', 'B', 'C'], [0.1, 0.1, 0.1])
    assert (result['true_open'], result['true_closed'], result['unknown']) == (1, 1, 1)
    assert result['recovered'] == 1 and result['false_open'] == 1 and result['recall'] == 1.0
    assert result['recall_wilson_95'][0] < 1.0
    assert gap_counts(['B'], [-0.1])['recall'] is None


def test_adaptive_search_improves_an_offgrid_extremum():
    axis = np.array([-1/3, 0., 1/3])
    grid = np.array([(x, y) for x in axis for y in axis])
    def predict(k):
        r = (k[:, 0] - 1/6) ** 2 + k[:, 1] ** 2
        return np.column_stack((-r, 1 + r))
    result = adaptive_band_edges(predict, grid, 1, initial_step=1/3, levels=2)
    assert result['query_count'] > len(grid)
    assert np.isclose(result['lower'], 0.) and np.isclose(result['upper'], 1.)


def test_paired_comparison_runs_end_to_end_with_mock_models(tmp_path, monkeypatch):
    import hashlib
    import json
    import h5py
    import yaml
    torch = pytest.importorskip('torch')
    import phc2d.models.registry as registry
    import phc2d.models.query.fourier as query_models
    from phc2d.query.compare_full_cell import evaluate

    axis = np.arange(5) / 5 - .4
    k = np.array([(x, y) for x in axis for y in axis])
    bands = np.tile([.2, .3, .4], (len(k), 1))
    data = tmp_path / 'data.h5'
    with h5py.File(data, 'w') as f:
        f['k_points'] = k
        f['material_area_fraction_grid_64'] = np.zeros((1, 8, 8), dtype=np.float32)
    digest = hashlib.sha256(data.read_bytes()).hexdigest()
    roster = tmp_path / 'roster.json'
    roster.write_text(json.dumps({'k_points': k.tolist(), 'rows': [{'cell': 0, 'coarse_bands': bands.tolist()}]}))
    ref = tmp_path / 'ref'
    (ref / '0').mkdir(parents=True)
    (ref / 'manifest.json').write_text(json.dumps({'roster_sha256': hashlib.sha256(roster.read_bytes()).hexdigest(),
                                                   'config': {'resolutions': [128]}}))
    (ref / 'results.json').write_text(json.dumps([{'cell': 0, 'band': 1, 'category': 'A', 'u': 1e-5}]))
    np.savez(ref / '0' / '0_128.npz', k=k, w=bands)
    cfg = {'dataset': {'expected_dataset_sha256': digest, 'grid_field': 'material_area_fraction_grid_64'}, 'model': {'name': 'fake', 'params': {}}}
    fixed, eigen = tmp_path / 'fixed', tmp_path / 'eigen'
    for folder in (fixed, eigen):
        folder.mkdir()
        (folder / 'config.resolved.yaml').write_text(yaml.safe_dump(cfg))
        torch.save({'state_dict': {}, 'output_shape': (len(k), 3),
                    'target_mean': torch.zeros(len(k), 3), 'target_std': torch.ones(len(k), 3)}, folder / 'model.pt')
    query = tmp_path / 'query.pt'
    torch.save({'state_dict': {}, 'model_args': {}, 'target_mean': np.zeros(3), 'target_std': np.ones(3)}, query)

    class FakeModel(torch.nn.Module):
        def forward(self, x, kvals=None):
            n = len(k) if kvals is None else len(kvals)
            z = torch.tensor([.2, .3, .4], dtype=torch.float32).repeat(n, 1)
            return z.unsqueeze(0) if kvals is None else z
        def dispersion(self, x, k_points):
            return torch.tensor([.2, .3, .4]).repeat(1, len(k_points), 1)

    monkeypatch.setattr(registry, 'build_model', lambda *a, **kw: FakeModel())
    monkeypatch.setattr(query_models, 'build_fno2d_query', lambda **kw: FakeModel())
    real_device = torch.device
    monkeypatch.setattr(torch, 'device', lambda name: real_device('cpu') if name == 'cuda' else real_device(name))
    monkeypatch.setattr(torch.cuda, 'is_available', lambda: True)
    monkeypatch.setattr(torch.cuda, 'synchronize', lambda: None)
    monkeypatch.setattr(torch.cuda, 'get_device_name', lambda: 'mock')
    result = evaluate(data, roster, ref, fixed, query, eigen, tmp_path / 'output')
    assert len(result['summary']) == 6
    assert result['summary']['continuous_query']['same_k_mre_pct'] < 1e-4
    assert result['summary']['continuous_query']['coarse_grid_b2_plus_mre_pct'] < 1e-4
    assert (tmp_path / 'output' / 'rows.json').is_file()
