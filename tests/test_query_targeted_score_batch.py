import numpy as np
import io
import json
import tarfile
import hashlib

from phc2d.query.targeted_score_batch import _reference_archive, _same_k_archive, paired_derivative, run, summarize


def test_summary_does_not_count_unknown_as_closed_or_determinate():
    common = {'model': 'm', 'method': 'gradient_16', 'group': 'random', 'band': 4,
              'model_gap': .001, 'reviewer_gap': .001, 'omission_overestimate': .01,
              'reviewer_same_k_mae': .002}
    rows = [{**common, 'reference_category': 'A', 'reference_gap': .003},
            {**common, 'reference_category': 'B', 'reference_gap': -.003},
            {**common, 'reference_category': 'C', 'reference_gap': -.00001}]
    result = summarize(rows)[0]
    assert (result['narrow'], result['closed'], result['unknown'], result['determinate_cases']) == (1, 1, 1, 2)


def test_derivative_comparison_resamples_matched_mothers():
    rows = []
    for seed in range(3):
        for cell in range(8):
            for group, value in [('teacher_freq', .1), ('teacher_grad', .08)]:
                rows.append({'model': f'{group}_seed{seed}', 'method': 'gradient_16', 'cell': cell,
                             'reference_category': 'A', 'omission_overestimate': value})
    result = paired_derivative(rows)
    assert result['assessable'] and np.isclose(result['relative_improvement'], .2)


def test_solver_archives_are_read_without_extracting(tmp_path):
    def add(tar, name, data):
        info = tarfile.TarInfo(name); info.size = len(data); tar.addfile(info, io.BytesIO(data))

    ref = tmp_path/'ref.tar.gz'
    with tarfile.open(ref, 'w:gz') as tar:
        add(tar, 'results/partial.jsonl', (json.dumps({'cell': 1})+'\n').encode())
        out = io.BytesIO(); np.savez_compressed(out, k=[[0, 0]], w=[[1, 2]])
        add(tar, 'results/1/1_128.npz', out.getvalue())
    same = tmp_path/'same.tar.gz'
    with tarfile.open(same, 'w:gz') as tar:
        add(tar, 'results/partial.jsonl', (json.dumps({'cell': 1, 'method_indices': {'m': [0]}})+'\n').encode())
        out = io.BytesIO(); np.savez_compressed(out, bands=[[1, 2]])
        add(tar, 'results/1.npz', out.getvalue())
    assert _reference_archive(ref)[1][2].shape == (1, 2)
    assert _same_k_archive(same)[1][0] == {'m': [0]}


def test_full_score_batch_joins_frozen_predictions_and_same_k_archives(tmp_path):
    def add(tar, name, data):
        info = tarfile.TarInfo(name); info.size = len(data); tar.addfile(info, io.BytesIO(data))

    reference = tmp_path/'reference.tar.gz'
    with tarfile.open(reference, 'w:gz') as tar:
        add(tar, 'results/partial.jsonl', (json.dumps({'cell': 1, 'gap': .003, 'u': .0001, 'category': 'A'})+'\n').encode())
        data = io.BytesIO(); np.savez_compressed(data, k=[[0, 0], [.1, 0]], w=[[1, 1.103], [1.1, 1.2]])
        add(tar, 'results/1/1_128.npz', data.getvalue())
    dirs, hashes, mapping = [], {}, {}
    for group in ('teacher_freq', 'teacher_grad'):
        for seed in range(3):
            path = tmp_path/f'{group}_seed{seed}'; path.mkdir(); dirs.append(path)
            (path/'manifest.json').write_text(json.dumps({'stage': 'frozen_predictions', 'mpb_reference_loaded': False,
                                                          'reviewer_original_f2b_gate': 'failed'}))
            nomination = {'review_query_count': 2, 'predicted_gap': .003, 'predicted_lower': 1.1,
                          'predicted_upper': 1.103, 'predicted_lower_k': [.1, 0], 'predicted_upper_k': [0, 0]}
            physical = {'gap': .003, 'review_frequencies': [[1, 1.103], [1.1, 1.2]]}
            row = {'cell': 1, 'band': 1, 'group': 'random',
                   'methods': {'gradient_16': {'nomination': nomination, 'physical_review': physical}}}
            (path/'partial.jsonl').write_text(json.dumps(row)+'\n')
            hashes[str(path)] = hashlib.sha256((path/'partial.jsonl').read_bytes()).hexdigest()
            mapping[path.name+'__gradient_16__review'] = [0, 1]
            mapping[path.name+'__gradient_16__model_edges'] = [1, 0]
    same = tmp_path/'same.tar.gz'
    with tarfile.open(same, 'w:gz') as tar:
        add(tar, 'results/partial.jsonl', (json.dumps({'cell': 1, 'method_indices': mapping})+'\n').encode())
        data = io.BytesIO(); np.savez_compressed(data, bands=[[1, 1.103], [1.1, 1.2]])
        add(tar, 'results/1.npz', data.getvalue())
    frozen = tmp_path/'freeze.json'; frozen.write_text(json.dumps({'prediction_sha256': hashes}))
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    result = run(dirs, [reference], [same], tmp_path/'out', freeze_manifest=frozen,
                 reference_sha256=[sha(reference)], same_k_sha256=[sha(same)])
    assert result['cases'] == 1 and result['score_rows'] == 6
    detailed = json.loads((tmp_path/'out/results.json').read_text())
    assert detailed['reviewer_f2b_gate'] == 'failed' and detailed['teacher_derivative_gradient_16']['assessable']
