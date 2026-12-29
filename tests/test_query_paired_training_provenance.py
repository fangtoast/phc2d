import hashlib
import json

import pytest

from phc2d.query.paired_training_provenance import verify


def test_provenance_requires_same_initial_backbone_within_seed(tmp_path):
    predictions, models = [], []
    for seed in range(3):
        for group in ('fixed', 'continuous'):
            model = tmp_path/f'{group}-{seed}-model'; model.mkdir()
            prediction = tmp_path/f'{group}-{seed}-prediction'; prediction.mkdir()
            (model/'model.pt').write_bytes(f'{group}-{seed}'.encode())
            checkpoint = hashlib.sha256((model/'model.pt').read_bytes()).hexdigest()
            (model/'results.json').write_text(json.dumps({'seed': seed, 'epochs_completed': 300,
                'requested_epochs': 300, 'test_labels_loaded': False, 'dataset_sha256': 'dataset',
                'initial_backbone_sha256': f'backbone-{seed}'}))
            (prediction/'manifest.json').write_text(json.dumps({'model_sha256': checkpoint,
                                                               'stage': 'frozen_predictions'}))
            predictions.append(prediction); models.append(model)
    assert verify(predictions, models, tmp_path/'ok.json')['status'] == 'paired_training_verified'
    data = json.loads((models[0]/'results.json').read_text()); data['initial_backbone_sha256'] = 'mismatch'
    (models[0]/'results.json').write_text(json.dumps(data))
    with pytest.raises(ValueError, match='backbones differ'):
        verify(predictions, models, tmp_path/'wrong.json')
