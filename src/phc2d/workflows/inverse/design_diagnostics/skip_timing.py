"""Time parent-only skips against fresh, paired MPB measurements on revealed panels."""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import os
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .band_sampling import BandSampler
from .first_child_point import orders, prepare
from .live_stopping import prefix, sample, summarize
from .online_parent import read, solve_part, write
from .parent_skip import gate
from .spectral_replay import digest
from .stopping_cost import acquire


def balanced(panels, methods, **settings):
    rows = sample(panels, methods, **settings)
    rng = np.random.default_rng(settings["order_seed"] + 1)
    n = len(methods)
    for i, row in enumerate(rows):
        if i % n == 0:
            base = rng.permutation(list(methods))
            shifts = rng.permutation(n)
        row["order"] = np.roll(base, shifts[i % n]).tolist()
    return rows


def dispatch(pool, case, resolution):
    """Split each arm across at most two workers, including the one-point branch."""
    def solve(arms, ix):
        n = min(2, ix.shape[1])
        jobs = [pool.submit(solve_part, case["cells"][a], case["grid"][block], resolution)
                for a, ids in zip(arms, ix, strict=True) for block in np.array_split(ids, n)]
        parts = [job.result() for job in jobs]
        return (np.vstack([r[0] for r in parts]).reshape(*ix.shape, 10),
                sum(r[1] for r in parts))
    return solve


def branch(name, stages, case, masks, plan, solve):
    start = perf_counter()
    points, matched = case["points"], case["matched"]
    skip = False
    if name.startswith("skip_") or name == "direction":
        info = gate(masks[None], plan[None], case["parent"], points, case["targets"], matched)
        if name.startswith("skip_") and info["skip"][0]:
            matched = np.zeros_like(matched)
            skip = True
        elif name.endswith("direction"):
            order = orders(plan[None], case["parent"], case["targets"], points, info["add"])
            points = np.take_along_axis(points, order["direction"], axis=1)
    stats, raw = acquire(dict(case, points=points, matched=matched), stages, solve)
    stats.update(wall=perf_counter()-start, points=sum(stats["counts"]), skip=skip,
                 rounds=len(stats["batches"]))
    return stats, raw


def setup(out, cfg):
    files = {}
    def checked(path, expected=None):
        h = digest(path)
        if h != files.get(str(path), h) or (expected is not None and h != expected):
            raise ValueError(f"changed: {path}")
        files[str(path)] = h
        return path
    for path, h in cfg["locks"].items():
        checked(Path(path), h)
    for name in ("skip_timing", "parent_skip", "first_child_point", "child_stopping",
                 "stopping_cost", "live_stopping", "online_parent", "child_locations",
                 "screen_decisions", "band_sampling"):
        checked(Path(__file__).with_name(name+".py"))
    for path in ("src/phc2d/solvers/full_cell.py", "src/phc2d/replay/generated_masks.py"):
        checked(Path(path))
    checked(out/"config.resolved.yaml")
    src = yaml.safe_load(Path(cfg["source"]).read_text())
    folders = {s:Path(src["masks"])/str(s) for s in src["seeds"]}
    panels = {s:read(checked(f/"lock.json", src["rosters"][s]))["rows"] for s,f in folders.items()}
    rows = balanced(panels, cfg["methods"], **cfg["sample"])
    if len(rows) != 24:
        raise ValueError("expected twelve strata")
    write(out/"roster.json", rows)
    checked(out/"roster.json")
    inputs = {}
    grid = None
    for seed, folder in folders.items():
        q, _, (grid_file, h, action_file, a, _, _) = prepare(src, seed, checked)
        masks = np.load(checked(folder/"pool.npy"))
        with np.load(checked(grid_file, h)) as f:
            omega = f["omega"]
            if grid is None:
                grid = f["k"]
            np.testing.assert_array_equal(grid, f["k"])
        with np.load(checked(action_file, a)) as f:
            actions = f["spread/full"]
        for row in rows:
            if row["seed"] != seed:
                continue
            i = row["index"]
            np.testing.assert_array_equal(omega[i,0,q["plan"][i]], q["parent"][i])
            inputs[seed,i] = dict(masks=masks[i], targets=q["targets"][i:i+1],
                                  matched=q["matched"][i:i+1], ref_clean=q["clean"][i:i+1],
                                  reference=omega[i], plan=q["plan"][i],
                                  locations=q["points"][i], action=actions[i])
    feedback = Path(cfg["feedback"])
    params = dict(np.load(feedback/"prior.npz"))
    options = {k:params[k].item() for k in ("batch","length","residual_sd","noise","beta","separation","extra")}
    sampler = BandSampler(grid, params["support"], params["history"], options)
    screen = yaml.safe_load((Path(cfg["screen"])/"config.resolved.yaml").read_text())["geometry"]
    budget = yaml.safe_load((feedback/"config.resolved.yaml").read_text())["queries"]
    np.save(out/"k.npy", grid)
    write(out/"lock.json", files)
    return rows, inputs, grid, sampler, screen, budget


def run(out):
    if (not sys.platform.startswith("linux") or Path(sys.prefix).name != "meep_env"
            or any(os.environ.get(v) != "1" for v in ("MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","OMP_NUM_THREADS"))):
        raise RuntimeError("use WSL meep_env with single-thread workers")
    start = perf_counter()
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    settings = cfg["solver"]
    roster, inputs, grid, sampler, screen, budget = setup(out, cfg)
    rows = []
    print("locked", len(roster))
    with ProcessPoolExecutor(settings["workers"], mp_context=get_context("spawn")) as pool:
        first = inputs[roster[0]["seed"],roster[0]["index"]]
        ids = sampler.reps[sampler.base][:settings["workers"]]
        jobs = [pool.submit(solve_part, first["masks"][0], grid[[i]], settings["resolution"]) for i in ids]
        warm = np.vstack([job.result()[0] for job in jobs])
        np.savez_compressed(out/"warm.npz", ids=ids, bands=warm)
        np.testing.assert_allclose(warm[:,7:9], first["reference"][0,ids], atol=settings["tolerance"], rtol=0)
        print("warm", len(ids))
        for j, entry in enumerate(roster):
            item = inputs[entry["seed"],entry["index"]]
            case, stats, data = prefix(pool, item, grid, sampler, screen, budget, settings)
            row = dict(entry, shared=stats)
            np.savez_compressed(out/f"{j}_input.npz", **item, **data)
            solve = dispatch(pool, case, settings["resolution"])
            print(j, "parent", round(stats["wall"], 3))
            for key in entry["order"]:
                rec, raw = branch(key, cfg["methods"][key], case, item["masks"], data["fresh_plan"], solve)
                np.savez_compressed(out/f"{j}_{key}.npz", **raw)
                worst = 0.
                for b in range(rec["rounds"]):
                    arms, ix, freq = (raw[f"{b}_{k}"] for k in ("arms", "ix", "spectrum"))
                    diff = freq[...,7:9] - item["reference"][1+arms[:,None],ix]
                    worst = max(worst, float(np.abs(diff).max()))
                rec.update(error=worst, same_archived=bool(rec["action"]==item["action"]))
                row[key] = rec
                if worst > settings["tolerance"]:
                    write(out/f"{j}_error.json", row)
                    raise ValueError(f"child error {worst}")
                print(j, key, rec["points"], rec["action"], round(rec["wall"], 3))
            rows.append(row)
            write(out/f"{j}_case.json", row)
    for path, h in read(out/"lock.json").items():
        if digest(Path(path)) != h:
            raise ValueError(f"input changed {path}")
    results = {k:summarize(rows,k,**cfg["bootstrap"]) for k in cfg["methods"] if k!="full"}
    write(out/"metrics.json", rows)
    write(out/"results.json", results)
    write(out/"run.meta.json", dict(python=sys.executable, numpy=np.__version__, seconds=perf_counter()-start,
                                     warm=len(ids), measured=sum(r["shared"]["points"]+
                                      sum(r[k]["points"] for k in cfg["methods"]) for r in rows)))
    print("complete", results[cfg["primary"]])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
