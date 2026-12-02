import json
import hashlib
from types import SimpleNamespace

import numpy as np
import pytest

from phc2d.workflows.inverse.active_learning.refinement_batch import run


def test_pack_executes_every_candidate_and_reports_failure(tmp_path, monkeypatch):
    inputs = tmp_path / "inputs"
    inputs.mkdir()
    mask = np.array([[0, 1], [1, 0]], dtype=np.uint8)
    digest = hashlib.sha256(mask.tobytes()).hexdigest()
    for i in range(5):
        np.save(inputs / f"candidate_{i:04d}.npy", mask)
    (inputs / "manifest.json").write_text(json.dumps({"lower_band": 7,
        "candidates": [{"index": i, "mask_sha256": digest} for i in range(5)]}))
    commands = []

    def fake(command, **kwargs):
        commands.append(command)
        return SimpleNamespace(returncode=1 if "candidate_0003.npy" in command[6] else 0)

    monkeypatch.setattr("phc2d.workflows.inverse.active_learning.refinement_batch.subprocess.run", fake)
    result = run(inputs, tmp_path / "out", start=1, stop=5, workers=2, lower_band=7, frequency=.57)
    assert len(commands) == 4
    assert [r["index"] for r in result["candidates"]] == [1, 2, 3, 4]
    assert result["candidates"][2]["status"] == "failed"
    assert (tmp_path / "out/pack_0001_0005.json").is_file()
    with pytest.raises(ValueError):
        run(inputs, tmp_path / "invalid", start=0, stop=6, workers=1, lower_band=7, frequency=.57)


def test_pack_uses_each_frozen_band_for_shared_refinements(tmp_path, monkeypatch):
    inputs = tmp_path / 'inputs'
    inputs.mkdir()
    mask = np.array([[0, 1], [1, 0]], dtype=np.uint8)
    digest = hashlib.sha256(mask.tobytes()).hexdigest()
    for index in range(2):
        np.save(inputs / f'candidate_{index:04d}.npy', mask)
    rows = [{'index': 0, 'mask_sha256': digest, 'lower_band': 3, 'frequencies': [.44, .49]},
            {'index': 1, 'mask_sha256': digest, 'lower_band': 7, 'frequencies': [.56, .59]}]
    (inputs / 'manifest.json').write_text(json.dumps({'candidates': rows}))
    commands = []
    def fake(command, **kwargs):
        commands.append(command)
        return SimpleNamespace(returncode=0)
    monkeypatch.setattr('phc2d.workflows.inverse.active_learning.refinement_batch.subprocess.run', fake)
    result = run(inputs, tmp_path / 'out', start=0, stop=2, workers=2, lower_band=None, frequency=None)
    assert all(row['status'] == 'completed' for row in result['candidates'])
    assert {(cmd[cmd.index('--lower-band') + 1], cmd[cmd.index('--frequency') + 1]) for cmd in commands} == {
        ('3', '0.44'), ('7', '0.56')}


def test_pack_reuses_verified_dense_result_without_launching_solver(tmp_path, monkeypatch):
    inputs, output = tmp_path / 'inputs', tmp_path / 'output'
    inputs.mkdir()
    folder = output / 'candidate_0000'
    folder.mkdir(parents=True)
    mask = np.array([[0, 1], [1, 0]], dtype=np.uint8)
    digest = hashlib.sha256(mask.tobytes()).hexdigest()
    np.save(inputs / 'candidate_0000.npy', mask)
    manifest = {'candidates': [{'index': 0, 'mask_sha256': digest, 'lower_band': 3, 'frequencies': [.44, .49]}]}
    (inputs / 'manifest.json').write_text(json.dumps(manifest))
    (folder / 'identity.json').write_text(json.dumps({'mask_sha256': digest, 'lower_band': 3, 'frequency': .44}))
    (folder / 'refinement.json').write_text(json.dumps({'numerical_gate': True}))
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    (output / 'dense_cache.json').write_text(json.dumps({'current_manifest_sha256': sha(inputs / 'manifest.json'),
        'reused': [{'index': 0, 'prior_identity_sha256': sha(folder / 'identity.json'),
                    'prior_result_sha256': sha(folder / 'refinement.json')}]}))
    def unexpected_solver(*_args, **_kwargs):
        raise AssertionError('cached candidate must not launch MPB')
    monkeypatch.setattr('phc2d.workflows.inverse.active_learning.refinement_batch.subprocess.run', unexpected_solver)
    result = run(inputs, output, start=0, stop=1, workers=1, lower_band=None, frequency=None)
    assert result['candidates'][0]['reused'] is True
    (folder / 'refinement.json').write_text('{}')
    with pytest.raises(ValueError, match='identity changed'):
        run(inputs, output, start=0, stop=1, workers=1, lower_band=None, frequency=None)
