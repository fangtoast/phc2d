"""Recover a split-preserving periodic-field cohort from archived v51 spectra."""

import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import yaml

from phc2d.data.full_cell_mixed import file_sha256 as file_sha


def freeze(config, output):
    import h5py

    root = Path(config["v51_package"])
    index = Path(config["spectrum_index"])
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    assert file_sha(root / "geometry.npz") == manifest["geometry_sha256"]
    assert file_sha(root / "certified_manifest.json") == manifest["certified_manifest_sha256"]
    with index.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    records = json.loads((root / "certified_manifest.json").read_text(encoding="utf-8"))["records"]
    assert len(rows) == len(records)
    for i, row in enumerate(rows):
        assert int(row["v51_index"]) == i
        assert all(row[field] == records[i][field] for field in ("group", "split", "mask_key"))
    with np.load(root / "geometry.npz") as package:
        masks = package["binary_mask"]
    with h5py.File(config["source_dataset"]) as source:
        k_points = np.asarray(source["k_points"], dtype=np.float32)
    eligible = defaultdict(set)
    for row in rows:
        match = re.fullmatch(r"field(?:_seed)?:(\d+)", row["group"])
        if match:
            row["parent"] = int(match[1])
            eligible[row["parent"]].add(row["split"])
    run_dirs = defaultdict(list)
    for directory in Path("runs").glob("*/EXP-DAT-*"):
        match = re.match(r"EXP-DAT-(\d+)_", directory.name)
        if match and (directory / "refinement").is_dir():
            run_dirs[int(match[1])].append(directory)
    lists, pack = {}, {}
    for split, count in config["counts"].items():
        members = [r for r in rows if r["split"] == split and "parent" in r
                   and len(eligible[r["parent"]]) == 1]
        members.sort(key=lambda r: hashlib.sha256(
            f"{config['salt']}|{r['mask_key']}".encode()).digest())
        frozen, parents, values, geometries = [], set(), [], []
        for row in members:
            if row["parent"] in parents:
                continue
            source = Path(row["source_h5"])
            experiment = re.search(r"exp_dat_(\d+)", source.as_posix(), flags=re.I)
            if not experiment:
                continue
            key = row["source_group"]
            mask = masks[int(row["v51_index"])]
            grid_sha = hashlib.sha256(mask.tobytes()).hexdigest()
            found = None
            for directory in run_dirs[int(experiment[1])]:
                for path in (directory / "refinement").glob(f"*/{key}/grid_9/identity.json"):
                    meta = json.loads(path.read_text(encoding="utf-8"))
                    if meta["mask_sha256"] == grid_sha:
                        found = path
                        break
                if found:
                    break
            if found is None:
                continue
            raw_path = found.parent.parent / "refined_spectrum.npz"
            refinement = found.parent.parent / "refinement.json"
            if not raw_path.is_file() or not refinement.is_file():
                continue
            assert file_sha(refinement) == row["source_refinement_sha256"]
            solver = meta["solver"]
            expected = {"resolution": 128, "num_bands": 10, "epsilon_air": 1.0,
                        "epsilon_material": 8.9, "lattice_constant": 1.0,
                        "polarization": "TE", "mesh_size": 3, "band_guard_count": 4,
                        "band_order_policy": "frequency_ascending", "eigensolver_tolerance": 1e-7}
            if any(solver.get(k) != v for k, v in expected.items()):
                continue
            assert np.array_equal(np.asarray(meta["k_points"], dtype=np.float32), k_points)
            with np.load(raw_path) as source_spectrum:
                raw = source_spectrum["bands"][:len(k_points)]
                assert np.array_equal(source_spectrum["k_points"][:len(k_points)].astype(np.float32), k_points)
            with h5py.File(source) as h:
                group = h[key]
                assert json.loads(group.attrs["record_json"])["refinement_sha256"] == row["source_refinement_sha256"]
                assert np.array_equal(group["binary_mask"][:], mask)
                assert np.array_equal(group["k_points"][:len(k_points)].astype(np.float32), k_points)
                assert np.array_equal(group["bands"][:len(k_points)], raw)
            assert raw.shape == (len(k_points), expected["num_bands"]) and np.isfinite(raw).all()
            parents.add(row["parent"])
            frozen.append(dict(v51_index=int(row["v51_index"]), parent=row["parent"], mask_key=row["mask_key"],
                               grid_sha256=grid_sha, solver_file=raw_path.as_posix(), source_h5=source.as_posix(),
                               source_group=key, solver_sha256=file_sha(raw_path)))
            values.append(raw)
            geometries.append(mask)
            if len(frozen) == count:
                break
        if len(frozen) != count:
            raise ValueError(f"{split}: only {len(frozen)} verified rows for {count} requested")
        lists[split] = frozen
        pack[split + "_x"] = np.stack(geometries)
        pack[split + "_y"] = np.stack(values)
    pack["k_points"] = k_points
    output.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(output / "cohort.npz", **pack)
    identity = dict(splits=lists, geometry_sha256=manifest["geometry_sha256"], index_sha256=file_sha(index),
                    solver=expected, cohort_sha256=file_sha(output / "cohort.npz"))
    (output / "selection.json").write_text(json.dumps(identity, indent=2), encoding="utf-8")
    print({split: len(members) for split, members in lists.items()})


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    freeze(yaml.safe_load(args.config.read_text(encoding="utf-8")), args.output)
