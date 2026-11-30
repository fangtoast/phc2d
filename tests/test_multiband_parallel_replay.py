"""Check disjoint candidate replay and numerical protocol propagation."""
import json
from pathlib import Path
from types import SimpleNamespace

from phc2d.workflows.inverse.conditional_generation import band_replay as replay


def test_pair_replay_keeps_selected_candidates_and_protocol(tmp_path, monkeypatch):
    inputs = tmp_path / 'inputs'
    pair = inputs / 'b4_b5'
    pair.mkdir(parents=True)
    (pair / 'selected.npz').write_bytes(b'frozen')
    commands = []

    def fake_run(command, **kwargs):
        commands.append(command)
        output = Path(command[command.index('--output') + 1])
        output.mkdir(parents=True)
        if 'coarse' in command:
            (output / 'scores.json').write_text('[]')
        else:
            (output / 'refinement.json').write_text(json.dumps({'target_hit': True}))
        return SimpleNamespace(returncode=0)

    def fake_select(source, scores, output, limit):
        output.mkdir()
        return {'selected': [{'coarse_id': 'candidate_0000', 'mask_file': 'cell.npy'},
                             {'coarse_id': 'candidate_0001', 'mask_file': 'other.npy'}]}

    monkeypatch.setattr(replay.subprocess, 'run', fake_run)
    monkeypatch.setattr(replay, 'select_for_refinement', fake_select)
    protocol = {'base_resolution': 128, 'resolution_levels': [160, 192], 'grid_sides': [9, 17, 25, 33]}
    result = replay.replay_pair(inputs, tmp_path / 'out', 4, .57, protocol)
    assert result['passed'] == 2 and len(commands) == 3
    assert all('--fine-sampling-gate' in command for command in commands[1:])
    assert commands[1][commands[1].index('--grid-sides') + 1:] == ['9', '17', '25', '33', '--fine-sampling-gate']
