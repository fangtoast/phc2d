"""Measure fresh parent acquisition and paired child stopping without conditioning on outcomes."""
from __future__ import annotations

import csv
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import permutations
from multiprocessing import get_context
import os
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .band_sampling import BandSampler
from .child_locations import choose
from .online_parent import measure, read, solve_part, write
from .screen_decisions import geometry
from .spectral_replay import digest
from .stopping_cost import acquire, solver


def sample(panels, methods, *, seed, each, order_seed):
    """Only design identifiers determine sampling. No mask or measurement is consulted."""
    strata = {}
    for run, entries in panels.items():
        for i,r in enumerate(entries):
            key = (run, r["arm"], r["frequency"])
            index = strata.setdefault(key, {})
            if r["noise_offset"] in index:
                raise ValueError("duplicate noise identifier")
            index[r["noise_offset"]] = i
    offsets = sorted(next(iter(strata.values())))
    if (each < 1 or len(strata)*each > len(offsets)
            or any(sorted(d) != offsets for d in strata.values())):
        raise ValueError("incomplete or insufficient offset support")
    pool = iter(np.random.default_rng(seed).permutation(offsets))
    rows = []
    for group, (run, arm, freq) in enumerate(sorted(strata)):
        for _ in range(each):
            offset = int(next(pool))
            rows.append(dict(seed=run, generator=arm, frequency=freq, noise=offset, group=group,
                             index=strata[run,arm,freq][offset]))
    rng = np.random.default_rng(order_seed)
    orders = list(permutations(methods))
    sequence = np.arange(len(rows)) % len(orders)
    rng.shuffle(rows)
    rng.shuffle(sequence)
    for row, i in zip(rows, sequence):
        row["order"] = list(orders[i])
    return rows


def summarize(rows, name, seed, draws):
    groups = np.array([r["group"] for r in rows])
    ids = np.stack([np.flatnonzero(groups==i) for i in np.unique(groups)])
    if len(np.unique([r["noise"] for r in rows])) != len(rows):
        raise ValueError("duplicate paired units")
    rng = np.random.default_rng(seed)
    take = rng.integers(ids.shape[1], size=(draws,*ids.shape))
    bootstrap = ids[np.arange(len(ids))[None,:,None],take]
    def field(key, unit, total):
        return np.array([r[key][unit]+(r["shared"][unit] if total else 0) for r in rows])
    result = {}
    for unit, total in [("wall", True), ("wall", False), ("cpu", True), ("points", True)]:
        a,b = (field(k,unit,total) for k in (name, "full"))
        d = a-b
        result[("total_" if total else "child_")+unit] = dict(
            mean_delta=float(d.mean()), interval=np.percentile(d[bootstrap].mean((1,2)),[2.5,97.5]).tolist(),
            candidate=float(a.sum()), control=float(b.sum()), ratio=float(a.sum()/b.sum()),
            median_ratio=float(np.median(a[b>0]/b[b>0])), lower=int((d<0).sum()), higher=int((d>0).sum()))
    result["changed"] = [i for i,r in enumerate(rows) if r[name]["action"] != r["full"]["action"]]
    result["passed"] = not result["changed"] and result["total_wall"]["interval"][1] < 0
    return result


def prepare(out, cfg):
    old, feedback, replay = [Path(cfg[k]) for k in ("archive","feedback","replay")]
    locks = {}
    files = {}
    for f in [old/"lock.json",feedback/"lock.json",replay/"lock.json",replay/"decisions.json",
              feedback/"transfer_freeze.json",replay/"cost_freeze.json",out/"config.resolved.yaml",
              Path(__file__), Path("src/phc2d/solvers/full_cell.py"), Path("src/phc2d/replay/generated_masks.py")]:
        files[str(f)] = digest(f)
    for root in (old,feedback,replay):
        locks.update(read(root/"lock.json"))
    locks.update(read(feedback/"transfer_freeze.json")["digest"])
    locks.update(read(replay/"cost_freeze.json")["inputs"])
    locks.update({str(replay/k):v for k,v in read(replay/"decisions.json").items()})
    def check(f):
        files[str(f)] = digest(f)
        if files[str(f)] != locks[str(f)]:
            raise ValueError(f"input changed {f}")
        return f
    for f in Path(__file__).parent.glob("*.py"):
        if f.stem in ("online_parent","child_locations","screen_decisions","band_sampling",
                      "stopping_cost","child_stopping","child_measurements"):
            files[str(f)] = digest(f)
            if str(f) in locks:
                check(f)
    roots = {s:Path(cfg["generated"])/str(s) for s in cfg["seeds"]}
    panels = {s:read(check(d/"lock.json"))["rows"] for s,d in roots.items()}
    roster = sample(panels, cfg["methods"], **cfg["sample"])
    write(out/"roster.json", roster)
    print("locked", [(r["seed"],r["index"]) for r in roster], flush=True)
    params = dict(np.load(check(feedback/"prior.npz")))
    options = {k:params[k].item() for k in ("batch","length","residual_sd","noise","beta","separation","extra")}
    geometry_cfg = yaml.safe_load(check(Path(cfg["screen"])/"config.resolved.yaml").read_text())["geometry"]
    budget = yaml.safe_load(check(feedback/"config.resolved.yaml").read_text())["queries"]
    costs = read(replay/"cost_freeze.json")["methods"]
    if not all(costs[k] == v for k,v in cfg["methods"].items()):
        raise ValueError("changed schedule")
    inputs = {}
    for seed,folder in roots.items():
        masks = np.load(check(folder/"pool.npy"))
        q = dict(np.load(check(feedback/f"{seed}_queries.npz")))
        z = np.load(check(old/f"{seed}_grid.npz"))
        grid, omega = z["k"], z["omega"]
        np.testing.assert_array_equal(q["k"], grid)
        actions = np.load(check(replay/f"{seed}_actions.npz"))["spread/full"]
        for row in roster:
            if row["seed"] != seed:
                continue
            i = row["index"]
            if [sha256(x.tobytes()).hexdigest() for x in masks[i]] != panels[seed][i]["sha256"]:
                raise ValueError("changed masks")
            if row["frequency"] != q["targets"][i,0]:
                raise ValueError("target changed")
            inputs[seed,i] = dict(masks=masks[i], targets=q["targets"][i:i+1], matched=q["matched"][i:i+1],
                                  ref_clean=q["clean"][i:i+1], reference=omega[i], plan=q["plan/adaptive"][i],
                                  locations=q["points/adaptive/spread"][i], action=actions[i])
        if seed == cfg["seeds"][0]:
            np.save(out/"k.npy", grid)
            np.savez_compressed(out/"prior.npz", **params)
        else:
            np.testing.assert_array_equal(np.load(out/"k.npy"), grid)
    write(out/"lock.json", files)
    sampler = BandSampler(grid, params["support"], params["history"], options)
    return roster, inputs, grid, sampler, geometry_cfg, budget


def prefix(pool, item, grid, sampler, geometry_cfg, budget, settings):
    def solve(ids):
        jobs = [pool.submit(solve_part, item["masks"][0], pts, settings["resolution"])
                for pts in np.split(grid[ids], settings["workers"])]
        values = [j.result() for j in jobs]
        return np.vstack([r[0] for r in values]), sum(r[1] for r in values)
    t = perf_counter()
    _, clean = geometry(item["masks"][None], geometry_cfg)
    plan, bands, batches = measure(sampler, "adaptive", solve, t)
    parent = bands[None,:,7:9].astype(np.float32)
    loc = choose(parent, grid[plan][None], np.zeros((1, 1, 2, len(plan), 2)), "spread", budget)
    points = plan[loc[0,:,0]]
    wall = perf_counter()-t
    np.testing.assert_array_equal(clean, item["ref_clean"])
    if len(plan) != budget["parent"] or not np.isfinite(bands).all():
        raise ValueError("unexpected parent prefix")
    error = float(np.abs(parent[0]-item["reference"][0,plan]).max())
    if error > settings["tolerance"]:
        raise ValueError(f"parent error {error}")
    data = dict(parent=parent, targets=item["targets"], clean=clean, matched=item["matched"], points=points,
                band=settings["lower_band"], cells=item["masks"][1:], grid=grid)
    stats = dict(wall=wall, cpu=batches[-1]["cpu"], batches=batches, points=len(plan), error=error,
                 same_parent=bool(np.array_equal(plan,item["plan"])),
                 same_children=bool(np.array_equal(points[0],item["locations"])))
    return data, stats, dict(fresh_plan=plan, fresh_bands=bands, fresh_points=points)


def run(out):
    if (not sys.platform.startswith("linux") or Path(sys.prefix).name != "meep_env"
            or any(os.environ.get(v) != "1" for v in ("MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","OMP_NUM_THREADS"))):
        raise RuntimeError("WSL meep_env with single-thread workers required")
    start = perf_counter()
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    roster, inputs, grid, sampler, screen, budget = prepare(out, cfg)
    settings = cfg["solver"]
    rows = []
    with ProcessPoolExecutor(settings["workers"], mp_context=get_context("spawn")) as pool:
        first = inputs[roster[0]["seed"],roster[0]["index"]]
        warm_ids = sampler.reps[sampler.base][:settings["workers"]]
        jobs = [pool.submit(solve_part, first["masks"][0], grid[[ix]], settings["resolution"]) for ix in warm_ids]
        warm = np.vstack([j.result()[0] for j in jobs])
        np.savez_compressed(out/"warm.npz", ids=warm_ids, bands=warm)
        np.testing.assert_allclose(warm[:,7:9],first["reference"][0,warm_ids],atol=settings["tolerance"],rtol=0)
        print("warm", len(warm), flush=True)
        for j, entry in enumerate(roster):
            item = inputs[entry["seed"],entry["index"]]
            case, stats, data = prefix(pool,item,grid,sampler,screen,budget,settings)
            row = dict(entry, shared=stats)
            print(j,"prefix",round(stats["wall"],2),stats["same_parent"],stats["same_children"],flush=True)
            np.savez_compressed(out/f"{j}_input.npz", **item, **data)
            solve = solver(pool, case, settings["resolution"])
            for key in entry["order"]:
                measures, raw = acquire(case,cfg["methods"][key],solve)
                np.savez_compressed(out/f"{j}_{key}.npz", **raw)
                worst = 0.
                for b in range(len(measures["batches"])):
                    arms, ix, freq = (raw[f"{b}_{k}"] for k in ("arms","ix","spectrum"))
                    diff = freq[...,7:9]-item["reference"][1+arms[:,None],ix]
                    worst = max(worst, float(np.abs(diff).max()))
                measures.update(error=worst, points=sum(measures["counts"]),
                                same_archived=bool(measures["action"]==item["action"]))
                row[key] = measures
                if worst > settings["tolerance"]:
                    write(out/f"{j}_error.json",row)
                    raise ValueError(f"child error {worst}")
            rows.append(row)
            write(out/f"{j}_case.json", row)
            print(j,"done",[(k,row[k]["points"],row[k]["action"],round(row[k]["wall"],2))
                            for k in cfg["methods"]],flush=True)
    summaries = {k:summarize(rows,k,**cfg["bootstrap"]) for k in cfg["methods"] if k!="full"}
    write(out/"metrics.json",rows)
    write(out/"results.json",summaries)
    with (out/"history.csv").open("x", newline="") as f:
        w = csv.writer(f)
        w.writerow(["seed","index","noise","order","method","wall","cpu","points","child_wall","action","archived"])
        for r in rows:
            for i,k in enumerate(r["order"]):
                w.writerow([r["seed"],r["index"],r["noise"],i,k,
                            *[r["shared"][u]+r[k][u] for u in ("wall","cpu","points")],
                            r[k]["wall"],r[k]["action"],r[k]["same_archived"]])
    write(out/"run.meta.json",dict(python=sys.executable,numpy=np.__version__,seconds=perf_counter()-start,
                                   warm=len(warm),measured=sum(r["shared"]["points"]+
                                    sum(r[k]["points"] for k in cfg["methods"]) for r in rows)))
    print("PASS checks",summaries[cfg["primary"]],flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
