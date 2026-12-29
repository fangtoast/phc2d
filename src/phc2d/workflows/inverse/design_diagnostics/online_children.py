"""Paired live measurement of two equal-count allocations after a shared prefix."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from multiprocessing import get_context
import os
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .child_measurements import positions
from .online_parent import read, setup, solve_part, write


def branch_measure(sampler, solve, first, start, clock=perf_counter):
    """Acquire the two branches in either order, without sharing post-prefix data."""
    if first not in {"parent", "children"}:
        raise ValueError("invalid first branch")
    parts, indices, log, result = [], [], [], {}
    prefix_wall = child_wall = 0.

    def batch(geometries, ids):
        t = clock()
        values, cpu = solve(geometries, ids)
        if (values.shape != (len(geometries), len(ids), 10)
                or not np.isfinite(values).all() or not np.isfinite(cpu) or cpu < 0):
            raise ValueError("invalid MPB result")
        log.append(dict(geometries=list(geometries), count=len(ids), cpu=cpu, seconds=clock()-t))
        return values

    def children():
        nonlocal child_wall
        t = clock()
        prefix = np.vstack(parts[:2])[:, 7:9]
        which = positions(prefix[None], 8)[0]
        ids = np.concatenate(indices[:2])[which]
        result["child_ids"] = ids
        result["child_bands"] = batch((1, 2), ids)
        child_wall = clock()-t

    def parent(ids):
        nonlocal prefix_wall
        indices.append(ids.copy())
        bands = batch((0,), ids)[0]
        parts.append(bands)
        if len(parts) == 2:
            prefix_wall = clock()-start
            if first == "children":
                children()
        return bands[:, 7:9].astype(np.float32)

    plan = sampler.query("adaptive", parent)[0]
    elapsed = clock()-start
    parent_wall = elapsed-prefix_wall-child_wall
    if first == "parent":
        children()
    np.testing.assert_array_equal(np.concatenate(indices), plan)
    if list(map(len, indices)) != [44, 8, 8, 8] or len(set(plan)) != 68:
        raise ValueError("unexpected measurement plan")
    result.update(parent_ids=plan, parent_bands=np.vstack(parts))
    parent_cpu = sum(r["cpu"] for r in log if r["geometries"] == [0])
    child_cpu = sum(r["cpu"] for r in log[:2])+next(r["cpu"] for r in log if r["geometries"] == [1, 2])
    return result, dict(first=first, batches=log, shared=prefix_wall, parent=parent_wall,
                        children=child_wall, parent_cpu=parent_cpu, children_cpu=child_cpu,
                        total_ratio=(prefix_wall+child_wall)/(prefix_wall+parent_wall),
                        extra_ratio=child_wall/parent_wall, cpu_ratio=child_cpu/parent_cpu)


def execute(cells, k, sampler, first, solver):
    workers = solver["workers"]
    if workers != 4:
        raise ValueError("paired design requires four workers")
    meta = {}
    start = perf_counter()
    with ProcessPoolExecutor(workers, mp_context=get_context("spawn")) as pool:
        def solve(geometries, ids):
            blocks = np.split(k[ids], workers//len(geometries))
            jobs = [(g, pool.submit(solve_part, cells[g], pts, solver["resolution"]))
                    for g in geometries for pts in blocks]
            cpu, all_bands = 0., []
            for g, job in jobs:
                bands, cost, info = job.result()
                if g in meta and meta[g] != info:
                    raise ValueError("solver identity mismatch")
                meta[g] = info
                cpu += cost
                all_bands.append(bands)
            return np.vstack(all_bands).reshape(len(geometries), len(ids), 10), cpu

        arrays, stats = branch_measure(sampler, solve, first, start)
    stats["solvers"] = meta
    return arrays, stats


def check(out, cfg):
    from .spectral_replay import digest

    prior = Path(cfg["children"])
    for file, sha in read(prior/"lock.json").items():
        if digest(Path(file)) != sha:
            raise ValueError(f"changed replay source {file}")
    archive = Path(cfg["parents"])
    data = np.load(archive/"choices.npy")
    cells = data.reshape(-1, 3, *data.shape[1:])
    roster = read(archive/"roster.json")
    ids = cfg["ids"]+cfg["stress"]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate case")
    for i in ids:
        if [sha256(x.tobytes()).hexdigest() for x in cells[i]] != roster[i]["sha256"]:
            raise ValueError("changed parent or edit")
    paths = [out/"lock.json", Path(__file__), prior/"lock.json", prior/"decisions.json",
             archive/"choices.npy", archive/"roster.json", archive/"aligned.npz"]
    write(out/"branch.lock.json", {str(path): digest(path) for path in paths})
    return cells


def run(out):
    if (not sys.platform.startswith("linux") or Path(sys.prefix).name != "meep_env"
            or any(os.environ.get(v) != "1" for v in
                   ["MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"])):
        raise RuntimeError("expected WSL Ubuntu meep_env with single-thread workers")
    write(out/"started.json", dict(pid=os.getpid(), executable=sys.executable))
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    _, k, sampler = setup(out, cfg)
    sampler.cfg = dict(sampler.cfg, extra=24)
    cells = check(out, cfg)
    records = {}
    for i, first in zip(cfg["ids"]+cfg["stress"], cfg["first"], strict=True):
        print("starting", i, first, flush=True)
        arrays, row = execute(cells[i], k, sampler, first, cfg["solver"])
        np.savez_compressed(out/f"case{i}.npz", **arrays)
        with np.load(Path(cfg["parents"])/"aligned.npz") as source:
            np.testing.assert_allclose(source["k"], k, rtol=0, atol=1e-7)
            raw = source["omega"][i]
            for name, ref in [("parent", raw[0]), ("child", raw[1:])]:
                error = np.abs(arrays[name+"_bands"][..., 7:9]-ref[..., arrays[name+"_ids"], :])
                row[name+"_error"] = float(error.max())
        write(out/f"case{i}.json", row)
        if not max(row["parent_error"], row["child_error"]) <= cfg["solver"]["tolerance"]:
            raise ValueError("same-point discrepancy")
        records[i] = row
        print("done", i, row["total_ratio"], row["parent_error"], row["child_error"], flush=True)
    result = {}
    for metric in ("total_ratio", "extra_ratio", "cpu_ratio"):
        values = [records[i][metric] for i in cfg["ids"]]
        result[metric] = dict(values=values, median=float(np.median(values)))
    write(out/"results.json", result)
    print("PASS", flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
