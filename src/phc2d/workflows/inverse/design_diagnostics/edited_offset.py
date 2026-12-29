"""Replay 093 controls and refine a selected pair of boundary offsets from 146."""
from dataclasses import asdict, replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from time import perf_counter, time
import os
import sys

import numpy as np
import yaml

from phc2d.data.periodic_geometry import periodic_binary_offset
from phc2d.replay import generated_masks as grid
from .edit_direction import digest, verify
from .edit_pairs import child_endpoint
from .online_parent import read, write


def scenario(lower, upper, radius, converged, target):
    if radius < 0 or not np.isfinite([lower, upper, radius, target]).all():
        raise ValueError("invalid edges or numerical radius")
    m = min(target - lower, upper - target)
    status = "unresolved" if not converged or abs(m) <= radius else "hit" if m > 0 else "miss"
    return dict(lower=lower, upper=upper, margin=m, uncertainty=radius,
                converged=bool(converged), status=status)


def common(rows):
    if len(rows) != 3:
        raise ValueError("expected erosion, nominal and dilation")
    statuses = {x["status"] for x in rows}
    status = "miss" if "miss" in statuses else "hit" if statuses == {"hit"} else "unresolved"
    centers = [(x["lower"] + x["upper"]) / 2 for x in rows]

    def width(sign):
        return (min(x["upper"] + sign*x["uncertainty"] for x in rows)
                - max(x["lower"] - sign*x["uncertainty"] for x in rows))

    stable = all(x["converged"] for x in rows)
    return dict(status=status, worst=min(x["margin"] for x in rows),
                center_spread=max(centers) - min(centers), width=width(0),
                tight=width(-1), optimistic=width(1),
                overlap=("unresolved" if not stable else "positive" if width(-1) > 0
                         else "absent" if width(1) <= 0 else "unresolved"))


def inputs(cfg):
    root = Path(cfg["source"])
    verify(cfg["locks"])
    verify(read(root / "lock.json"))
    roster = read(root / "roster.json")
    ids = [i for i, row in enumerate(roster)
           if all(row[k] == cfg[key] for k, key in
                  (("seed", "seed"), ("index", "row"), ("action", "action"),
                   ("parent", "parent"), ("target", "target")))]
    if len(ids) != 2 or ids[0] % 2 or ids[0] + 1 != ids[1]:
        raise ValueError("expected one selected pair")
    with np.load(root / "inputs.npz") as data:
        cell = data["nominal"][ids[0] // 2]
        enlarged = cell.repeat(8, 0).repeat(8, 1)
        masks = []
        for i, direction in zip(ids, cfg["offset_pixels"], strict=True):
            offset = direction / cfg["geometry_grid"]
            if roster[i]["offset"] != offset:
                raise ValueError("wrong signed displacement")
            mask = periodic_binary_offset(enlarged, offset=offset).astype(np.uint8)
            np.testing.assert_array_equal(mask, data["masks"][i + 1])
            if sha256(mask.tobytes()).hexdigest() != roster[i]["mask"]:
                raise ValueError("offset mask mismatch")
            masks.append(mask)
    if sha256(cell.tobytes()).hexdigest() != cfg["parent"]:
        raise ValueError("nominal mask mismatch")
    path = Path(cfg["nominal"])
    _, edges, err, ok = child_endpoint(path, cell, [], 8)
    nominal = scenario(*edges, err, ok, cfg["target"])
    if nominal["status"] != "hit" or read(path / "identity.json")["frequency"] != cfg["target"]:
        raise ValueError("nominal hit missing")
    return np.stack(masks), nominal


def replay(folder, mask, target, cfg):
    """Run the sampling algorithm on the exact saved path, without MPB."""
    spec = cfg["solver"].copy()
    mesh = spec.pop("mesh_size")
    base = spec["base_resolution"]
    identity = read(folder / "identity.json")
    h = sha256(mask.tobytes()).hexdigest()
    if (identity["mask_sha256"] != h or identity["frequency"] != target
            or any(identity[k] != v for k, v in spec.items())):
        raise ValueError("unexpected control identity")
    with np.load(folder / "refined_spectrum.npz") as data:
        points, bands = data["k_points"], data["bands"]
    cursor = 0

    def stored(cell, query, output, *, resolution, stage, **kwargs):
        nonlocal cursor
        part = folder / stage
        info = read(part / "identity.json")
        wanted = asdict(replace(grid.solver_config(resolution), mesh_size=mesh))
        if info["mask_sha256"] != h or info["solver"] != wanted or info["stage"] != stage:
            raise ValueError(f"wrong settings at {part}")
        np.testing.assert_array_equal(info["k_points"], query)
        if resolution == base:
            start = cursor
            cursor += len(query)
            np.testing.assert_array_equal(points[start:cursor], query)
            y = bands[start:cursor]
        else:
            if info["k_block_lengths"] != [1, 1]:
                raise ValueError("unexpected edge split")
            y = np.concatenate([np.load(part / "shards" / f"k_{j:04d}.npy") for j in range(2)])
        if y.shape != (len(query), 10) or not np.isfinite(y).all():
            raise ValueError("missing or nonfinite spectrum")
        return y, {}

    with TemporaryDirectory() as temp, patch.object(grid, "solve_mask_stage", stored):
        result = grid.refine_mask(mask, Path(temp) / "replay", frequency=target, **spec)
    if cursor != len(points) or result != read(folder / "refinement.json"):
        raise ValueError(f"refinement mismatch at {folder}")
    edge = result["sampled_grids_and_refinement"][-1]
    return scenario(edge["lower_edge_frequency"], edge["upper_edge_frequency"],
                    result["sampling_error"] + result["resolution_error"],
                    result["numerical_gate"], target)


def controls(cfg, selected):
    root = Path(cfg["controls"])
    n = 0
    for sub, count in (("full256", 12), ("seed_20262382", 6), ("seed_20262383", 10)):
        directory = root / sub / "single"
        reference = read(directory / "results.json")
        for j in range(count):
            part = directory / f"part{j}"
            entry, = read(part / "manifest.json")
            mask, = np.load(part / "masks.npy")
            if (entry["sha256"] != sha256(mask.tobytes()).hexdigest()
                    or any(np.array_equal(mask, x) for x in selected)):
                raise ValueError("control mismatch or duplicate solve")
            row = replay(part / "mpb/out/cell_0", mask, entry["frequency"], cfg)
            truth, = [r for r in reference[entry["parent"]]["scenarios"]
                      if r["offset"] == entry["offset"]]
            if any(row[k] != truth[k] for k in row):
                raise ValueError("archived scenario differs")
            n += 1
        print(sub, count, "controls matched")
    return n


def prepare(config, out):
    cfg = yaml.safe_load(config.read_bytes())
    masks, nominal = inputs(cfg)
    count = controls(cfg, masks)
    out.mkdir(exist_ok=True, parents=True)
    with (out / "config.resolved.yaml").open("xb") as f:
        f.write(config.read_bytes())
    with (out / "masks.npy").open("xb") as f:
        np.save(f, masks)
    write(out / "preflight.json", dict(controls=count, nominal=nominal,
                                       masks=[sha256(x.tobytes()).hexdigest() for x in masks]))
    locks = dict(cfg["locks"])
    for f in (out / "config.resolved.yaml", out / "preflight.json", out / "masks.npy",
              Path(__file__), Path(grid.__file__)):
        locks[f.resolve().relative_to(Path.cwd()).as_posix()] = digest(f)
    write(out / "lock.json", locks)
    print("Preflight only. No new solves.", digest(out / "lock.json"))


def measure(out, index, pin):
    """One local offset per call. Use GNU timeout for the complete process group."""
    if sys.platform != "linux" or Path(sys.prefix).name != "meep_env":
        raise RuntimeError("use Ubuntu meep_env")
    if index not in (0, 1) or digest(out / "lock.json") != pin or (out / "STOP.json").exists():
        raise ValueError("invalid stage, lock or stop state")
    locks = read(out / "lock.json")
    verify(locks)
    cfg = yaml.safe_load((out / "config.resolved.yaml").read_bytes())
    masks, nominal = inputs(cfg)
    np.testing.assert_array_equal(masks, np.load(out / "masks.npy"))
    pre = read(out / "preflight.json")
    if pre["nominal"] != nominal or pre["controls"] != 28:
        raise ValueError("preflight mismatch")
    folder = out / f"offset_{index}"
    if folder.exists() or (out / f"done_{index}.json").exists():
        raise ValueError("refuse overwrite")
    if index:
        previous = read(out / "done_0.json")
        verify(previous["hashes"])
        earlier = replay(out / "offset_0", masks[0], cfg["target"], cfg)
        if previous["lock"] != pin or previous["scenario"] != earlier:
            raise ValueError("previous result mismatch")
    tick = perf_counter()
    write(out / f"started_{index}.json", dict(lock=pin, pid=os.getpid(), time=time()))
    spec = cfg["solver"].copy()
    mesh = spec.pop("mesh_size")
    solver, solve = grid.solver_config, grid.solve_mask_stage
    timings = {}

    def mesh_config(resolution, **kwargs):
        return replace(solver(resolution, **kwargs), mesh_size=mesh)

    def stage(mask, query, path, *, resolution, stage, **kwargs):
        start = perf_counter()
        n = min(len(query), cfg["budget"]["workers"])
        print("Starting", stage, "points", len(query), "workers", n, flush=True)
        y, meta = solve(mask, query, path, resolution=resolution, stage=stage, k_workers=n)
        timings[stage] = dict(points=len(query), seconds=perf_counter()-start)
        print("Completed", stage, timings[stage], flush=True)
        return y, meta

    try:
        with patch.object(grid, "solver_config", mesh_config), patch.object(grid, "solve_mask_stage", stage):
            grid.refine_mask(masks[index], folder, frequency=cfg["target"], **spec)
        row = replay(folder, masks[index], cfg["target"], cfg)
        verify(locks)
        elapsed = perf_counter()-tick
        if elapsed > cfg["budget"]["minutes_per_offset"] * 60:
            raise RuntimeError("elapsed time exceeds limit")
        hashes = {p.as_posix(): digest(p) for p in folder.iterdir() if p.is_file()}
        write(out / f"done_{index}.json", dict(lock=pin, seconds=elapsed, stages=timings,
                                               scenario=row, hashes=hashes))
        if index:
            rows = [earlier, nominal, row]
            write(out / "results.json", dict(scenarios=rows, criteria=common(rows),
                                             seconds=previous["seconds"] + elapsed))
    except Exception as exc:
        write(out / "STOP.json", dict(index=index, reason=str(exc)))
        raise
    print("PASS offset", index, row)


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare(*map(Path, sys.argv[2:]))
    elif sys.argv[1] == "measure":
        measure(Path(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    else:
        raise ValueError("use prepare CONFIG OUTPUT or measure OUTPUT INDEX LOCK")
