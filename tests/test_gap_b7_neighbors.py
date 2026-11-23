import hashlib
import json

import numpy as np
from scipy.ndimage import gaussian_filter

from phc2d.data.gap_b7_neighbors import build


def test_refined_parent_identity_and_unique_variants(tmp_path):
    rng = np.random.default_rng(44)
    replay = tmp_path / "replay"
    (replay / "inputs").mkdir(parents=True)
    rows = [{"sample_id": str(i), "family": "test"} for i in range(21)]
    (replay / "inputs/manifest.json").write_text(json.dumps({"candidates": rows}))
    for i in (9, 10, 15, 20):
        mask = (gaussian_filter(rng.normal(size=(32, 32)), 2, mode="wrap") > 0).astype(np.uint8)
        np.save(replay / "inputs" / f"candidate_{i:04d}.npy", mask)
        parent = replay / "early/results" / f"candidate_{i:04d}"
        parent.mkdir(parents=True)
        (parent / "identity.json").write_text(json.dumps({"mask_sha256": hashlib.sha256(mask.tobytes()).hexdigest(),
                                                          "lower_band": 7, "frequency": .57}))
        (parent / "refinement.json").write_text(json.dumps({"numerical_gate": True,
            "sampled_grids_and_refinement": [{"lower_edge_frequency": .571, "upper_edge_frequency": .58}]}))
    result = build(replay, tmp_path / "out")
    assert len(result["candidates"]) == 32
    assert len({r["mask_key"] for r in result["candidates"]}) == 32
    assert {r["parent_index"] for r in result["candidates"]} == {9, 10, 15, 20}
    later = build(replay, tmp_path / "later", exclude=tmp_path / "out/candidates.npz")
    assert len(later["candidates"]) == 32
    assert not ({r["mask_key"] for r in later["candidates"]} & {r["mask_key"] for r in result["candidates"]})


def test_other_band_requires_verified_target_hit(tmp_path):
    import pytest

    replay = tmp_path / 'replay'
    (replay / 'inputs').mkdir(parents=True)
    (replay / 'inputs/manifest.json').write_text(json.dumps({'candidates': [{'sample_id': 's', 'source': 'F50'}]}))
    mask = (gaussian_filter(np.random.default_rng(3).normal(size=(32, 32)), 2, mode='wrap') > 0).astype(np.uint8)
    np.save(replay / 'inputs/candidate_0000.npy', mask)
    folder = replay / 'early/results/candidate_0000'
    folder.mkdir(parents=True)
    (folder / 'identity.json').write_text(json.dumps({'mask_sha256': hashlib.sha256(mask.tobytes()).hexdigest(),
                                                      'lower_band': 3, 'frequency': .46}))
    result = {'numerical_gate': True, 'target_hit': False, 'sampled_grids_and_refinement': [
        {'lower_edge_frequency': .45, 'upper_edge_frequency': .47}]}
    (folder / 'refinement.json').write_text(json.dumps(result))
    with pytest.raises(ValueError, match='parent refinement'):
        build(replay, tmp_path / 'fail', parent_indices=(0,), lower_band=3, frequency=.46,
              variants_per_parent=4, require_target_hit=True)
    result['target_hit'] = True
    (folder / 'refinement.json').write_text(json.dumps(result))
    generated = build(replay, tmp_path / 'out', parent_indices=(0,), lower_band=3, frequency=.46,
                      variants_per_parent=4, require_target_hit=True)
    assert len(generated['candidates']) == 4
    assert generated['frequency'] == .46
