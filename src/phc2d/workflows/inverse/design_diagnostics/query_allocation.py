"""Separate evidence for scoring a parent from evidence for placing its children's queries."""
from __future__ import annotations

import csv
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .child_locations import choose, observe
from .generated_queries import evaluate
from .online_parent import read, write
from .screen_decisions import compare, decide, observations
from .spectral_replay import digest


def positions(grid, plan, values, arm, cap):
    score, locate, count = arm
    used = max(score, locate)
    if (used + 2*count > cap or count < 4 or min(score, locate) < 44
            or used > plan.shape[1] or values.shape != (*plan.shape, 2)
            or (plan[:, :used] < 0).any() or (plan[:, :used] >= len(grid)).any()
            or (np.diff(np.sort(plan[:, :used], axis=1)) == 0).any()):
        raise ValueError("invalid query allocation")
    # Four observations mean the four anchors alone. A fifth point is never measured.
    budget = dict(parent=locate, children=max(count, 5), anchors=4)
    prefix = plan[:, :locate]
    placeholder = np.zeros((1, len(plan), 2, locate, 2))
    loc = choose(values[:, :locate], grid[prefix], placeholder, "spread", budget)
    np.testing.assert_array_equal(loc[0, :, 0], loc[0, :, 1])
    return np.take_along_axis(prefix, loc[0, :, 0, :count], axis=1)


def policy(parent, child, clean, matched, targets, method):
    scores = observations(parent, child, targets)
    selected = decide(scores, clean, matched, method, 0.)
    active = matched[:, None] & ((~(clean[:, 0] & (scores[:, 0] > 0)))[:, None] | clean[:, 1:])
    if method != "screen_positive":
        raise ValueError("changed screen")
    # Excluded actions cannot change the comparison.
    masked = scores.copy()
    masked[:, 1:] = np.where(active, masked[:, 1:], -np.inf)
    np.testing.assert_array_equal(selected, masked.argmax(1))
    return selected, active


def assess(z, actions, cfg):
    complete = z["converged"].all(1)
    rows, losses, pairs = {}, {}, {}
    for key, (score, locate, count) in cfg["arms"].items():
        chosen = actions[key]
        row, loss = evaluate(z["status"], z["margin"], z["clean"], complete, chosen)
        active = actions["active/"+key]
        cost = max(score, locate) + count*active.sum(1)
        rounds = 1 + (max(score, locate)-44)//8 + active.any(1).astype(int)
        row.update(points=int(cost.sum()), rounds=int(rounds.sum()), max_points=int(cost.max()))
        rows[key], losses[key] = row, loss
    for a, b in [cfg["primary"], *cfg["secondary"]]:
        stats = compare(rows, losses, a, b, z, cfg)
        x, y = actions[a], actions[b]
        stats.update(changed=np.flatnonzero(x != y).tolist(),
                     keep_flip=int(((x == 0) != (y == 0)).sum()),
                     edit_flip=int(((x > 0) & (y > 0) & (x != y)).sum()),
                     passed=all(stats[k] for k in ("original_gate", "screen_ok", "unresolved_ok")))
        pairs[a+"-"+b] = stats
    return dict(complete=int(complete.sum()), methods=rows, comparisons=pairs)


def run(out):
    start = perf_counter()
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    root, old = Path(cfg["feedback"]), Path(cfg["archive"])
    files = {str(f):digest(f) for f in (out/"config.resolved.yaml", Path(__file__),
             *[Path(__file__).with_name(k+".py") for k in ("child_locations", "child_measurements",
               "generated_queries", "generated_spectra", "screen_decisions", "band_sampling")])}

    def check(f, expected):
        files[str(f)] = digest(f)
        if files[str(f)] != expected:
            raise ValueError(f"archive changed {f}")
        return f

    locks = {k:read(check(root/(k+".json"), cfg["hashes"][k])) for k in ("lock", "queries", "decisions")}
    plans, decisions = {}, {}
    for seed in cfg["seeds"]:
        q = np.load(check(root/f"{seed}_queries.npz", locks["queries"][str(seed)]))
        path = old/f"{seed}_plans.npz"
        plan = np.load(check(path, locks["lock"][str(path)]))
        for field, key in [("k", "k"), ("matched", "matched"), ("plan/adaptive", "plan"),
                           ("parent/adaptive", "parent")]:
            np.testing.assert_array_equal(q[field], plan[key])
        np.testing.assert_array_equal(q["targets"].ravel(), plan["targets"][plan["target"]])
        n = max(max(v[:2]) for v in cfg["arms"].values())
        data = dict(k=q["k"], matched=q["matched"], clean=q["clean"], targets=q["targets"],
                    plan=plan["plan68"][:, :n], parent=plan["values68"][:, :n])
        np.testing.assert_array_equal(data["plan"][:, :52], q["plan/adaptive"])
        np.testing.assert_array_equal(data["parent"][:, :52], q["parent/adaptive"])
        for name, arm in cfg["arms"].items():
            data["points/"+name] = positions(data["k"], data["plan"], data["parent"], arm, cfg["budget"]["max_points"])
        np.testing.assert_array_equal(data["points/balanced"], q["points/adaptive/spread"])
        file = out/f"{seed}_queries.npz"
        np.savez_compressed(file, **data)
        plans[seed] = digest(file)
    write(out/"queries.json", plans)
    for seed in cfg["seeds"]:
        q = dict(np.load(check(out/f"{seed}_queries.npz", plans[seed])))
        ref = check(root/f"{seed}_reference.npz", cfg["hashes"][seed])
        with np.load(ref) as bank:
            raw = bank["omega"]
        np.testing.assert_array_equal(q["parent"], np.take_along_axis(raw[:, 0], q["plan"][..., None], axis=1))
        actions = {}
        for name, (score, _, count) in cfg["arms"].items():
            plan = np.broadcast_to(q["points/"+name][None, :, None], (1, len(raw), 2, count))
            child = observe(raw[:, 1:], plan)[0]
            hidden = np.full_like(raw[:, 1:], np.nan)
            np.put_along_axis(hidden, plan[0, ..., None], child, axis=2)
            np.testing.assert_array_equal(observe(hidden, plan)[0], child)
            actions[name], actions["active/"+name] = policy(q["parent"][:, :score], child, q["clean"],
                                                            q["matched"], q["targets"], cfg["decision"])
            actions["child/"+name] = child
        baseline = np.load(check(root/f"{seed}_actions.npz", locks["decisions"][str(seed)]))
        np.testing.assert_array_equal(actions["balanced"], baseline["adaptive/spread"])
        np.testing.assert_array_equal(actions["child/balanced"], baseline["values/adaptive/spread"])
        file = out/f"{seed}_actions.npz"
        np.savez_compressed(file, **actions)
        decisions[seed] = digest(file)
    write(out/"decisions.json", decisions)
    metrics = {}
    with (out/"history.csv").open("x", newline="") as stream:
        w = csv.writer(stream)
        w.writerow(["seed", "index", "noise", "complete", *cfg["arms"]])
        for seed in cfg["seeds"]:
            z = dict(np.load(check(root/f"{seed}_reference.npz", cfg["hashes"][seed])))
            actions = dict(np.load(check(out/f"{seed}_actions.npz", decisions[seed])))
            q = np.load(check(out/f"{seed}_queries.npz", plans[seed]))
            for field in ("matched", "clean"):
                np.testing.assert_array_equal(q[field], z[field])
            if len(z["noise"]) != 256 or len(np.unique(z["noise"])) != 64:
                raise ValueError("incorrect paired panel")
            metrics[seed] = assess(z, actions, cfg)
            for i, j in enumerate(z["noise"]):
                w.writerow([seed, i, j, z["converged"][i].all(), *[actions[k][i] for k in cfg["arms"]]])
            print(seed, metrics[seed]["comparisons"]["-".join(cfg["primary"])], flush=True)
    write(out/"lock.json", files)
    write(out/"metrics.json", metrics)
    write(out/"results.json", {seed:m["comparisons"]["-".join(cfg["primary"])]["passed"]
                               for seed, m in metrics.items()})
    write(out/"run.meta.json", dict(python=sys.executable, numpy=np.__version__, seconds=perf_counter()-start,
                                   solver_calls=0, scope="revealed B8 replay only"))


if __name__ == "__main__":
    run(Path(sys.argv[1]))