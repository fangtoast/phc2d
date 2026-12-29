"""Compare real MPB child timing for fixed and bounded batches on a frozen design."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
from itertools import permutations
from multiprocessing import get_context
import os
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .child_stopping import stop_queries
from .online_parent import read, solve_part, write
from .spectral_replay import digest


ORDERS = list(permutations(("full", "split", "staged")))


def acquire(case, stages, solve):
    """Only pass measured points back to the stopping rule. Time the child branch alone."""
    batches, records = [], []
    def observe(rows, arms, ix):
        t = perf_counter()
        freq, cpu = solve(arms, ix)
        if (freq.shape[:2] != ix.shape or not np.isfinite(freq).all()
                or not np.isfinite(cpu) or cpu < 0):
            raise ValueError("invalid measurements")
        records.append((arms, ix, freq))
        batches.append(dict(cpu=float(cpu), wall=perf_counter()-t, queries=int(ix.size)))
        return freq[..., case["band"]-1:case["band"]+1].astype(np.float32)
    start = perf_counter()
    action, counts = stop_queries(case["parent"], case["targets"], case["clean"], case["matched"],
                                  case["points"], stages, observe)
    wall = perf_counter()-start
    stats = dict(action=int(action[0]), counts=counts[0].tolist(), wall=wall, batches=batches,
                 cpu=sum(b["cpu"] for b in batches))
    arrays = {str(i)+"_"+key:v for i, part in enumerate(records)
              for key,v in zip(("arms", "ix", "spectrum"), part)}
    return stats, arrays


def validate(case, stats, arrays, expected, tolerance):
    error = 0.
    for i in range(len(stats["batches"])):
        arms, ix, freq = (arrays[f"{i}_{name}"] for name in ("arms", "ix", "spectrum"))
        ref = case["reference"][arms[:, None], ix]
        diff = freq[..., case["band"]-1:case["band"]+1]-ref
        error = max(error, float(np.abs(diff).max()))
    if error > tolerance:
        raise ValueError(f"archived spectrum discrepancy {error}")
    np.testing.assert_array_equal(stats["counts"], expected)
    if stats["action"] != case["action"]:
        raise ValueError("decision changed")
    return error


def solver(pool, case, resolution):
    def solve(arms, ix):
        jobs = [pool.submit(solve_part, case["cells"][arm], case["grid"][block], resolution)
                for arm, ids in zip(arms, ix, strict=True) for block in np.split(ids, 2)]
        result = [job.result() for job in jobs]
        bands = np.stack([np.vstack([part[0] for part in result[i:i+2]]) for i in range(0, len(jobs), 2)])
        return bands, sum(row[1] for row in result)
    return solve


def prepare(out, cfg):
    src, old = Path(cfg["replay"]), Path(cfg["archive"])
    locked = read(src/"lock.json")
    locked.update(read(old/"lock.json"))
    locked.update({str(src/f):v for f,v in read(src/"decisions.json").items()})
    files = {str(f):digest(f) for f in (Path(__file__), out/"config.resolved.yaml", src/"decisions.json",
                                        src/"lock.json", old/"lock.json")}
    def check(f, key=None):
        files[str(f)] = digest(f)
        if files[str(f)] != locked[str(key or f)]:
            raise ValueError(f"source changed {f}")
        return f
    from . import child_stopping
    check(Path(child_stopping.__file__))
    prior = yaml.safe_load(check(src/"config.resolved.yaml").read_text())
    cases = {}
    for group in (2, 8):
        if sorted(j for _, _, n, j in cfg["cases"] if n == group) != list(range(len(ORDERS))):
            raise ValueError("unbalanced order")
    for seed in prior["seeds"]:
        root = Path(cfg["generated"])/str(seed)
        rows = read(check(root/"lock.json"))["rows"]
        masks = np.load(check(root/"pool.npy"))
        q = dict(np.load(check(src/f"{seed}_queries.npz", Path(prior["feedback"])/f"{seed}_queries.npz")))
        ref = np.load(check(old/f"{seed}_grid.npz"))["omega"]
        acts = np.load(check(src/f"{seed}_actions.npz"))["spread/full"]
        counts = dict(np.load(check(src/f"{seed}_counts.npz")))
        for s, i, n, j in cfg["cases"]:
            if seed != s:
                continue
            expected = {name:counts["spread/"+name][i].tolist() for name in ORDERS[j]}
            if expected["staged"] != [n,n] or expected["split"] != [max(4,n)]*2 or expected["full"] != [8,8]:
                raise ValueError("case stratum changed")
            if [sha256(m.tobytes()).hexdigest() for m in masks[i]] != rows[i]["sha256"]:
                raise ValueError("cell identity changed")
            cases[s,i] = dict(parent=q["parent/adaptive"][i:i+1], targets=q["targets"][i:i+1],
                              clean=q["clean"][i:i+1], matched=q["matched"][i:i+1],
                              points=q["points/adaptive/spread"][i:i+1], band=cfg["solver"]["lower_band"],
                              grid=q["k"], reference=ref[i,1:], cells=masks[i,1:], action=int(acts[i]),
                              expected=expected)
    if len(cases) != len(cfg["cases"]):
        raise ValueError("duplicate or missing case")
    write(out/"lock.json", files)
    return cases, prior["schedules"]


def summarize(rows):
    result = {}
    for group in ("all", "early", "continue"):
        part = [r for r in rows if group == "all" or r["group"] == group]
        ratios = {}
        for name in ("split", "staged"):
            for metric in ("wall", "cpu"):
                v = [r[name][metric]/r["full"][metric] for r in part]
                ratios[name+"_"+metric] = dict(median=float(np.median(v)), faster=sum(x<1 for x in v),
                                              total=sum(r[name][metric] for r in part)/sum(r["full"][metric] for r in part))
        result[group] = ratios
    return result


def run(out):
    if (not sys.platform.startswith("linux") or Path(sys.prefix).name != "meep_env"
            or any(os.environ.get(v) != "1" for v in ("MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"))):
        raise RuntimeError("expected WSL Ubuntu meep_env with single-thread workers")
    start = perf_counter()
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    settings = cfg["solver"]
    cases, stages = prepare(out, cfg)
    rows = []
    with ProcessPoolExecutor(settings["workers"], mp_context=get_context("spawn")) as pool:
        for seed,i,n,j in cfg["cases"]:
            case = cases[seed,i]
            solve = solver(pool, case, settings["resolution"])
            key = f"{seed}_{i}"
            row = dict(seed=seed, case=i, group="early" if n == 2 else "continue", order=ORDERS[j])
            np.savez_compressed(out/(key+"_input.npz"), **{k:v for k,v in case.items() if k != "expected"})
            if not rows:
                ix = np.tile(case["points"][0,:2], (2,1))
                warm, cpu = solve([0,1], ix)
                np.savez_compressed(out/"warm.npz", spectrum=warm, cpu=cpu, points=ix)
                np.testing.assert_allclose(warm[..., case["band"]-1:case["band"]+1],
                                           case["reference"][:,ix[0]], atol=settings["tolerance"], rtol=0)
                print("warm", cpu, flush=True)
            for name in row["order"]:
                stats, arrays = acquire(case, stages[name], solve)
                np.savez_compressed(out/f"{key}_{name}.npz", **arrays)
                write(out/f"{key}_{name}.json", stats)
                stats["error"] = validate(case, stats, arrays, case["expected"][name], settings["tolerance"])
                row[name] = stats
                print(key, name, stats["counts"], round(stats["wall"],3), stats["error"], flush=True)
            rows.append(row)
    summary = summarize(rows)
    write(out/"metrics.json", rows)
    write(out/"results.json", summary)
    with (out/"history.csv").open("x", newline="") as f:
        w = csv.writer(f)
        w.writerow(["seed", "case", "group", "order", "method", "wall", "cpu", "queries", "action", "error"])
        for r in rows:
            for idx,k in enumerate(r["order"]):
                x = r[k]
                w.writerow([r["seed"],r["case"],r["group"],idx,k,x["wall"],x["cpu"],sum(x["counts"]),
                            x["action"],x["error"]])
    write(out/"run.meta.json", dict(python=sys.executable, numpy=np.__version__, seconds=perf_counter()-start,
                                    warm=4, measured=sum(sum(r[k]["counts"]) for r in rows for k in r["order"])))
    print("PASS", summary["all"], flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
