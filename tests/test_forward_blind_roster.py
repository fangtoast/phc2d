"""Freeze independent geometry only, including near-duplicate rejection."""

import json
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pytest
import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.full_cell_raster import build_full_cell_raster_pyramid
from phc2d.generators.full_cell_latent import generate_unified_fourier_binary
from phc2d.workflows.forward.band_diagnostics import blind_roster

from phc2d.workflows.forward.band_diagnostics.blind_roster import RosterIndex


def test_blind_roster_rejects_reused_seed_and_d4_translation_to_existing_or_new_parent():
    original = np.zeros((16, 16), dtype=bool)
    original[2:5, 1:8] = True
    original[3, 8] = True
    index = RosterIndex(["k5"], {0}, original[None], capacity=2, max_fraction=0.005)
    assert index.max_pixels == 1
    new = np.zeros_like(original)
    new[2:12, 7:11] = True
    assert index.admit(dict(parent_seed_u64="0", sample_id="a"), new)["reason"] == "reused_seed_or_id"
    rotated = np.roll(np.fliplr(np.rot90(original)), (4, 2), axis=(0, 1))
    rotated[0, 0] ^= True
    duplicate = index.admit(dict(parent_seed_u64="1", sample_id="b"), rotated)
    assert duplicate["matches"] == [dict(sample_id="k5", distance_pixels=1)]
    assert index.admit(dict(parent_seed_u64="2", sample_id="c"), new) is None
    duplicate = index.admit(dict(parent_seed_u64="3", sample_id="d"), np.rot90(new))
    assert duplicate["matches"] == [dict(sample_id="c", distance_pixels=0)]
    new[0, :2] = True
    assert index.admit(dict(parent_seed_u64="4", sample_id="e"), new) is None


@pytest.mark.parametrize("limit", [1, 2])
def test_unlabeled_reference_and_ascending_same_stratum_replacements(tmp_path, monkeypatch, limit):
    h5py = pytest.importorskip("h5py")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "")
    monkeypatch.setattr(blind_roster.os, "sched_getaffinity", lambda pid: {0}, raising=False)
    monkeypatch.setattr(blind_roster, "ProcessPoolExecutor", ThreadPoolExecutor)
    generator = dict(fourier_cutoff=2, material_fraction_strata=4, audit_resolution=32)
    # Force the first proposal to collide geometrically with a differently named parent.
    first = generate_unified_fourier_binary("candidate_000000", master_seed=12,
                                            material_fraction_bin=0, config=generator)
    grid = build_full_cell_raster_pyramid(first, resolutions=[16], source_resolution=32)
    with h5py.File("reference.h5", "w") as h:
        h["sample_id"] = [b"original"]
        h["area"] = grid.grids[16][None]
    dataset = dict(output_path="reference.h5", sample_count=1, seed=7, lane="binary_fourier",
                   raster_contract=dict(source_resolution=32, method="master_block_mean_v1"))
    source = tmp_path / "source.yaml"
    source.write_bytes(yaml.safe_dump(dict(generator=generator, dataset=dataset)).encode())
    config = dict(experiment_id="mini", role="blind_geometry_roster", master_seed=12,
                  sample_id_prefix="candidate", grid_field="area", generation_config=str(source),
                  generation_config_sha256_lf=file_sha256(source), workers=1, per_stratum=1,
                  reference_sha256=file_sha256("reference.h5"), max_candidates_per_stratum=limit,
                  selection="first_unseen_within_stratum_by_ascending_index",
                  binary_threshold=0.5, reject_aligned_hamming_le=0.005, wall_time_limit_s=60)
    path = tmp_path / "roster.yaml"
    path.write_text(yaml.safe_dump(config), encoding="utf-8")
    if limit == 1:
        with pytest.raises(RuntimeError, match="incomplete"):
            blind_roster.run(path)
        result = next(tmp_path.rglob("results.json"))
        assert json.loads(result.read_text(encoding="utf-8"))["status"] == "blocked"
        return
    out = blind_roster.run(path)
    roster = (out / "blind_roster.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(line)["candidate_index"] for line in roster] == [1, 2, 3, 4]
    assert [json.loads(line)["stratum"] for line in roster] == [1, 2, 3, 0]
    result = json.loads((out / "results.json").read_text(encoding="utf-8"))
    assert result["status"] == "frozen_unlabeled" and not result["development_permitted"]
    assert result["sha256"]["blind_roster.jsonl"] == file_sha256(out / "blind_roster.jsonl")
