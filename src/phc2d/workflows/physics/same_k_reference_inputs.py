"""Freeze the union of model and reviewer points before MPB evaluation."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def _sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def prepare(reference_roster, prediction_dirs, output):
    """Map each frozen prediction to its cell and preserve every method."""
    reference_roster, output = Path(reference_roster), Path(output)
    if output.exists():
        raise FileExistsError(output)
    source = json.loads(reference_roster.read_text(encoding='utf8'))
    reference = {int(r['cell']): r for r in source['rows']}
    if not reference or len(reference) != len(source['rows']) or not prediction_dirs:
        raise ValueError('invalid reference or prediction inventory')
    named = {cell: {} for cell in reference}
    hashes = {}
    for path in map(Path, prediction_dirs):
        manifest = json.loads((path/'manifest.json').read_text(encoding='utf8'))
        result = json.loads((path/'results.json').read_text(encoding='utf8'))
        records = [json.loads(line) for line in (path/'partial.jsonl').read_text(encoding='utf8').splitlines()]
        if (manifest['stage'] != 'frozen_predictions' or manifest['mpb_reference_loaded']
                or result['completed'] != result['expected'] or len(records) != result['completed']
                or {int(r['cell']) for r in records} != set(reference)):
            raise ValueError(f'incomplete frozen predictions: {path}')
        hashes[str(path)] = _sha(path/'partial.jsonl')
        for record in records:
            cell = int(record['cell'])
            if int(record['band']) != int(reference[cell]['band']):
                raise ValueError('prediction band differs from frozen reference')
            for method, data in record['methods'].items():
                nomination = data['nomination']
                prefix = path.name + '__' + method
                named[cell][prefix + '__review'] = nomination['review_k']
                named[cell][prefix + '__model_edges'] = [nomination['predicted_lower_k'], nomination['predicted_upper_k']]
            if 'full_eigen' in record:
                full = record['full_eigen']
                named[cell][path.name + '__full_eigen_edges'] = [full['lower_k'], full['upper_k']]
    rows = [{'cell': cell, 'band': row['band'], 'group': row['group'],
             'structure': row['structure'], 'named_points': named[cell]}
            for cell, row in reference.items()]
    output.mkdir(parents=True)
    roster = output/'roster.json'
    roster.write_text(json.dumps({'rows': rows}), encoding='utf8')
    manifest = {'reference_roster_sha256': _sha(reference_roster), 'prediction_sha256': hashes,
                'roster_sha256': _sha(roster), 'cases': len(rows),
                'scope': 'same-k MPB points frozen before same-k solver execution'}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference-roster', required=True, type=Path)
    parser.add_argument('--predictions', nargs='+', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(prepare(args.reference_roster, args.predictions, args.output)))


if __name__ == '__main__':
    main()
