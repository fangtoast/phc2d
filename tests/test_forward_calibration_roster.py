"""Only synthetic, unlabeled geometries enter these pre-solver contract checks."""

import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
import pytest
import yaml

from phc2d.data.full_cell_generation import prepare_full_cell_sample_plan
from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.full_cell_raster import build_full_cell_raster_pyramid
from phc2d.generators.full_cell import build_full_cell_structure_spec
from phc2d.generators.full_cell_latent import generate_unified_fourier_binary
from phc2d.workflows.forward.band_diagnostics.calibration_roster import run


def _prepare(root, collision=None, existing_plan=None):
    h5py = pytest.importorskip("h5py")
    template = Path("configs/research/full_cell_binary_fourier_k5_bz9_10000_xingyi_v1.yaml")
    config = yaml.safe_load(template.read_text(encoding="utf-8"))
    config["generator"].update(fourier_cutoff=2, plan_workers=1)
    dataset = config["dataset"]
    source = root / "reference.yaml"
    ref = root / "reference.h5"
    dataset.update(output_path=str(ref), sample_count=1)
    source.write_text(yaml.safe_dump(config), encoding="utf-8")
    first = generate_unified_fourier_binary(
        "合成_000000", master_seed=48, material_fraction_bin=0, config=config["generator"],
    )
    area = build_full_cell_raster_pyramid(first, resolutions=[64]).grids[64]
    duplicate = np.roll(np.rot90(np.fliplr(area >= 0.5)), (8, 11), axis=(0, 1))
    duplicate[0, :20] ^= True
    field = "material_area_fraction_grid_64"
    with h5py.File(ref, "w") as h:
        sid = first.sample_id if collision == "reference_id" else "reference"
        h.create_dataset("sample_id", data=[sid], dtype=h5py.string_dtype("utf-8"))
        h[field] = (duplicate if collision == "reference_mask" else np.zeros_like(area))[None]

    blind = root / "blind"
    blind.mkdir()
    grid = duplicate if collision == "blind_mask" else np.ones_like(area)
    np.savez(blind / "geometry.npz", **{field: grid[None]})
    row = dict(index=0, split="blind_test", sample_id="do_not_expose_this_id",
               parent_seed_u64=str(first.metadata["seed"] if collision == "blind_seed" else 42),
               area_hash=hash_raster_content(grid, material_kind="area_fraction"))
    (blind / "blind_roster.jsonl").write_text(json.dumps(row), encoding="utf-8")
    hashes = {name: file_sha256(blind / name) for name in ("geometry.npz", "blind_roster.jsonl")}
    proof = dict(status="frozen_unlabeled", role="blind_geometry_roster",
                 development_permitted=False, count=1, sha256=hashes)
    (blind / "results.json").write_text(json.dumps(proof), encoding="utf-8")

    config["experiment"]["experiment_id"] = "synthetic"
    dataset.update(sample_count=8, split=dict(train=0, val=8, test=0), seed=48,
                   sample_id_prefix="合成", output_path=str(root / "unused.h5"))
    config["calibration"] = dict(
        reference_config=str(source), reference_config_sha256_lf=file_sha256(source),
        reference_sha256=file_sha256(ref), blind_roster_dir=str(blind),
        blind_results_sha256=file_sha256(blind / "results.json"), grid_field=field,
        binary_threshold=0.5, reject_aligned_hamming_le=0.005, per_stratum_per_group=1,
    )
    path = root / "synthetic.yaml"
    path.write_text(yaml.safe_dump(config), encoding="utf-8")
    if existing_plan is not None:
        (root / "prepared").mkdir()
        shutil.copyfile(existing_plan, root / "prepared" / "sample_plan.jsonl")
    out = prepare_full_cell_sample_plan(path, run_dir=root / "prepared", workers=1)
    return path, out


@pytest.fixture(scope="module")
def prepared(tmp_path_factory):
    return _prepare(tmp_path_factory.mktemp("synthetic"))


def test_geometry_only_calibration_and_evaluation_are_hash_stratified(prepared):
    path, out = prepared
    plan = out / "sample_plan.jsonl"
    rows = [json.loads(line) for line in plan.read_text(encoding="utf-8").splitlines()]
    report = run(path, out).read_text(encoding="utf-8")
    result = json.loads(report)
    assert result["status"] == "passed"
    assert result["config_sha256"] == file_sha256(path)
    assert result["plan_sha256"] == file_sha256(plan)
    assert result["area_hashes"] == [row["content_hash_r64"] for row in rows]
    assert result["deduplication"]["comparisons"] == 8 * 2 + 8 * 7 // 2
    assert result["deduplication"]["max_pixels"] == 20
    assert "do_not_expose_this_id" not in report
    for i in range(4):
        a, b = sorted((i, i + 4), key=lambda j: hashlib.sha256(rows[j]["sample_id"].encode()).digest())
        assert a in result["calibration_indices"] and b in result["evaluation_indices"]
    assert len(result["calibration_indices"]) == len(result["evaluation_indices"]) == 4
    assert not (path.parent / "unused.h5").exists()


@pytest.mark.parametrize("source", ["reference_id", "reference_mask", "blind_seed", "blind_mask"])
def test_reference_collisions_stop_the_whole_batch_without_disclosure(tmp_path, prepared, source):
    path, out = _prepare(tmp_path, source, existing_plan=prepared[1] / "sample_plan.jsonl")
    before = file_sha256(out / "sample_plan.jsonl")
    with pytest.raises(ValueError, match="collision at index 0") as error:
        run(path, out)
    assert "do_not_expose_this_id" not in str(error.value)
    assert not (out / "calibration_roster.json").exists()
    assert file_sha256(out / "sample_plan.jsonl") == before


@pytest.mark.parametrize("case", ["geometry_hash", "content_hash_r64", "split", "duplicate"])
def test_modified_geometry_content_split_or_within_batch_reuse_is_rejected(tmp_path, prepared, case):
    path, orig = prepared
    out = tmp_path
    for name in ("sample_plan.jsonl", "sample_plan_manifest.json", "config.resolved.yaml"):
        shutil.copyfile(orig / name, out / name)
    plan = out / "sample_plan.jsonl"
    rows = [json.loads(line) for line in plan.read_text(encoding="utf-8").splitlines()]
    if case == "duplicate":
        row = dict(rows[0], sample_id=rows[4]["sample_id"], sample_index=4)
        spec = build_full_cell_structure_spec(
            sample_id=row["sample_id"], family=row["generator_family"], material_kind="binary",
            payload=row["parameters"], metadata={}, schema_version=row["schema_version"],
            epsilon_air=1.0, epsilon_material=8.9,
        )
        row["geometry_hash"] = spec.geometry_hash
        rows[4] = row
    else:
        rows[4][case] = "invalid"
    plan.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    manifest = out / "sample_plan_manifest.json"
    updated = json.loads(manifest.read_text(encoding="utf-8"))
    updated["sample_plan_sha256"] = file_sha256(plan)
    manifest.write_text(json.dumps(updated), encoding="utf-8")
    with pytest.raises(ValueError, match="index 4"):
        run(path, out)
    assert not (out / "calibration_roster.json").exists()


def test_blind_file_tampering_cannot_be_ignored(tmp_path, prepared):
    path, out = _prepare(tmp_path, existing_plan=prepared[1] / "sample_plan.jsonl")
    (tmp_path / "blind" / "blind_roster.jsonl").write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="exclusion file hash"):
        run(path, out)
    assert not (out / "calibration_roster.json").exists()
