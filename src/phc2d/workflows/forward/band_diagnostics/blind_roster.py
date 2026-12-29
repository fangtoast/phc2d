"""Freeze unlabeled same-family geometries without looking at spectra or predictions."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from functools import partial
from pathlib import Path
from time import perf_counter
from zoneinfo import ZoneInfo

import numpy as np
import yaml

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.full_cell_raster import build_full_cell_raster_pyramid
from phc2d.data.periodic_geometry import periodic_d4_matches, periodic_d4_reference_index
from phc2d.generators.full_cell_latent import (
    UNIFIED_FOURIER_SEED_VERSION, derive_full_cell_seed64, generate_unified_fourier_binary,
)
from phc2d.runs.core import (
    ensure_figures_dir, make_run_dir, write_metrics, write_resolved_config, write_results,
    write_run_meta,
)


def reference_geometries(config, source):
    """The original HDF5 stores geometry but may omit seeds after plan resumption."""
    import h5py

    dataset = source["dataset"]
    path = Path(dataset["output_path"])
    if file_sha256(path) != config["reference_sha256"]:
        raise ValueError("reference dataset hash mismatch")
    with h5py.File(path, "r") as h:
        ids = h["sample_id"].asstr()[:]
        grid = h[config["grid_field"]][:]
    if len(ids) != dataset["sample_count"] or len(ids) != len(grid) or not np.isfinite(grid).all():
        raise ValueError("incomplete reference geometry")
    seeds = {derive_full_cell_seed64(dataset["seed"], sid, "unified_fourier_binary",
                                   UNIFIED_FOURIER_SEED_VERSION) for sid in ids}
    if len(seeds) != len(ids):
        raise ValueError("duplicate reference seed")
    return ids.tolist(), seeds, grid >= config["binary_threshold"]


def _candidate(index, *, config, source, side):
    gen = source["generator"]
    stratum = index % gen["material_fraction_strata"]
    spec = generate_unified_fourier_binary(
        f"{config['sample_id_prefix']}_{index:06d}", master_seed=config["master_seed"],
        material_fraction_bin=stratum, config=gen,
    )
    raster = source["dataset"]["raster_contract"]
    area = build_full_cell_raster_pyramid(
        spec, resolutions=[side], source_resolution=raster["source_resolution"],
        method=raster["method"],
    ).grids[side]
    row = dict(candidate_index=index, stratum=stratum, sample_id=spec.sample_id,
               parent_seed_u64=str(spec.metadata["seed"]), parameter_hash=spec.parameter_hash,
               area_hash=hash_raster_content(area, material_kind="area_fraction"))
    return row, area, spec.to_mapping()


class RosterIndex:
    """Compare candidates to all references and the accepted prefix in order."""

    def __init__(self, ids, seeds, masks, capacity, max_fraction):
        counts, features = periodic_d4_reference_index(masks)
        self.ids = list(ids)
        self.seeds = set(seeds)
        self.max_pixels = int(np.floor(max_fraction * masks[0].size))
        self.counts = np.empty(len(ids) + capacity, dtype=counts.dtype)
        self.features = np.empty((len(self.counts), *features.shape[1:]), dtype=features.dtype)
        self.counts[:len(ids)] = counts
        self.features[:len(ids)] = features

    def admit(self, row, mask):
        seed = int(row["parent_seed_u64"])
        if seed in self.seeds or row["sample_id"] in self.ids:
            return {"reason": "reused_seed_or_id"}
        n = len(self.ids)
        matches = periodic_d4_matches(mask, self.counts[:n], self.features[:n],
                                      max_pixels=self.max_pixels)
        if matches:
            return {"reason": "near_duplicate", "matches": [
                dict(sample_id=self.ids[m["reference_index"]], distance_pixels=m["distance_pixels"])
                for m in matches
            ]}
        counts, features = periodic_d4_reference_index(mask[None])
        self.counts[n], self.features[n] = counts[0], features[0]
        self.ids.append(row["sample_id"])
        self.seeds.add(seed)
        return None


def load_exclusion_roster(roster_path, geometry_path, *, grid_field, binary_threshold):
    """Load a previously generated geometry cohort for exact isolation checks."""
    rows = [json.loads(line) for line in Path(roster_path).read_text(encoding="utf-8").splitlines()]
    with np.load(geometry_path, allow_pickle=False) as data:
        area = np.asarray(data[grid_field])
    if area.ndim != 3 or len(area) != len(rows) or not rows or not np.isfinite(area).all():
        raise ValueError("incomplete exclusion geometry")
    ids, seeds = [], set()
    for i, row in enumerate(rows):
        if (row["index"] != i or row["area_hash"] != hash_raster_content(area[i], material_kind="area_fraction")):
            raise ValueError("exclusion geometry identity mismatch")
        ids.append(row["sample_id"])
        seeds.add(int(row["parent_seed_u64"]))
    if len(set(ids)) != len(rows) or len(seeds) != len(rows):
        raise ValueError("duplicate exclusion geometry identity")
    return ids, seeds, area >= binary_threshold


def _freeze(out, config, source, log, *, exclusions=()):
    ids, seeds, masks = reference_geometries(config, source)
    for excluded_ids, excluded_seeds, excluded_masks in exclusions:
        if (masks.shape[1:] != excluded_masks.shape[1:] or set(ids) & set(excluded_ids)
                or seeds & excluded_seeds):
            raise ValueError("incompatible or duplicate exclusion cohort")
        ids += list(excluded_ids)
        seeds |= excluded_seeds
        masks = np.concatenate((masks, excluded_masks))
    strata = source["generator"]["material_fraction_strata"]
    quota = config["per_stratum"]
    size = strata * quota
    counts = [0] * strata
    index = RosterIndex(ids, seeds, masks, size, config["reject_aligned_hamming_le"])
    side = masks.shape[1]
    grids = []
    build = partial(_candidate, config=config, source=source, side=side)
    attempts = 0
    with (ProcessPoolExecutor(max_workers=config["workers"]) as pool,
          (out / "history.csv").open("x", newline="", encoding="utf-8") as history,
          (out / "blind_roster.jsonl").open("x", encoding="utf-8") as roster,
          (out / "structures.jsonl").open("x", encoding="utf-8") as structures):
        writer = csv.writer(history)
        writer.writerow(["candidate_index", "sample_id", "stratum", "status", "rejection"])
        for first in range(0, config["max_candidates_per_stratum"], quota):
            stop = min(first + quota, config["max_candidates_per_stratum"])
            needed = [j for j in range(strata * first, strata * stop)
                      if counts[j % strata] < quota]
            for row, area, spec in pool.map(build, needed):
                k = row["stratum"]
                if counts[k] == quota:
                    continue
                attempts += 1
                rejection = index.admit(row, area >= config["binary_threshold"])
                writer.writerow([row["candidate_index"], row["sample_id"], k,
                                 "rejected" if rejection else "accepted",
                                 json.dumps(rejection) if rejection else ""])
                if rejection:
                    continue
                row.update(index=len(grids), split="blind_test")
                roster.write(json.dumps(row) + "\n")
                structures.write(json.dumps(spec) + "\n")
                grids.append(area)
                counts[k] += 1
                if len(grids) % 50 == 0:
                    print("accepted", len(grids), file=log, flush=True)
                if len(grids) == size:
                    break
            if len(grids) == size:
                break
    if len(grids) != size:
        raise RuntimeError(f"blind roster incomplete at candidate limit: {counts}")
    np.savez_compressed(out / "geometry.npz", **{config["grid_field"]: np.stack(grids)})
    return dict(accepted=size, accepted_per_stratum=counts, screened=attempts,
                rejected=attempts-size, reference_count=len(ids), max_pixels=index.max_pixels,
                comparisons=len(ids) * size + size * (size - 1) // 2)


def run(config_path: Path) -> Path:
    started = perf_counter()
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    source_text = Path(config["generation_config"]).read_text(encoding="utf-8")
    if hashlib.sha256(source_text.encode()).hexdigest() != config["generation_config_sha256_lf"]:
        raise ValueError("source generation config hash mismatch")
    source = yaml.safe_load(source_text)
    if (config["role"] != "blind_geometry_roster"
            or config["selection"] != "first_unseen_within_stratum_by_ascending_index"
            or source["dataset"]["lane"] != "binary_fourier"
            or config["master_seed"] == source["dataset"]["seed"]
            or not 0 < config["per_stratum"] <= config["max_candidates_per_stratum"]
            or not 0 <= config["reject_aligned_hamming_le"] <= 1):
        raise ValueError("invalid blind roster contract")
    if (os.environ.get("CUDA_VISIBLE_DEVICES") != ""
            or not 1 <= config["workers"] <= 2 or len(os.sched_getaffinity(0)) > 2):
        raise ValueError("hide CUDA devices and restrict CPU affinity to at most two cores")
    now = datetime.now(ZoneInfo("Asia/Shanghai"))
    out = make_run_dir(config["experiment_id"], timestamp=now)
    if any(out.iterdir()):
        raise FileExistsError(f"refusing to overwrite {out}")
    ensure_figures_dir(out)
    write_resolved_config(out, yaml.safe_dump({**config, "source_generator": source["generator"],
                                               "reference_dataset": source["dataset"]}))
    meta = dict(role=config["role"], config_sha256=file_sha256(config_path),
                workflow_sha256=file_sha256(Path(__file__)), cpus=sorted(os.sched_getaffinity(0)),
                labels_read=False, training=False, predictions=False, mpb=False,
                scope="unlabeled_same_family_only", development_permitted=False)
    write_run_meta(out, meta)
    with (out / "run.log").open("x", encoding="utf-8") as log:
        print("blind geometry only", file=log, flush=True)
        try:
            metrics = _freeze(out, config, source, log)
            hashes = {p: file_sha256(out / p) for p in
                      ("blind_roster.jsonl", "structures.jsonl", "geometry.npz", "history.csv")}
            metrics["elapsed_s"] = perf_counter() - started
            if metrics["elapsed_s"] > config["wall_time_limit_s"]:
                raise RuntimeError("blind roster exceeded wall time")
            write_metrics(out, metrics)
            write_results(out, dict(status="frozen_unlabeled", role=config["role"], sha256=hashes,
                                    development_permitted=False, count=metrics["accepted"]))
            print("frozen_unlabeled", file=log)
        except Exception as exc:
            write_results(out, dict(status="blocked", role=config["role"], reason=str(exc)))
            print("blocked", exc, file=log)
            raise
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    print(run(parser.parse_args().config))
