"""Build MPB reference inputs only after all prediction files are frozen."""
from __future__ import annotations

import argparse
import hashlib
import json
import tarfile
from pathlib import Path

from phc2d.workflows.physics.query_coarse import coarse_grid


def _sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def read_coarse_archive(archive, *, structure_sha256):
    """Read ordered coarse spectra from a frozen solver archive."""
    with tarfile.open(archive, 'r:gz') as bundle:
        manifest_file = bundle.extractfile('results/manifest.json')
        if manifest_file is None or json.load(manifest_file)['source_sha256'] != structure_sha256:
            raise ValueError('coarse spectrum and source geometry hash differ')
        stream = bundle.extractfile('results/partial.jsonl')
        if stream is None:
            raise ValueError('coarse archive lacks spectra')
        rows = [json.loads(line) for line in stream]
    if any(row['candidate_index'] != i for i, row in enumerate(rows)):
        raise ValueError('coarse candidate order mismatch')
    return rows


def prepare(selection_path, structure_paths, coarse_archives, prediction_dirs, output, *,
            selection_sha256, coarse_sha256):
    """Pin all predictions, then expose the selected independent MPB references."""
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    if _sha(selection_path) != selection_sha256 or len(structure_paths) != len(coarse_archives):
        raise ValueError('frozen selection or source count mismatch')
    if len(coarse_archives) != len(coarse_sha256) or any(_sha(p) != h for p, h in zip(coarse_archives, coarse_sha256)):
        raise ValueError('coarse archive hash mismatch')
    selection = json.loads(Path(selection_path).read_text(encoding='utf8'))
    if not selection['complete'] or not selection['rows'] or not prediction_dirs:
        raise ValueError('selection and prediction inventory must be complete')
    selected_ids = {(int(row['id']), int(row['pair']), row['group']) for row in selection['rows']}
    if len(selected_ids) != len(selection['rows']):
        raise ValueError('duplicate selected identities')
    prediction_hashes = {}
    for directory in map(Path, prediction_dirs):
        manifest = json.loads((directory / 'manifest.json').read_text(encoding='utf8'))
        result = json.loads((directory / 'results.json').read_text(encoding='utf8'))
        lines = (directory / 'partial.jsonl').read_text(encoding='utf8').splitlines()
        if (manifest['stage'] != 'frozen_predictions' or manifest['mpb_reference_loaded']
                or result['completed'] != result['expected']
                or result['completed'] != len(selection['rows']) or len(lines) != len(selection['rows'])):
            raise ValueError(f'incomplete frozen predictions: {directory}')
        identities = {(int(r['cell']), int(r['band']), r['group']) for r in map(json.loads, lines)}
        if identities != selected_ids:
            raise ValueError(f'prediction identities differ from selection: {directory}')
        prediction_hashes[str(directory)] = _sha(directory / 'partial.jsonl')
    structures, spectra = [], []
    for structure_path, archive in zip(structure_paths, coarse_archives):
        structures.extend(json.loads(line) for line in Path(structure_path).read_text(encoding='utf8').splitlines())
        spectra.extend(read_coarse_archive(archive, structure_sha256=_sha(structure_path)))
    if len(structures) != len(spectra):
        raise ValueError('geometry and coarse spectrum counts differ')
    rows, seen = [], set()
    for entry in selection['rows']:
        i, band = int(entry['id']), int(entry['pair'])
        if i in seen or not 0 <= i < len(structures) or not 1 <= band <= 9:
            raise ValueError('invalid selected reference identity')
        seen.add(i)
        rows.append({'cell': i, 'band': band, 'group': entry['group'],
                     'structure': structures[i], 'coarse_bands': spectra[i]['spectrum']})
    output.mkdir(parents=True)
    roster = output / 'roster.json'
    roster.write_text(json.dumps({'rows': rows, 'k_points': coarse_grid().tolist()}), encoding='utf8')
    manifest = {'selection_sha256': selection_sha256, 'coarse_sha256': list(coarse_sha256),
                'structure_sha256': [_sha(p) for p in structure_paths], 'prediction_sha256': prediction_hashes,
                'roster_sha256': _sha(roster), 'cases': len(rows),
                'scope': 'frozen model predictions precede independent MPB reference'}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--selection', type=Path, required=True)
    parser.add_argument('--selection-sha256', required=True)
    parser.add_argument('--structures', type=Path, nargs='+', required=True)
    parser.add_argument('--coarse-archives', type=Path, nargs='+', required=True)
    parser.add_argument('--coarse-sha256', nargs='+', required=True)
    parser.add_argument('--predictions', type=Path, nargs='+', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(args.selection, args.structures, args.coarse_archives, args.predictions,
                             args.output, selection_sha256=args.selection_sha256, coarse_sha256=args.coarse_sha256)))


if __name__ == '__main__':
    main()
