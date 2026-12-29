"""Separate parent history, parent feedback and child placement on frozen B8 grids."""
from __future__ import annotations

import csv
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from phc2d.replay.sparse_parent import parent_grid
from .band_sampling import BandSampler, orbit_distances
from .child_locations import choose, observe
from .generated_queries import evaluate
from .online_parent import read, write
from .query_budget import select
from .screen_decisions import compare, decide, observations
from .spectral_replay import digest, support_index


def fixed_children(points, count):
    """Offsets among the initial parent locations, independent of any spectrum."""
    anchors = np.flatnonzero(((points == -.5) | (points == 0)).all(1))
    if len(anchors) != 4 or not 4 <= count <= len(points):
        raise ValueError("invalid fixed support")
    dist = orbit_distances(points.astype(float))
    loc = list(anchors)
    while len(loc) < count:
        nearest = dist[loc].min(0)
        nearest[loc] = -np.inf
        loc.append(int(nearest.argmax()))
    return np.asarray(loc)


def trace(samplers, policy, mothers):
    if policy in ("adaptive", "kernel"):
        return select(samplers[policy], mothers, "adaptive")
    sampler = samplers["adaptive"]
    if policy not in ("historical", "farthest"):
        raise ValueError("unknown acquisition")
    plan = sampler.reps[sampler.fixed[policy]]
    return np.broadcast_to(plan, (len(mothers), len(plan))).copy()


def queries(mothers, grid, samplers, cfg):
    budget = cfg["queries"]
    base = samplers["adaptive"]
    first = base.reps[base.base]
    if len(first) != budget["base"]:
        raise ValueError("base changed")
    common = first[fixed_children(grid[first], budget["children"])]
    data = dict(k=grid, initial=first, fixed=common)
    for policy in cfg["parents"]:
        plan = trace(samplers, policy, mothers)
        if plan.shape != (len(mothers), budget["parent"]) or (np.diff(np.sort(plan, axis=1)) == 0).any():
            raise ValueError("wrong parent budget")
        np.testing.assert_array_equal(plan[:, :len(first)], np.broadcast_to(first, (len(plan), len(first))))
        obs = np.take_along_axis(mothers, plan[..., None], axis=1)
        loc = choose(obs, grid[plan], np.zeros((1, len(mothers), 2, len(plan[0]), 2)), "spread", budget)
        np.testing.assert_array_equal(loc[0, :, 0], loc[0, :, 1])
        data["plan/"+policy] = plan
        data["parent/"+policy] = obs
        data["points/"+policy+"/spread"] = np.take_along_axis(plan, loc[0, :, 0], axis=1)
        data["points/"+policy+"/fixed"] = np.broadcast_to(common, (len(mothers), len(common)))
    return data


def act(query, children, cfg, rule):
    result = {}
    for policy in cfg["parents"]:
        for arm in cfg["child_rules"]:
            key = policy+"/"+arm
            p = query["points/"+key]
            plan = np.broadcast_to(p[None, :, None], (1, len(p), 2, p.shape[1]))
            values = observe(children, plan)[0]
            hidden = np.full_like(children, np.nan)
            np.put_along_axis(hidden, plan[0, ..., None], values, axis=2)
            np.testing.assert_array_equal(observe(hidden, plan)[0], values)
            scores = observations(query["parent/"+policy], values, query["targets"])
            result[key] = decide(scores, query["clean"], query["matched"], cfg["decision"], rule["tolerance"])
            result["values/"+key] = values
    return result


def assess(z, actions, cfg):
    complete = z["converged"].all(1)
    rows, losses, contrasts = {}, {}, {}
    for k in actions:
        if k.startswith("values/"):
            continue
        rows[k], losses[k] = evaluate(z["status"], z["margin"], z["clean"], complete, actions[k])
    primary = cfg["primary"]["arm"]
    pairs = [(primary, k) for k in rows if k != primary]
    pairs += [(name+"/spread", name+"/fixed") for name in cfg["parents"] if name+"/spread" != primary]
    for x, y in pairs:
        stat = compare(rows, losses, x, y, z, cfg)
        stat["changed"] = np.flatnonzero(actions[x] != actions[y]).tolist()
        stat["changed_complete"] = int(((actions[x] != actions[y]) & complete).sum())
        stat["eligible"] = all(stat[key] for key in ("original_gate", "screen_ok", "unresolved_ok"))
        contrasts[x+" vs "+y] = stat
    return dict(complete=int(complete.sum()), methods=rows, comparisons=contrasts)


def run(out):
    start = perf_counter()
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    old, screen = Path(cfg["archive"]), Path(cfg["screen"])
    source = yaml.safe_load((old/"config.resolved.yaml").read_text())
    rule = yaml.safe_load((screen/"config.resolved.yaml").read_text())
    folder, history = Path(source["sampling"]), Path(source["history"])
    expected = read(old/"lock.json")
    expected.update(read(screen/"lock.json"))
    for suffix, lock in [("plans", "plans"), ("actions", "decisions")]:
        for seed, value in read(old/(lock+".json")).items():
            expected[str(old/f"{seed}_{suffix}.npz")] = value
    for name, sha in read(screen/"decisions.json").items():
        expected[str(screen/name)] = sha
    files = {str(f):digest(f) for f in (out/"config.resolved.yaml", Path(__file__), old/"lock.json",
                                       screen/"lock.json", screen/"metrics.json")}
    def check(path):
        files[str(path)] = digest(path)
        if files[str(path)] != expected[str(path)]:
            raise ValueError(f"changed archive {path}")
        return path
    check(old/"config.resolved.yaml")
    check(screen/"config.resolved.yaml")
    if rule["primary"] != cfg["decision"] or source["seeds"] != cfg["seeds"]:
        raise ValueError("protocol changed")
    main = yaml.safe_load(check(folder/"config.resolved.yaml").read_text())
    training = yaml.safe_load(check(history/"config.resolved.yaml").read_text())
    keep = np.array(read(check(history/"freeze.json"))["keep"])
    with np.load(check(Path(training["training"]))) as z:
        grid, bands = z["k"], z["band"]
        selected = keep[bands[keep] == 7]
        train = z["omega"][selected, 0]
    params = dict(main["acquisition"], extra=8)
    support = support_index(grid, parent_grid(9, boundary=True))
    samplers = {name:BandSampler(grid, support, data, params) for name, data in
                [("adaptive", train), ("kernel", np.zeros((2, len(grid), 2)))]}
    np.savez_compressed(out/"prior.npz", history=train, ids=selected, support=support,
                        reps=samplers["adaptive"].reps, **params)
    for seed in cfg["seeds"]:
        z = np.load(check(old/f"{seed}_grid.npz"))
        np.testing.assert_array_equal(grid, z["k"])
        data = queries(z["omega"][:, 0], grid, samplers, cfg)
        obs = np.load(check(screen/f"{seed}_observations.npz"))
        previous = np.load(check(old/f"{seed}_plans.npz"))
        np.testing.assert_array_equal(data["plan/adaptive"], previous["plan"])
        np.testing.assert_array_equal(data["points/adaptive/spread"], previous["points/spread"])
        for key in ("targets", "clean", "matched"):
            data[key] = obs[key]
        np.savez_compressed(out/f"{seed}_queries.npz", **data)
        print("locked", seed, flush=True)
    write(out/"queries.json", {s:digest(out/f"{s}_queries.npz") for s in cfg["seeds"]})
    for seed in cfg["seeds"]:
        path = out/f"{seed}_queries.npz"
        if digest(path) != read(out/"queries.json")[str(seed)]:
            raise ValueError("queries changed")
        z = np.load(check(old/f"{seed}_grid.npz"))
        actions = act(np.load(path), z["omega"][:, 1:], cfg, rule)
        prior = np.load(check(screen/f"{seed}_actions.npz"))
        np.testing.assert_array_equal(actions["adaptive/spread"], prior[cfg["decision"]])
        np.savez_compressed(out/f"{seed}_actions.npz", **actions)
    write(out/"decisions.json", {s:digest(out/f"{s}_actions.npz") for s in cfg["seeds"]})
    metrics = {}
    for seed in cfg["seeds"]:
        path = out/f"{seed}_actions.npz"
        if digest(path) != read(out/"decisions.json")[str(seed)]:
            raise ValueError("changed action")
        z = np.load(check(old/f"{seed}_reference.npz"))
        np.testing.assert_array_equal(z["clean"], np.load(out/f"{seed}_queries.npz")["clean"])
        np.savez_compressed(out/f"{seed}_reference.npz", omega=np.load(old/f"{seed}_grid.npz")["omega"],
                            **{k:z[k] for k in z})
        panel = assess(z, np.load(path), cfg)
        original = read(screen/"metrics.json")[str(seed)]["methods"][cfg["decision"]]
        for k, value in panel["methods"]["adaptive/spread"].items():
            np.testing.assert_allclose(value, original[k], rtol=0, atol=1e-12)
        metrics[seed] = panel
    write(out/"lock.json", files)
    write(out/"metrics.json", metrics)
    key = cfg["primary"]["arm"]+" vs "+cfg["primary"]["control"]
    results = {s:panel["comparisons"][key] for s,panel in metrics.items()}
    write(out/"results.json", results)
    with (out/"history.csv").open("x", newline="") as f:
        w = csv.writer(f)
        w.writerow(["seed", "method", "regret", "screened", "retained", "repaired", "unresolved"])
        for seed, panel in metrics.items():
            for k, row in panel["methods"].items():
                w.writerow([seed, k, *[row[x] for x in ("regret", "screened", "retained", "repaired", "unresolved")]])
    write(out/"run.meta.json", dict(history=len(train), seconds=perf_counter()-start, python=sys.executable,
                                    numpy=np.__version__, solver_calls=0))
    print("PASS", results, flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
