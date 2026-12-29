import json
from pathlib import Path

import h5py
import numpy as np
import pytest
import yaml

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.verified_gap_geometry import export
from phc2d.inverse.generative.verified_diffusion import audit_condition_plan, condition_arrays, create_condition_plan, evaluation_requests, generate, load_geometry, train


def test_v51_formal_configs_preserve_requests_and_shared_contract():
    root = Path(__file__).resolve().parents[1] / 'configs/research'
    configs = [yaml.safe_load((root / f'exp_inv_027_v51_{name}.yaml').read_text(encoding='utf8'))
               for name in ('unet_pair', 'unet_frequency', 'dit', 'cvae')]
    first = configs[0]
    for config in configs:
        assert config['dataset_manifest_sha256'] == first['dataset_manifest_sha256']
        assert config['excluded_frequency_intervals'] == first['excluded_frequency_intervals']
        assert len(config['evaluation']['main_requests']) == 17
        assert len(config['evaluation']['reserved_requests']) == 8
        assert len(evaluation_requests(config, 'all')) == 25
        assert config['training']['steps'] == 50000 and config['training']['batch_size'] == 64
        for target in config['evaluation']['reserved_requests']:
            assert any(a <= target['frequency'] <= b for a, b in
                       config['excluded_frequency_intervals'][target['lower_band']])
    assert len(first['evaluation']['conditions']) == 3
    assert len(configs[1]['evaluation']['conditions']) == 6
    assert not first['training']['frequency_condition'] and configs[1]['training']['frequency_condition']


def _dataset(tmp_path):
    source, output = tmp_path / 'source', tmp_path / 'geometry'
    source.mkdir()
    rows = []
    with h5py.File(source / 'positive.h5', 'w') as h:
        for i, split in enumerate(('development', 'development', 'validation', 'test')):
            mask = np.zeros((8, 8), dtype=np.uint8)
            mask[i:i + 2, i:i + 2] = 1
            mask[0, i] = 1
            row = {'mask_key': hash_raster_content(mask, material_kind='binary'), 'split': split,
                   'group': f'g{i}', 'lower_band': 1, 'valid_pairs': [1],
                   'lower': .1, 'upper': .3, 'uncertainty': .001}
            g = h.create_group(f'sample_{i:06d}')
            g['binary_mask'] = mask
            g.attrs['record_json'] = json.dumps(row)
            rows.append(row)
    manifest = {'structures': len(rows), 'records': rows,
                'positive_h5_sha256': file_sha256(source / 'positive.h5')}
    (source / 'manifest.json').write_text(json.dumps(manifest))
    export(source, output)
    return output, rows


def test_condition_arrays_respect_split_and_frequency_holdout(tmp_path):
    _, rows = _dataset(tmp_path)
    indices, conditions = condition_arrays(rows, split='development', count=200, seed=7,
                                           num_pairs=1, exclusions={1: [(.15, .16)]})
    assert set(indices) <= {0, 1}
    assert conditions.shape == (200, 5)
    assert np.all(conditions[:, 0] == 1) and np.all(conditions[:, 2] == 1)
    assert np.all((conditions[:, 1] < .15) | (conditions[:, 1] > .16))
    assert len(np.unique(conditions[:, 1])) > 190


def test_float32_conditions_must_remain_inside_certified_gap():
    rows = [{'split': 'development', 'lower_band': 1, 'group': 'g', 'valid_pairs': [1],
             'lower': .3, 'upper': .30000000001, 'uncertainty': 0, 'mask_key': 'a'}]
    with pytest.raises(ValueError, match='unable to draw float32 conditions'):
        condition_arrays(rows, split='development', count=2, seed=1, num_pairs=1, exclusions={})


def test_unrepresentable_intervals_are_resampled_deterministically():
    base = {'split': 'development', 'lower_band': 1, 'valid_pairs': [1], 'uncertainty': 0}
    rows = [dict(base, group='narrow', mask_key='a', lower=.3, upper=.30000000001),
            dict(base, group='wide', mask_key='b', lower=.3, upper=.4)]
    a, conditions = condition_arrays(rows, split='development', count=100, seed=9, num_pairs=1, exclusions={})
    b, repeated = condition_arrays(rows, split='development', count=100, seed=9, num_pairs=1, exclusions={})
    assert np.all(a == 1) and np.all((conditions[:, 1] > .3) & (conditions[:, 1] < .4))
    np.testing.assert_array_equal(a, b)
    np.testing.assert_array_equal(conditions, repeated)


@pytest.mark.parametrize("flow", [False, True])
def test_training_and_unfiltered_sampling_smoke(tmp_path, monkeypatch, flow):
    torch = pytest.importorskip('torch')
    torch.set_num_threads(1)
    data, _ = _dataset(tmp_path)
    source_hash = file_sha256(data / 'certified_manifest.json')
    config = {'experiment_id': 'smoke', 'dataset_manifest_sha256': source_hash,
              'excluded_frequency_intervals': {1: [[.15, .16]]},
              'model': {'input_shape': [1, 8, 8], 'condition_dim': 5, 'base_channels': 4,
                        'depth': 1, 'time_embedding_dim': 16, 'use_attention': False},
              'diffusion': {'num_train_timesteps': 4, 'schedule': 'cosine'},
              'training': {'num_pairs': 1, 'steps': 1, 'batch_size': 2,
                           'validation_interval': 1, 'validation_count': 2, 'learning_rate': .0002}}
    if flow:
        config['training']['objective'] = 'flow_matching'
        config['flow_steps'] = 3
    path = tmp_path / 'config.yaml'
    path.write_text(yaml.safe_dump(config))
    monkeypatch.setenv('PHC2D_DEPLOYED_GIT_COMMIT', 'training-commit')
    result = train(data, path, tmp_path / 'trained', seed=9, device='cpu')
    assert result['steps'] == 1
    checkpoint_hash = file_sha256(tmp_path / 'trained/checkpoint_last.pt')
    assert train(data, path, tmp_path / 'trained', seed=9, device='cpu', resume=True)['steps'] == 1
    assert file_sha256(tmp_path / 'trained/checkpoint_last.pt') == checkpoint_hash
    initial = tmp_path / 'trained/checkpoint_best.pt'
    initial_hash = file_sha256(initial)
    with pytest.raises(ValueError, match='initial checkpoint hash'):
        train(data, path, tmp_path / 'bad_initial', seed=9, device='cpu',
              initialize_from=initial, initialize_sha256='wrong')
    train(data, path, tmp_path / 'initialized', seed=9, device='cpu',
          initialize_from=initial, initialize_sha256=initial_hash)
    warm = torch.load(tmp_path / 'initialized/checkpoint_last.pt', weights_only=False)
    assert warm['resolved']['initial_checkpoint_sha256'] == initial_hash
    assert warm['step'] == 1 and len(warm['history']) == 1
    assert file_sha256(initial) == initial_hash
    with pytest.raises(ValueError, match='resume config'):
        train(data, path, tmp_path / 'trained', seed=10, device='cpu', resume=True)
    with np.load(tmp_path / 'trained/condition_plan.npz') as plan:
        assert set(plan['train_index']) <= {0, 1}
        assert set(plan['validation_index']) == {2}
    request = {'lower_band': 1, 'frequency': .2}
    with pytest.raises(ValueError, match='sampling config differs'):
        generate(tmp_path / 'trained/checkpoint_best.pt', tmp_path / 'invalid_samples',
                 conditions=[request], count=2, seed=11, device='cpu', batch_size=2, expected_config={})
    assert not (tmp_path / 'invalid_samples').exists()
    with pytest.raises(ValueError, match='invalid generation condition'):
        generate(tmp_path / 'trained/checkpoint_best.pt', tmp_path / 'missing_frequency',
                 conditions=[{'lower_band': 1, 'frequency': None}], count=2, seed=11,
                 device='cpu', batch_size=2)
    assert not (tmp_path / 'missing_frequency').exists()
    manifest = generate(tmp_path / 'trained/checkpoint_best.pt', tmp_path / 'samples',
                        conditions=[request, request], count=2, seed=11, device='cpu', batch_size=2,
                        expected_config=config)
    assert manifest['filtering'] is False and manifest['shared_noise_across_conditions']
    with np.load(tmp_path / 'samples/condition_00.npz') as a, np.load(tmp_path / 'samples/condition_01.npz') as b:
        np.testing.assert_array_equal(a['raw'], b['raw'])
        assert a['binary_mask'].shape == (2, 8, 8)
    monkeypatch.setenv('PHC2D_DEPLOYED_GIT_COMMIT', 'different-commit')
    with pytest.raises(ValueError, match='code commit differs'):
        generate(tmp_path / 'trained/checkpoint_best.pt', tmp_path / 'different_code',
                 conditions=[request], count=2, seed=11, device='cpu', batch_size=2)
    with pytest.raises(ValueError, match='resume config'):
        train(data, path, tmp_path / 'trained', seed=9, device='cpu', resume=True)
    monkeypatch.setenv('PHC2D_DEPLOYED_GIT_COMMIT', 'training-commit')

    plan_path = tmp_path / 'shared.npz'
    digest = create_condition_plan(data, path, plan_path, seed=9)
    audit = audit_condition_plan(data, path, plan_path, seed=9, expected_sha256=digest)
    assert audit['splits']['train']['count'] == 2
    with np.load(plan_path, allow_pickle=False) as plan:
        corrupted = {key: plan[key] for key in plan.files}
    corrupted['train_condition'][0, 1] = .155
    bad_plan = tmp_path / 'leaked.npz'
    np.savez_compressed(bad_plan, **corrupted)
    with pytest.raises(ValueError, match='held-out'):
        audit_condition_plan(data, path, bad_plan, seed=9, expected_sha256=file_sha256(bad_plan))
    config['training']['frequency_condition'] = False
    path.write_text(yaml.safe_dump(config))
    with pytest.raises(ValueError, match='hash mismatch'):
        train(data, path, tmp_path / 'wrong', seed=9, device='cpu', condition_plan=plan_path,
              condition_plan_sha256='wrong')
    train(data, path, tmp_path / 'pair_only', seed=9, device='cpu', condition_plan=plan_path,
          condition_plan_sha256=digest)
    assert file_sha256(tmp_path / 'pair_only/condition_plan.npz') == digest
    generate(tmp_path / 'pair_only/checkpoint_best.pt', tmp_path / 'pair_samples',
             conditions=[request, {'lower_band': 1, 'frequency': None}, {'lower_band': 1}], count=2, seed=11,
             device='cpu', batch_size=2)
    with np.load(tmp_path / 'pair_samples/condition_00.npz') as legacy:
        for name in ('condition_01.npz', 'condition_02.npz'):
            with np.load(tmp_path / 'pair_samples' / name) as current:
                np.testing.assert_array_equal(legacy['raw'], current['raw'])
                np.testing.assert_array_equal(legacy['binary_mask'], current['binary_mask'])
    second = generate(tmp_path / 'pair_only/checkpoint_best.pt', tmp_path / 'pair_samples_second',
                      conditions=[request], count=2, seed=11, device='cpu', batch_size=2, noise_offset=2)
    first = json.loads((tmp_path / 'pair_samples/manifest.json').read_text())
    assert set(first['noise_ids']).isdisjoint(second['noise_ids'])
    with np.load(tmp_path / 'pair_samples/condition_00.npz') as a, np.load(tmp_path / 'pair_samples_second/condition_00.npz') as b:
        assert not np.array_equal(a['raw'], b['raw'])
        combined = np.concatenate([a['raw'], b['raw']])
    generate(tmp_path / 'pair_only/checkpoint_best.pt', tmp_path / 'pair_samples_combined',
             conditions=[request], count=4, seed=11, device='cpu', batch_size=2)
    with np.load(tmp_path / 'pair_samples_combined/condition_00.npz') as combined_batch:
        np.testing.assert_array_equal(combined, combined_batch['raw'])


def test_geometry_identity_cannot_be_silently_changed(tmp_path):
    data, _ = _dataset(tmp_path)
    with pytest.raises(ValueError, match='identity mismatch'):
        load_geometry(data, source_manifest_sha256='wrong')


@pytest.mark.parametrize('name', ['conditional_patch_dit', 'periodic_seam_dit', 'conditional_vae_grid'])
def test_other_models_train_and_generate(tmp_path, name):
    torch = pytest.importorskip('torch')
    torch.set_num_threads(1)
    data, _ = _dataset(tmp_path)
    params = {'input_shape': [1, 8, 8], 'condition_dim': 5}
    if name == 'conditional_vae_grid':
        params.update(latent_dim=4, base_channels=4, depth=1)
    else:
        params.update(patch_size=4, width=16, depth=1, heads=4)
    config = {'experiment_id': 'smoke', 'dataset_manifest_sha256': file_sha256(data / 'certified_manifest.json'),
              'excluded_frequency_intervals': {1: [[.15, .16]]}, 'model_name': name, 'model': params,
              'diffusion': {'num_train_timesteps': 4, 'schedule': 'cosine'},
              'training': {'num_pairs': 1, 'steps': 2, 'batch_size': 2, 'validation_interval': 1,
                           'validation_count': 2, 'learning_rate': .0002, 'retain_steps': [1]}}
    path = tmp_path / 'config.yaml'
    path.write_text(yaml.safe_dump(config))
    train(data, path, tmp_path / 'trained', seed=9, device='cpu')
    assert (tmp_path / 'trained/checkpoint_step_1.pt').is_file()
    generate(tmp_path / 'trained/checkpoint_best.pt', tmp_path / 'samples',
             conditions=[{'lower_band': 1, 'frequency': .2}], count=2, seed=11, device='cpu', batch_size=2)
    with np.load(tmp_path / 'samples/condition_00.npz') as samples:
        assert samples['binary_mask'].shape == (2, 8, 8)
        if name == 'conditional_vae_grid':
            np.testing.assert_array_equal(samples['binary_mask'], samples['raw'] > .5)


@pytest.mark.parametrize('name', ['periodic_conditional_ddpm_grid', 'conditional_patch_dit', 'periodic_seam_dit', 'conditional_vae_grid'])
def test_interrupted_training_resumes_from_last_complete_checkpoint(tmp_path, monkeypatch, name):
    torch = pytest.importorskip('torch')
    torch.set_num_threads(1)
    data, _ = _dataset(tmp_path)
    config = {'experiment_id': 'smoke', 'dataset_manifest_sha256': file_sha256(data / 'certified_manifest.json'),
              'excluded_frequency_intervals': {1: [[.15, .16]]},
              'model': {'input_shape': [1, 8, 8], 'condition_dim': 5, 'base_channels': 4,
                        'depth': 1, 'time_embedding_dim': 16, 'use_attention': False},
              'diffusion': {'num_train_timesteps': 4, 'schedule': 'cosine'},
              'training': {'num_pairs': 1, 'steps': 2, 'batch_size': 2,
                           'validation_interval': 1, 'validation_count': 2, 'learning_rate': .0002}}
    config['model_name'] = name
    if name in ('conditional_patch_dit', 'periodic_seam_dit'):
        config['model'] = {'input_shape': [1, 8, 8], 'condition_dim': 5,
                           'patch_size': 4, 'width': 16, 'depth': 1, 'heads': 4}
    elif name == 'conditional_vae_grid':
        config['model'] = {'input_shape': [1, 8, 8], 'condition_dim': 5,
                           'latent_dim': 4, 'base_channels': 4, 'depth': 1}
    path = tmp_path / 'config.yaml'
    path.write_text(yaml.safe_dump(config))
    train(data, path, tmp_path / 'uninterrupted', seed=9, device='cpu')
    original_save, last_writes = torch.save, []

    def interrupt_second_last_checkpoint(value, destination, *args, **kwargs):
        if str(destination).endswith('checkpoint_last.tmp'):
            last_writes.append(str(destination))
            if len(last_writes) == 2:
                raise RuntimeError('simulated interruption')
        return original_save(value, destination, *args, **kwargs)

    monkeypatch.setattr(torch, 'save', interrupt_second_last_checkpoint)
    with pytest.raises(RuntimeError, match='simulated interruption'):
        train(data, path, tmp_path / 'interrupted', seed=9, device='cpu')
    monkeypatch.setattr(torch, 'save', original_save)
    train(data, path, tmp_path / 'interrupted', seed=9, device='cpu', resume=True)
    expected = torch.load(tmp_path / 'uninterrupted/checkpoint_last.pt', weights_only=False)
    actual = torch.load(tmp_path / 'interrupted/checkpoint_last.pt', weights_only=False)
    assert expected['step'] == actual['step'] == 2
    for key in expected['state_dict']:
        torch.testing.assert_close(expected['state_dict'][key], actual['state_dict'][key], rtol=0, atol=0)
