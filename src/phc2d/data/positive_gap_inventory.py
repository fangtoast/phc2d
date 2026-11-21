"""Extract positive sampled band gaps and audit continuous-frequency support."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.data.full_cell_hashing import hash_raster_content, hash_structure_parameters
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.data.multiband_targets import sampled_edge_bounds


def _split_names(source, size):
    split = np.full(size, b"", dtype="S5")
    for name in ("train", "val", "test"):
        rows = source[f"idx_{name}"][:]
        if (rows.ndim != 1 or rows.dtype.kind not in "iu" or np.any(rows < 0)
                or np.any(rows >= size) or len(np.unique(rows)) != len(rows)
                or np.any(split[rows] != b"")):
            raise ValueError(f"invalid {name} split in {source.filename}")
        split[rows] = name.encode()
    if np.any(split == b""):
        raise ValueError(f"incomplete split in {source.filename}")
    return split


def _write_spectra(group, bands, lower, upper, selected, split):
    group["source_row"] = selected
    group["source_split"] = split[selected]
    for key, value in (("bands", bands), ("lower", lower), ("upper", upper)):
        group.create_dataset(key, data=value[selected], compression="lzf")
    group.attrs["scanned"] = len(bands)
    return {"scanned": len(bands), "positive": len(selected),
            "positive_by_pair": (upper[selected] > lower[selected]).sum(0).tolist()}


def _extract_source(path, group, spec, points):
    import h5py

    with h5py.File(path, "r") as source:
        solver = json.loads(source.attrs["metadata_json"])["solver"]
        if (any(solver.get(k) != v for k, v in spec["solver"].items())
                or not np.array_equal(source["k_points"][:], points)
                or source["Wh"].shape[1:] != (len(points), spec["bands"])
                or set(source["material_kind"].asstr()[:]) != {"binary"}):
            raise ValueError(f"incompatible spectrum or material in {path}")
        bands = source["Wh"][:]
        if not np.isfinite(bands).all():
            raise ValueError(f"nonfinite spectrum in {path}")
        lower, upper = sampled_edge_bounds(bands)
        selected = np.flatnonzero(np.any(upper > lower, axis=1))
        split = _split_names(source, len(bands))
        stats = _write_spectra(group, bands, lower, upper, selected, split)
        group.attrs["solver"] = json.dumps(solver, ensure_ascii=False)
        side = spec["raster_side"]
        field = f"material_area_fraction_grid_{side}"
        if field not in source:
            field = f"material_weight_grid_{side}"
        if source[field].shape != (len(bands), side, side):
            raise ValueError(f"incompatible geometry in {path}")
        group.attrs["source_grid_field"] = field
        size = len(selected)
        raster = group.create_dataset("material_grid", (size, side, side),
                                      dtype=source[field].dtype, compression="gzip", compression_opts=1)
        records = group.create_dataset("structure_json", (size,), dtype=h5py.string_dtype())
        identifiers = group.create_dataset("sample_id", (size,), dtype=h5py.string_dtype())
        geometry = group.create_dataset("parameter_key", (size,), dtype="S64")
        masks = group.create_dataset("mask_key", (size,), dtype="S64")
        for start in range(0, size, 256):
            batch = slice(start, min(size, start + 256))
            indices = selected[batch]
            raw = source["structure_json"][indices]
            cells = [json.loads(record) for record in raw]
            grids = source[field][indices]
            if not np.isfinite(grids).all() or grids.min() < 0 or grids.max() > 1:
                raise ValueError(f"invalid material grid in {path}")
            raster[batch] = grids
            records[batch] = raw
            identifiers[batch] = source["sample_id"][indices]
            geometry[batch] = [hash_structure_parameters([c["generator_family"], c["parameters"]])
                               for c in cells]
            masks[batch] = [hash_raster_content(g, material_kind="binary") for g in grids]
    group.attrs["source_path"] = path.as_posix()
    stats["sha256"] = file_sha256(path)
    group.attrs["source_sha256"] = stats["sha256"]
    return stats


def _extract_replay(path, group, spec, points):
    """Keep the archived pixel solves and their tighter sampled bounds as a separate cohort."""
    import h5py

    manifest = path / "manifest.json"
    archive = path / "geometry.npz"
    metadata = json.loads(manifest.read_text(encoding="utf8"))["rows"]
    with np.load(archive) as data:
        rows = [metadata[i] for i in data["original_index"]]
        pixel = np.array([r["label_origin"] == "64x64 hard pixel MPB" for r in rows])
        bands = data["bands"][pixel]
        side = spec["raster_side"]
        masks = data["binary_mask"][pixel]
        splits = data["split"][pixel].astype("S5")
        if (not np.array_equal(data["k_points"], points)
                or bands.shape[1:] != (len(points), spec["bands"])
                or masks.shape != (len(bands), side, side) or not np.isin(masks, [0, 1]).all()
                or not np.isfinite(bands).all()):
            raise ValueError("invalid hard-pixel archive")
        lower, upper = sampled_edge_bounds(bands, (data["gap_lower"][pixel], data["gap_upper"][pixel]))
        selected = np.flatnonzero(np.any(upper > lower, axis=1))
        stats = _write_spectra(group, bands, lower, upper, selected, splits)
        indices = np.flatnonzero(pixel)[selected]
        group["source_row"][:] = indices
        group.create_dataset("material_grid", data=masks[selected], compression="gzip")
        group["mask_key"] = np.array([hash_raster_content(g, material_kind="binary")
                                      for g in masks[selected]], dtype="S64")
        group.create_dataset("provenance_json", dtype=h5py.string_dtype(),
                             data=[json.dumps(rows[i]) for i in indices])
        group.create_dataset("sample_id", dtype=h5py.string_dtype(),
                             data=[rows[i]["sample_id"] for i in indices])
    stats["sha256"] = file_sha256(archive)
    stats["manifest_sha256"] = file_sha256(manifest)
    group.attrs["source_sha256"] = stats["sha256"]
    group.attrs["manifest_sha256"] = stats["manifest_sha256"]
    group.attrs["source_path"] = path.as_posix()
    return stats


def _export_intervals(groups, output):
    with output.open("w", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["source_group", "source_row", "sample_id", "source_split", "lower_band",
                         "lower", "upper", "absolute_width", "relative_width"])
        for group in groups:
            lower, upper = group["lower"][:].astype(float), group["upper"][:].astype(float)
            origins = group["source_row"][:]
            ids, splits = group["sample_id"].asstr()[:], group["source_split"].asstr()[:]
            for row, band in zip(*np.nonzero(upper > lower)):
                lo, hi = lower[row, band], upper[row, band]
                writer.writerow([group.name, origins[row], ids[row], splits[row], band + 1,
                                 lo, hi, hi - lo, (hi - lo) / ((hi + lo) / 2)])


def _coverage_table(groups, output, step, key):
    def collect(field):
        return np.concatenate([group[field][:] for group in groups])

    lower, upper = collect("lower").astype(float), collect("upper").astype(float)
    split, identity, mask_key = collect("source_split"), collect(key), collect("mask_key")
    _, ids = np.unique(identity, return_inverse=True)
    _, masks = np.unique(mask_key, return_inverse=True)
    train = split == b"train"
    frequency_max = math.ceil(float(upper[upper > lower].max(initial=0.)) / step)
    frequencies = np.round(np.arange(frequency_max + 1) * step, 12)

    def counts(matches):
        return (int(matches.sum()), len(np.unique(ids[matches])),
                len(np.unique(ids[matches & train])), len(np.unique(masks[matches])))

    headers = ["records", "distinct_keys", "original_train_distinct_keys", "distinct_hard_masks"]
    pair_rows = []
    with output.open("w", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["lower_band", "target_frequency", *headers])
        for band in range(lower.shape[1]):
            lo, hi = lower[:, band], upper[:, band]
            pair_rows.append(dict(lower_band=band + 1, **dict(zip(headers, counts(hi > lo)))))
            for f in frequencies:
                writer.writerow([band + 1, f, *counts((lo < f) & (f < hi))])
    return {"records": len(ids), "distinct_keys": len(np.unique(ids)),
            "distinct_hard_masks": len(np.unique(masks)), "pairs": pair_rows}


def build_inventory(spec, output):
    """Materialize the positive library and its audit together in a new directory."""
    import h5py

    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    points, _ = build_full_bz_grid(spec["grid_side"])
    step = float(spec["frequency_step"])
    if not np.isfinite(step) or step <= 0:
        raise ValueError("positive frequency_step required")
    audit = {"config": spec, "sources": {}, "counting": {
        "positive": "upper > lower on available sampled k points",
        "frequency": "strict interior of each positive interval, units a/lambda",
        "distinct_keys": "unique exact generator family and parameters in matching source records; exact pixel masks in supplement",
        "distinct_hard_masks": "exact oriented material grids after threshold >= 0.5; periodic equivalences and parentage are not collapsed",
        "original_train_distinct_keys": "descriptive count among matching rows with original train membership; lineage isolation not certified",
        "cohorts": "source libraries and archived pixel solves reported separately; never sum as independent shapes",
    }}
    with TemporaryDirectory(dir=output.parent) as staging:
        directory = Path(staging) / output.name
        directory.mkdir()
        with h5py.File(directory / "positive_gaps.h5", "w") as target:
            target.attrs["schema"] = "phc2d.positive_gap_inventory.v1"
            target.attrs["frequency_unit"] = "a/lambda"
            target["k_points"] = points
            sources = target.create_group("sources")
            for name, path in spec["sources"].items():
                audit["sources"][name] = _extract_source(Path(path), sources.create_group(name), spec, points)
            groups = list(sources.values())
            audit["source_library"] = _coverage_table(groups, directory / "coverage.csv", step, "parameter_key")
            if spec.get("hard_pixel_archive"):
                replay = target.create_group("hard_pixel_supplement")
                audit["replay_source"] = _extract_replay(Path(spec["hard_pixel_archive"]), replay, spec, points)
                audit["hard_pixel_supplement"] = _coverage_table([replay], directory / "replay_coverage.csv",
                                                                 step, "mask_key")
                source_masks = set(np.concatenate([group["mask_key"][:] for group in groups]))
                audit["hard_pixel_supplement"]["mask_keys_also_in_source_library"] = len(
                    source_masks.intersection(replay["mask_key"][:]))
                groups.append(replay)
            _export_intervals(groups, directory / "positive_intervals.csv")
        audit["dataset_sha256"] = file_sha256(directory / "positive_gaps.h5")
        (directory / "inventory.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf8")
        directory.rename(output)
    return audit


def main():
    import yaml

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = build_inventory(yaml.safe_load(args.config.read_text(encoding="utf8")), args.output)
    print(json.dumps(result["source_library"], indent=2))


if __name__ == "__main__":
    main()
