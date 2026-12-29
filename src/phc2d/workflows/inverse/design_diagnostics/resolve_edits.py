"""Track the same measured and refined wave vectors across MPB resolutions."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import csv
from dataclasses import replace
import hashlib
from multiprocessing import get_context
from pathlib import Path
import sys
from time import perf_counter, process_time

import numpy as np
import yaml

from phc2d.replay.generated_masks import solver_config
from phc2d.solvers.full_cell import solve_bands_for_periodic_binary_grid_mpb
from .online_parent import read, write
from .spectral_replay import digest


def positions(grid, measured, values, reference):
    """Match by coordinate because archived spectra and query logs use different orderings."""
    if (grid.ndim != 2 or grid.shape[1] != 2 or measured.shape != values.shape
            or measured.shape[1] != 2 or not np.isfinite(values).all()):
        raise ValueError("invalid coordinate arrays")
    indices = []
    for point in measured:
        ids = np.flatnonzero((grid.astype(np.float32) == point.astype(np.float32)).all(1))
        # Repeated coordinates on nested grids follow edit_pairs.aligned_pair's last entry.
        if not len(ids) or not np.all(grid[ids] == grid[ids[0]]):
            raise ValueError("missing or ambiguous coordinate")
        indices.append(int(ids[-1]))
    if len(set(indices)) != len(indices):
        raise ValueError("duplicate measurement")
    pairs = np.array([[indices[values[:, 0].argmax()], indices[values[:, 1].argmin()]],
                      [reference["lower_edge_k_index"], reference["upper_edge_k_index"]]])
    if pairs.min() < 0 or pairs.max() >= len(grid):
        raise ValueError("invalid archived edge")
    ids = list(dict.fromkeys(pairs.ravel().tolist()))
    return indices, grid[ids], np.array([[ids.index(i) for i in row] for row in pairs])


def summarize(edges, target, tolerance):
    if edges.shape != (3, 2) or not np.isfinite(edges).all():
        raise ValueError("need three pairs")
    step = np.abs(np.diff(edges, axis=0))
    error = float(step.max())
    margins = np.minimum(target-edges[:, 0], edges[:, 1]-target)
    widths = edges[:, 1]-edges[:, 0]
    return dict(max_change=error, by_edge=step.max(0).tolist(), margins=margins.tolist(),
                widths=widths.tolist(), stable=error <= tolerance,
                negative=bool(error <= tolerance and margins.max() < -error))


def prepare(out, cfg):
    prev, old, seed = Path(cfg["source"]), Path(cfg["measurements"]), cfg["seed"]
    files = {str(f):digest(f) for f in [out/"config.resolved.yaml", Path(__file__),
             prev/"decisions.json", prev/"source_errors.json", old/"plans.json", old/f"{seed}_inputs.json"]}
    def checked(file, expected):
        files[str(file)] = digest(file)
        if files[str(file)] != expected:
            raise ValueError(f"stale input {file}")
        return file
    def prior(kind):
        f = prev/f"{seed}_{kind}.npz"
        return np.load(checked(f, read(prev/"decisions.json")[f.name]))
    obs, act = prior("observations"), prior("actions")
    plan = np.load(checked(old/f"{seed}_plans.npz", read(old/"plans.json")[str(seed)]))
    traces = read(prev/"source_errors.json")[str(seed)]
    inputs = read(old/f"{seed}_inputs.json")
    manifest = {}
    for i, path in cfg["cases"].items():
        folder = Path(path)
        for file in ("identity.json", "refined_spectrum.npz", "refinement.json"):
            checked(folder/file, inputs[str(folder/file)])
        ident = read(folder/"identity.json")
        original = read(folder/"refinement.json")
        mask = obs["masks"][i, 1]
        sha = hashlib.sha256(mask.tobytes()).hexdigest()
        record, = [v for v in traces if v["index"] == i and v["action"] == 1]
        target = float(obs["targets"][i, 0])
        if (act["screen_positive"][i] != 1 or act["control"][i] != 2
                or sha != ident["mask_sha256"] or sha != record["mask_sha256"]
                or target != ident["frequency"] or original["frequency"] != target
                or ident["lower_band"] != 8 or cfg["solver"]["lower_band"] != 8
                or original["numerical_gate"] or original["tolerance"] != cfg["solver"]["tolerance"]
                or [ident["base_resolution"], *ident["resolution_levels"]] != cfg["windows"]["original"]):
            raise ValueError("wrong mask, action, target or numerical protocol")
        archive = np.load(folder/"refined_spectrum.npz")
        grid = archive["k_points"]
        measured = plan["k"][plan["points/spread"][i]]
        values = obs["children"][i, 0]
        rows = original["resolution_edges"]
        indices, points, pairs = positions(grid, measured, values, rows[0])
        np.testing.assert_array_equal(archive["bands"][indices, 7:9], values)
        baseline = np.array([[r["lower_edge_frequency"], r["upper_edge_frequency"]] for r in rows])
        np.testing.assert_array_equal(baseline[0], archive["bands"][
            [rows[0]["lower_edge_k_index"], rows[0]["upper_edge_k_index"]], [7, 8]])
        np.testing.assert_allclose(summarize(baseline, target, original["tolerance"])["max_change"],
                                   original["resolution_error"], atol=1e-12, rtol=0)
        np.savez_compressed(out/f"case_{i}.npz", mask=mask, points=points, pairs=pairs,
                            baseline=baseline, measured=measured, values=values, target=target,
                            archived_points=points[pairs[1]])
        manifest[i] = dict(mask=sha, target=target, sha=digest(out/f"case_{i}.npz"),
                           points=len(points), measured_indices=indices)
    write(out/"lock.json", files)
    write(out/"queries.json", manifest)
    return manifest


def solve(args):
    out, i, resolution, mesh, record = args
    path = out/f"case_{i}.npz"
    if digest(path) != record["sha"]:
        raise ValueError("input changed")
    case = np.load(path)
    start, cpu = perf_counter(), process_time()
    bands, meta = solve_bands_for_periodic_binary_grid_mpb(
        case["mask"], k_points=case["points"], config=replace(solver_config(resolution), mesh_size=mesh))
    if (meta["grid_sha256"] != record["mask"] or bands.shape != (record["points"], 10)
            or not np.isfinite(bands).all() or (np.diff(bands, axis=1) < 0).any()):
        raise ValueError("invalid MPB output")
    result = dict(index=i, resolution=resolution, mesh=mesh, bands=bands.tolist(),
                  seconds=perf_counter()-start, cpu=process_time()-cpu, mask=record["mask"])
    write(out/f"case_{i}_r{resolution}.json", result)
    return result


def extract(result, pairs):
    return np.asarray(result["bands"], dtype=float)[pairs, [7, 8]]


def run(out):
    start = perf_counter()
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    manifest = prepare(out, cfg)
    sol = cfg["solver"]
    cases = {i:np.load(out/f"case_{i}.npz") for i in manifest}
    rows, replay = {}, {}
    levels = sorted(set(r for window in cfg["windows"].values() for r in window))
    with ProcessPoolExecutor(cfg["budget"]["workers"], mp_context=get_context("spawn")) as pool:
        for r in levels:
            jobs = [(out, i, r, sol["mesh_size"], v) for i, v in manifest.items()]
            for item in pool.map(solve, jobs):
                i = item["index"]
                rows[i, r] = item
                if r in cfg["windows"]["original"]:
                    diff = extract(item, cases[i]["pairs"])[1]-cases[i]["baseline"][cfg["windows"]["original"].index(r)]
                    replay[i] = max(replay.get(i, 0.), float(np.abs(diff).max()))
                    if replay[i] > sol["replay_atol"]:
                        raise ValueError(f"original replay deviates {i} {r} {diff}")
                print(i, r, round(item["seconds"], 2), flush=True)
    metrics = {}
    with (out/"history.csv").open("x", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case", "resolution", "measured_lower", "measured_upper", "archived_lower", "archived_upper"])
        for i, case in cases.items():
            edges = {r:extract(rows[i, r], case["pairs"]) for r in levels}
            for r, pair in edges.items():
                w.writerow([i, r, *pair.ravel()])
            metrics[i] = {name:{which:summarize(np.stack([edges[r][j] for r in window]),
                                                 manifest[i]["target"], sol["tolerance"])
                                for j, which in enumerate(["measured", "archived"])}
                          for name, window in cfg["windows"].items()}
    write(out/"metrics.json", metrics)
    write(out/"results.json", {k:m["fine"] for k, m in metrics.items()})
    write(out/"run.meta.json", dict(python=sys.executable, numpy=np.__version__, seconds=perf_counter()-start,
                                    cpu=sum(v["cpu"] for v in rows.values()), replay_max=replay,
                                    counts=sum(len(v["bands"]) for v in rows.values())))
    print("PASS", replay, flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
