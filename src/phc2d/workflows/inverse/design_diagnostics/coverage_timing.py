"""Paired child-stage MPB timings at fixed parent information and worker count."""
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations
from multiprocessing import get_context
import os
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .live_stopping import summarize
from .native_band_edits import mask_id
from .online_parent import read, solve_part, write
from .spectral_replay import digest


def roster(groups, excluded, methods, seed, each):
    rng = np.random.default_rng(seed)
    used = set(excluded)
    rows = []
    for group, key in enumerate(sorted(groups)):
        pool = groups[key]
        remaining = sorted(set(pool)-used)
        if len(remaining) < each:
            raise ValueError("insufficient unique noise IDs")
        for noise in rng.choice(remaining, each, replace=False):
            used.add(int(noise))
            rows.append(dict(seed=key[0], generator=key[1], frequency=key[2], group=group,
                             noise=int(noise), index=pool[noise]))
    orders = list(permutations(methods))
    if len(rows) % len(orders):
        raise ValueError("unbalanced order")
    rng.shuffle(rows)
    sequence = np.arange(len(rows)) % len(orders)
    rng.shuffle(sequence)
    for r, j in zip(rows, sequence, strict=True):
        r["order"] = list(orders[j])
    return rows


def design(out, cfg):
    files = {}

    def check(path, expected=None):
        h = digest(path)
        if expected is not None and h != expected:
            raise ValueError(f"changed {path}")
        files[str(path)] = h
        return path

    for name, h in cfg["locks"].items():
        check(Path(name), h)
    check(out/"config.resolved.yaml")
    for name in ("coverage_timing", "live_stopping", "online_parent", "native_band_edits"):
        check(Path(__file__).with_name(name+".py"))
    for path in ("src/phc2d/replay/generated_masks.py", "src/phc2d/solvers/full_cell.py"):
        check(Path(path))
    ref = Path(cfg["reference"])
    for key, h in read(ref/"results.json")["hashes"].items():
        check(ref/(key+".json"), h)
    prior = read(ref/"lock.json")
    spec = yaml.safe_load(Path(cfg["inputs"]).read_bytes())
    excluded = [r["noise"] for r in read(Path(cfg["exclude"]))]
    groups, bank = {}, {}
    for seed in spec["seeds"]:
        folder = Path(spec["masks"])/str(seed)
        source = read(check(folder/"lock.json", spec["rosters"][seed]))
        pool = folder/"pool.npy"
        h, = [h for k, h in source["hashes"].items() if k.endswith("/pool.npy")]
        check(pool, h)
        plan = ref/f"{seed}_plan.npz"
        check(plan, read(ref/"plans.json")[plan.name])
        with np.load(plan) as z:
            eligible = (z["both8"] == 8).all(1)
        if len(source["rows"]) != len(eligible):
            raise ValueError("cohort mismatch")
        for i in np.flatnonzero(eligible):
            row = source["rows"][i]
            key = seed, row["arm"], row["frequency"]
            group = groups.setdefault(key, {})
            if row["noise_offset"] in group:
                raise ValueError("duplicate request")
            group[row["noise_offset"]] = int(i)
        bank[seed] = (source["rows"], pool, plan)
    rows = roster(groups, excluded, cfg["methods"], **cfg["sample"])
    if len(rows) != 24:
        raise ValueError("expected 24 requests")
    write(out/"roster.json", rows)
    check(out/"roster.json")
    for seed, (entries, pool, plan) in bank.items():
        def lookup(suffix):
            path, = [Path(k) for k in prior if k.endswith(f"/{seed}_{suffix}.npz")]
            return check(path, prior[str(path)])
        action = ref/f"{seed}_choices.npz"
        check(action, read(ref/"decisions.json")[action.name])
        cells = np.load(pool)
        with (np.load(lookup("grid")) as z, np.load(lookup("gate")) as gate,
              np.load(plan) as q, np.load(action) as a, np.load(lookup("choices")) as old):
            grid, omega = z["k"], z["omega"]
            for j, row in enumerate(rows):
                if row["seed"] != seed:
                    continue
                i = row["index"]
                r = entries[i]
                if list(map(mask_id, cells[i])) != r["sha256"] or gate["noise"][i] != row["noise"]:
                    raise ValueError("changed sample identity")
                points = q["points"][i]
                np.testing.assert_array_equal(points[:8], gate["points"][i])
                np.testing.assert_array_equal(gate["parent"][i], omega[i, 0, gate["plan"][i]])
                if gate["targets"][i, 0] != r["frequency"]:
                    raise ValueError("target mismatch")
                expected = [a["both8"][i], a["broad16"][i], old["skip_broad"][i]]
                path = out/f"{j}_input.npz"
                with path.open("xb") as stream:
                    np.savez_compressed(stream, cells=cells[i, 1:], k=grid[points], points=points,
                                        parent=gate["parent"][i], target=r["frequency"], expected=expected,
                                        reference=omega[i, 1:][:, points])
                check(path)
    write(out/"lock.json", files)
    print("locked", len(rows), len(groups), "strata")


def branch(x, counts, pool, resolution):
    start = perf_counter()
    enabled = np.flatnonzero(counts)
    if tuple(counts) not in ((8, 8), (0, 16), (0, 8)):
        raise ValueError("invalid timing arm")
    jobs = [(a, ids, pool.submit(solve_part, x["cells"][a], x["k"][ids], resolution))
            for a in enabled for ids in np.split(np.arange(counts[a]), 4//len(enabled))]
    y = np.full((2, 16, 2), np.nan, np.float32)
    t, par = float(x["target"]), x["parent"]
    score = [min(t-float(par[:, 0].max()), float(par[:, 1].min())-t), -np.inf, -np.inf]
    cpu = 0.
    for a, ids, job in jobs:
        bands, elapsed, _ = job.result()
        if bands.shape != (len(ids), 10) or not np.isfinite(bands).all():
            raise ValueError("incomplete measurement")
        y[a, ids] = bands[:, 7:9]
        cpu += elapsed
    for a in enabled:
        obs = y[a, :counts[a]]
        score[a+1] = min(t-float(obs[:, 0].max()), float(obs[:, 1].min())-t)
    action = int(np.argmax(score))
    wall = perf_counter()-start
    difference = float(np.nanmax(np.abs(y-x["reference"])))
    return dict(action=action, wall=wall, cpu=cpu, points=sum(counts), error=difference), y


def run(out, cfg):
    start = perf_counter()
    locked = read(out/"lock.json")
    def verify():
        if any(digest(Path(path)) != h for path, h in locked.items()):
            raise ValueError("locked input changed")
    verify()
    rows = read(out/"roster.json")
    settings = cfg["solver"]
    if list(cfg["methods"]) != ["both8", "broad16", "broad8"] or settings["workers"] != 4:
        raise ValueError("changed protocol")
    if 4+len(rows)*sum(map(sum, cfg["methods"].values())) > cfg["budget"]["max_points"]:
        raise ValueError("budget exceeded")
    with ProcessPoolExecutor(4, mp_context=get_context("spawn")) as pool:
        warm = dict(np.load(out/"0_input.npz"))
        futures = [pool.submit(solve_part, warm["cells"][1], warm["k"][[j]], settings["resolution"])
                   for j in range(4)]
        y = np.vstack([f.result()[0] for f in futures])
        np.testing.assert_allclose(y[:, 7:9], warm["reference"][1, :4], rtol=0, atol=settings["tolerance"])
        np.save(out/"warm.npy", y)
        for j, row in enumerate(rows):
            x = dict(np.load(out/f"{j}_input.npz"))
            for key in row["order"]:
                stats, y = branch(x, cfg["methods"][key], pool, settings["resolution"])
                stats["same"] = bool(stats["action"] == x["expected"][list(cfg["methods"]).index(key)])
                row[key] = stats
                with (out/f"{j}_{key}.npy").open("xb") as stream:
                    np.save(stream, y)
                if not np.isfinite(stats["error"]) or stats["error"] > settings["tolerance"]:
                    write(out/f"{j}_failed.json", row)
                    raise ValueError("changed frequency")
                print(j, key, stats)
            write(out/f"{j}_case.json", row)
    verify()
    paired = [dict(r, full=r[cfg["control"]], shared=dict(points=0, wall=0., cpu=0.)) for r in rows]
    report = {}
    for name in cfg["methods"]:
        if name == cfg["control"]:
            continue
        differences = summarize(paired, name, **cfg["bootstrap"])
        report[name] = {k:differences[k] for k in ("child_wall", "total_cpu", "total_points", "changed")}
        report[name]["by_order"] = {
            str(j):float(np.mean([r[name]["wall"]-r[cfg["control"]]["wall"]
                                   for r in rows if r["order"][j] == name])) for j in range(3)}
    write(out/"metrics.json", rows)
    write(out/"results.json", report)
    write(out/"run.meta.json", dict(seconds=perf_counter()-start, warm=4,
                                     measured=sum(r[k]["points"] for r in rows for k in cfg["methods"])))


if __name__ == "__main__":
    out, phase = Path(sys.argv[1]), sys.argv[2]
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_bytes())
    if phase == "design":
        design(out, cfg)
    elif phase == "run":
        if (sys.platform != "linux" or Path(sys.prefix).name != "meep_env"
                or any(os.getenv(k) != "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"))
                or (out/"warm.npy").exists()):
            raise ValueError("expected fresh WSL meep_env run")
        run(out, cfg)
    else:
        raise ValueError(phase)
