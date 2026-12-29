"""Verify model checkpoints, splits and paired initial backbones before MPB."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from phc2d.query.frozen_models import file_sha256


def verify(prediction_dirs, model_dirs, output):
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    if not prediction_dirs or len(prediction_dirs) != len(model_dirs):
        raise ValueError('prediction and training inventories differ')
    dataset, seeds, rows = set(), {}, []
    for prediction_dir, model_dir in zip(map(Path, prediction_dirs), map(Path, model_dirs)):
        prediction = json.loads((prediction_dir/'manifest.json').read_text(encoding='utf8'))
        training = json.loads((model_dir/'results.json').read_text(encoding='utf8'))
        sha = file_sha256(model_dir/'model.pt')
        if (prediction['model_sha256'] != sha or prediction['stage'] != 'frozen_predictions'
                or training['epochs_completed'] != training['requested_epochs']
                or training['epochs_completed'] != 300 or training['test_labels_loaded']):
            raise ValueError(f'prediction or training provenance mismatch: {prediction_dir}')
        seed = int(training['seed'])
        dataset.add(training['dataset_sha256'])
        seeds.setdefault(seed, set()).add(training['initial_backbone_sha256'])
        rows.append({'prediction': str(prediction_dir), 'model': str(model_dir), 'seed': seed,
                     'checkpoint_sha256': sha, 'backbone_sha256': training['initial_backbone_sha256']})
    if len(dataset) != 1 or set(seeds) != {0, 1, 2} or any(len(hashes) != 1 for hashes in seeds.values()):
        raise ValueError('training datasets or paired initial backbones differ')
    result = {'status': 'paired_training_verified', 'dataset_sha256': next(iter(dataset)),
              'initial_backbone_by_seed': {str(seed): next(iter(hashes)) for seed, hashes in seeds.items()},
              'models': rows}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--predictions', nargs='+', type=Path, required=True)
    parser.add_argument('--models', nargs='+', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(verify(args.predictions, args.models, args.output)))


if __name__ == '__main__':
    main()
