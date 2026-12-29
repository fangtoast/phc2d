"""Screen a frozen, unlabeled full-cell plan and assign two disjoint development groups."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import yaml

from phc2d.data.full_cell_hashing import hash_raster_content, sha256_text
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.full_cell_raster import build_full_cell_raster_pyramid
from phc2d.generators.full_cell import build_full_cell_structure_spec
from phc2d.generators.full_cell_latent import UNIFIED_FOURIER_SEED_VERSION, derive_full_cell_seed64
from phc2d.runs.core import write_json
from phc2d.workflows.forward.band_diagnostics.blind_roster import RosterIndex, reference_geometries


def _validated_plan(run_dir, config):
    dataset = config["dataset"]
    n = dataset["sample_count"]
    quota = config["calibration"]["per_stratum_per_group"]
    if (dataset["split"] != {"train": 0, "val": n, "test": 0}
            or quota <= 0 or n != 2 * quota * config["generator"]["material_fraction_strata"]):
        raise ValueError("expected two equal, stratified validation groups")
    path = run_dir / "sample_plan.jsonl"
    manifest = json.loads((run_dir / "sample_plan_manifest.json").read_text(encoding="utf-8"))
    resolved_text = (run_dir / "config.resolved.yaml").read_text(encoding="utf-8")
    resolved = yaml.safe_load(resolved_text)
    plan_sha = file_sha256(path)
    if (manifest["status"] != "full_cell_sample_plan_ready"
            or manifest["sample_plan_sha256"] != plan_sha or manifest["hash_collision_count"]
            or manifest["config_hash"] != sha256_text(resolved_text)
            or not resolved.pop("run_options", {}).get("plan_only") or resolved != config):
        raise ValueError("plan or configuration differs from preparation")
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    if len(rows) != n:
        raise ValueError("incomplete calibration plan")
    return rows, plan_sha


def _blind_geometries(cal, shape):
    """Read only the pinned geometry and identity files. Never log matching identifiers."""
    root = Path(cal["blind_roster_dir"])
    result = root / "results.json"
    if file_sha256(result) != cal["blind_results_sha256"]:
        raise ValueError("blind results hash mismatch")
    proof = json.loads(result.read_text(encoding="utf-8"))
    if (proof["status"] != "frozen_unlabeled" or proof["role"] != "blind_geometry_roster"
            or proof["development_permitted"] is not False or proof["count"] <= 0):
        raise ValueError("invalid blind exclusion source")
    for name in ("blind_roster.jsonl", "geometry.npz"):
        if file_sha256(root / name) != proof["sha256"][name]:
            raise ValueError("blind exclusion file hash mismatch")
    with np.load(root / "geometry.npz", allow_pickle=False) as payload:
        area = payload[cal["grid_field"]]
    rows = (root / "blind_roster.jsonl").read_text(encoding="utf-8").splitlines()
    if len(rows) != proof["count"] or area.shape != (len(rows), *shape):
        raise ValueError("incomplete blind exclusion source")
    ids, seeds = [], set()
    for i, line in enumerate(rows):
        row = json.loads(line)
        if (row["index"] != i or row["split"] != "blind_test"
                or row["area_hash"] != hash_raster_content(area[i], material_kind="area_fraction")):
            raise ValueError("blind geometry integrity check failed")
        ids.append(row["sample_id"])
        seeds.add(int(row["parent_seed_u64"]))
    return ids, seeds, area >= cal["binary_threshold"]


def _exclusion_index(config):
    cal, dataset = config["calibration"], config["dataset"]
    text = Path(cal["reference_config"]).read_text(encoding="utf-8")
    if sha256_text(text) != cal["reference_config_sha256_lf"]:
        raise ValueError("reference configuration hash mismatch")
    source = yaml.safe_load(text)
    ref = source["dataset"]
    if (dataset["lane"] != "binary_fourier" or dataset["seed"] == ref["seed"]
            or any(dataset[k] != ref[k] for k in ("protocol", "lane", "raster_contract"))
            or any(config["generator"][k] != v for k, v in source["generator"].items()
                   if k != "plan_workers")
            or cal["binary_threshold"] != 0.5 or cal["reject_aligned_hamming_le"] != 0.005):
        raise ValueError("incompatible geometry exclusion protocol")
    ids, seeds, masks = reference_geometries(cal, source)
    blind_ids, blind_seeds, blind_masks = _blind_geometries(cal, masks.shape[1:])
    all_ids, all_seeds = ids + blind_ids, seeds | blind_seeds
    if len(set(all_ids)) != len(all_ids) or len(all_seeds) != len(all_ids):
        raise ValueError("reference identity collision")
    index = RosterIndex(all_ids, all_seeds, np.concatenate((masks, blind_masks)),
                        dataset["sample_count"], cal["reject_aligned_hamming_le"])
    return index, masks.shape[1], len(ids), len(blind_ids)


def _restore(row, i, config, side):
    """Use the exact planned parameters, never redraw or replace a rejected structure."""
    dataset, generator = config["dataset"], config["generator"]
    raster = dataset["raster_contract"]
    stratum = i % generator["material_fraction_strata"]
    if (row["sample_index"] != i or row["sample_id"] != f"{dataset['sample_id_prefix']}_{i:06d}"
            or row["stratum"] != f"binary_material_q{stratum + 1}" or row["split"] != "val"
            or row["generator_family"] != "unified_fourier_binary"
            or row["material_kind"] != "binary"
            or row["parameters"]["fourier_cutoff"] != generator["fourier_cutoff"]):
        raise ValueError(f"invalid plan identity or stratum at index {i}")
    spec = build_full_cell_structure_spec(
        sample_id=row["sample_id"], family=row["generator_family"], material_kind="binary",
        payload=row["parameters"], metadata={}, schema_version=row["schema_version"],
        epsilon_air=generator["epsilon_air"], epsilon_material=generator["epsilon_material"],
    )
    if spec.geometry_hash != row["geometry_hash"] or spec.parameter_hash != row["parameter_hash"]:
        raise ValueError(f"plan geometry hash mismatch at index {i}")
    area = build_full_cell_raster_pyramid(
        spec, resolutions=[side], source_resolution=raster["source_resolution"],
        method=raster["method"],
    ).grids[side]
    digest = hash_raster_content(area, material_kind="area_fraction",
                                 quantization_levels=raster["content_hash_quantization_levels"])
    if digest != row[f"content_hash_r{side}"]:
        raise ValueError(f"plan area hash mismatch at index {i}")
    seed = derive_full_cell_seed64(dataset["seed"], spec.sample_id, spec.generator_family,
                                  UNIFIED_FOURIER_SEED_VERSION)
    return dict(sample_id=spec.sample_id, parent_seed_u64=seed), area, digest


def run(config_path: Path, run_dir: Path) -> Path:
    """Write a pass marker only once the entire frozen plan clears all comparisons."""
    output = run_dir / "calibration_roster.json"
    if output.exists():
        raise FileExistsError(f"refusing to overwrite {output}")
    config_sha = file_sha256(config_path)
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    cal = config["calibration"]
    rows, plan_sha = _validated_plan(run_dir, config)
    index, side, n_ref, n_blind = _exclusion_index(config)
    strata = defaultdict(list)
    hashes = []
    for i, row in enumerate(rows):
        identity, area, digest = _restore(row, i, config, side)
        if index.admit(identity, area >= cal["binary_threshold"]) is not None:
            raise ValueError(f"calibration identity or geometry collision at index {i}")
        hashes.append(digest)
        strata[row["stratum"]].append(i)
    calibration, evaluation = [], []
    quota = cal["per_stratum_per_group"]
    for group in strata.values():
        group.sort(key=lambda i: sha256_text(rows[i]["sample_id"]))
        calibration.extend(group[:quota])
        evaluation.extend(group[quota:])
    n = len(rows)
    if file_sha256(config_path) != config_sha or file_sha256(run_dir / "sample_plan.jsonl") != plan_sha:
        raise ValueError("configuration or plan changed during screening")
    summary = dict(reference_count=n_ref, blind_count=n_blind, screened=n, collisions=0,
                   max_pixels=index.max_pixels, comparisons=n * (n_ref + n_blind) + n * (n - 1) // 2,
                   binary_threshold=cal["binary_threshold"],
                   reject_aligned_hamming_le=cal["reject_aligned_hamming_le"])
    tmp = write_json(output.with_suffix(".tmp"), dict(
        status="passed", config_sha256=config_sha, plan_sha256=plan_sha,
        calibration_indices=sorted(calibration), evaluation_indices=sorted(evaluation),
        area_hashes=hashes, deduplication=summary,
    ))
    return tmp.replace(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--run-dir", type=Path, required=True)
    args = parser.parse_args()
    print(run(args.config, args.run_dir))
