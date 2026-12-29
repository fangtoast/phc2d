"""Bound child margins using only their observed prefixes on frozen wave-vector plans."""
from __future__ import annotations

import csv
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .band_sampling import BandSampler
from .generated_queries import evaluate
from .generated_spectra import noise_contrast
from .online_parent import read, write
from .screen_decisions import compare, decide
from .spectral_replay import digest


def alternatives(q, prior, anchors):
    """Propose new child locations without reading parent values outside the measured plan."""
    params = {k: prior[k].item() for k in ("batch", "noise", "beta", "length", "residual_sd", "separation")}
    base, values = q["plan/adaptive"], q["parent/adaptive"]
    standard = q["points/adaptive/spread"]
    params["extra"] = base.shape[1] - len(q["initial"]) + params["batch"]
    sampler = BandSampler(q["k"], prior["support"], prior["history"], params)
    reps = sampler.reps
    lookup = {int(x): i for i, x in enumerate(reps)}
    n = standard.shape[1] - anchors
    if not 0 < anchors < standard.shape[1] or n > params["batch"]:
        raise ValueError("invalid extension size")
    plans = {"spread": standard, "next": standard.copy(), "far": standard.copy()}
    for i, (seen, obs) in enumerate(zip(base, values, strict=True)):
        # Stop at the request for a new batch. No frequency outside the prefix is needed.
        pending = []
        def observe(ix):
            start = len(pending)
            pending.extend(ix)
            if start == len(seen):
                return np.zeros((len(ix), obs.shape[-1]), dtype=obs.dtype)
            np.testing.assert_array_equal(seen[start:start+len(ix)], ix)
            return obs[start:start+len(ix)]
        ids = sampler.query("adaptive", observe)[0]
        np.testing.assert_array_equal(ids, pending)
        np.testing.assert_array_equal(ids[:len(seen)], seen)
        plans["next"][i, anchors:] = ids[len(seen):len(seen)+n]
        used = [lookup[int(x)] for x in standard[i, :anchors]]
        nearest = sampler.distance[used].min(0)
        nearest[[lookup[int(x)] for x in seen]] = -np.inf
        for j in range(anchors, standard.shape[1]):
            loc = int(nearest.argmax())
            if not np.isfinite(nearest[loc]):
                raise ValueError("not enough new orbits")
            plans["far"][i, j] = reps[loc]
            nearest = np.minimum(nearest, sampler.distance[loc])
            nearest[loc] = -np.inf
    return plans


def stop_queries(parent, targets, clean, matched, points, stages, observe):
    """Read only live child queries. Ties always go to the completed parent."""
    n = len(parent)
    if (parent.ndim != 3 or parent.shape[-1] != 2 or targets.shape != (n, 1)
            or clean.shape != (n, 3) or matched.shape != (n,) or points.shape[0] != n
            or not stages or stages[-1] > points.shape[1] or min(np.diff([0, *stages])) <= 0
            or not np.isfinite(parent).all() or not np.isfinite(targets).all()
            or (points < 0).any() or (np.diff(np.sort(points, axis=1)) == 0).any()):
        raise ValueError("invalid prefix plan")
    def margin(v, t):
        return np.minimum(t-v[..., 0].max(-1).astype(float), v[..., 1].min(-1).astype(float)-t)
    original = margin(parent, targets[:, 0])
    protect = clean[:, 0] & (original > 0)
    live = matched[:, None] & (clean[:, 1:] | ~protect[:, None])
    counts = np.zeros_like(live, dtype=int)
    scores = np.broadcast_to(original[:, None], clean.shape).copy()
    start = 0
    for end in stages:
        rows, arms = np.where(live)
        if not len(rows):
            break
        answer = observe(rows, arms, points[rows, start:end])
        if answer.shape != (len(rows), end-start, 2) or not np.isfinite(answer).all():
            raise ValueError("missing child observations")
        bound = margin(answer, targets[rows, 0])
        if start:
            bound = np.minimum(bound, scores[rows, arms+1])
        scores[rows, arms+1] = bound
        counts[rows, arms] = end
        live[rows, arms] = bound > original[rows]
        start = end
    return decide(scores, clean, matched, "screen_positive", 0.), counts


def replay(q, points, stages, archive):
    hidden = np.full_like(archive, np.nan)
    def observe(rows, arms, ix):
        key = rows[:, None], arms[:, None], ix
        values = archive[key]
        hidden[key] = values
        return values
    args = q["parent/adaptive"], q["targets"], q["clean"], q["matched"], points, stages
    action, counts = stop_queries(*args, observe)
    replayed = stop_queries(*args, lambda r, a, ix: hidden[r[:, None], a[:, None], ix])
    np.testing.assert_array_equal(action, replayed[0])
    np.testing.assert_array_equal(counts, replayed[1])
    np.testing.assert_array_equal(np.isfinite(hidden[..., 0]).sum(2), counts)
    return action, counts


def assess(z, actions, counts, cfg, parent_size):
    complete = z["converged"].all(1)
    rows, losses, costs, contrasts = {}, {}, {}, {}
    control = cfg["control"]
    for key in actions:
        stats, losses[key] = evaluate(z["status"], z["margin"], z["clean"], complete, actions[key])
        schedule = cfg["schedules"][key.split("/")[1]]
        count = counts[key]
        costs[key] = parent_size + count.sum(1)
        rounds = (count.max(1)[:, None] >= schedule).sum(1)
        stats.update(points=float(costs[key].mean()), child_rounds=float(rounds.mean()),
                     histogram=np.bincount(count.ravel(), minlength=max(schedule)+1).tolist(),
                     by_request=np.bincount(rounds, minlength=len(schedule)+1).tolist())
        rows[key] = stats
    for key in actions:
        if key == control:
            continue
        changes = np.flatnonzero(actions[key] != actions[control])
        stat = compare(rows, losses, key, control, z, cfg)
        diff = costs[key]-costs[control]
        stat["cost"] = noise_contrast(diff, z["noise"], np.ones_like(complete), **cfg["bootstrap"])
        stat.update(changed=changes.tolist(), saved=int(-diff.sum()), fewer=int((diff < 0).sum()),
                    exact_saving=bool(not len(changes) and stat["cost"]["interval"][1] < 0),
                    improvement=all(stat[x] for x in ("original_gate", "screen_ok", "unresolved_ok")))
        contrasts[key] = stat
    return dict(total=len(complete), complete=int(complete.sum()), methods=rows, comparisons=contrasts)


def run(out):
    start = perf_counter()
    config = out/"config.resolved.yaml"
    cfg = yaml.safe_load(config.read_text())
    root = Path(cfg["feedback"])
    inputs = {str(f): digest(f) for f in [config, Path(__file__), root/"transfer_freeze.json",
                                         root/"queries.json", root/"decisions.json", root/"lock.json",
                                         root/"metrics.json"]}
    locked = read(root/"lock.json")
    locked.update(read(root/"transfer_freeze.json")["digest"])
    def check(f, expected=None):
        inputs[str(f)] = digest(f)
        if inputs[str(f)] != (locked[str(f)] if expected is None else expected):
            raise ValueError(f"changed data {f}")
        return f
    fb = yaml.safe_load(check(root/"config.resolved.yaml").read_text())
    if cfg["seeds"] != fb["seeds"] or fb["decision"] != "screen_positive":
        raise ValueError("panel or rule changed")
    old = Path(fb["archive"])
    prior = dict(np.load(check(root/"prior.npz")))
    seed_ids = [str(seed) for seed in cfg["seeds"]]
    queries = {}
    for s in seed_ids:
        q = dict(np.load(check(root/f"{s}_queries.npz", read(root/"queries.json")[s])))
        plans = alternatives(q, prior, fb["queries"]["anchors"])
        saved = np.load(check(old/f"{s}_plans.npz"))
        size = q["plan/adaptive"].shape[1]
        np.testing.assert_array_equal(plans["next"][:, fb["queries"]["anchors"]:],
                                      saved["plan68"][:, size:size+fb["queries"]["children"]-fb["queries"]["anchors"]])
        np.savez_compressed(out/f"{s}_plans.npz", **plans)
        queries[s] = q
        print(s, "planned", flush=True)
    write(out/"plans.json", {s:digest(out/f"{s}_plans.npz") for s in seed_ids})
    for s, q in queries.items():
        plans = np.load(check(out/f"{s}_plans.npz", read(out/"plans.json")[s]))
        grid = np.load(check(old/f"{s}_grid.npz"))
        omega = grid["omega"]
        np.testing.assert_array_equal(grid["k"], q["k"])
        np.testing.assert_array_equal(q["parent/adaptive"],
                                      np.take_along_axis(omega[:, 0], q["plan/adaptive"][..., None], axis=1))
        actions, counts = {}, {}
        for plan in cfg["plans"]:
            for rule, stages in cfg["schedules"].items():
                if plan != "spread" and rule not in ("full", "split"):
                    continue
                key = plan+"/"+rule
                actions[key], counts[key] = replay(q, plans[plan], stages, omega[:, 1:])
                if stages[-1] == plans[plan].shape[1]:
                    np.testing.assert_array_equal(actions[key], actions[plan+"/full"])
        baseline = np.load(check(root/f"{s}_actions.npz", read(root/"decisions.json")[s]))
        np.testing.assert_array_equal(actions[cfg["control"]], baseline["adaptive/spread"])
        for name, data in [("actions", actions), ("counts", counts)]:
            np.savez_compressed(out/f"{s}_{name}.npz", **data)
        print(s, "decided", flush=True)
    write(out/"decisions.json", {f.name:digest(f) for s in seed_ids
                                 for f in (out/f"{s}_actions.npz", out/f"{s}_counts.npz")})
    metrics = {}
    for s, q in queries.items():
        decisions = read(out/"decisions.json")
        actions, counts = [dict(np.load(check(out/name, decisions[name]))) for name in
                           (f"{s}_actions.npz", f"{s}_counts.npz")]
        z = dict(np.load(check(old/f"{s}_reference.npz")))
        np.testing.assert_array_equal(z["clean"], q["clean"])
        np.testing.assert_array_equal(z["matched"], q["matched"])
        result = assess(z, actions, counts, cfg, q["plan/adaptive"].shape[1])
        original = read(root/"metrics.json")[s]["methods"]["adaptive/spread"]
        for k, val in original.items():
            np.testing.assert_allclose(result["methods"][cfg["control"]][k], val, rtol=0, atol=1e-12)
        metrics[s] = result
    write(out/"lock.json", inputs)
    write(out/"metrics.json", metrics)
    write(out/"results.json", {s:p["comparisons"][cfg["primary"]] for s,p in metrics.items()})
    with (out/"history.csv").open("x", newline="") as f:
        w = csv.writer(f)
        keys = ["points", "child_rounds", "regret", "retained", "screened", "repaired", "loss", "unresolved"]
        w.writerow(["seed", "method", *keys])
        for s, panel in metrics.items():
            for method, stats in panel["methods"].items():
                w.writerow([s, method, *[stats[k] for k in keys]])
    write(out/"run.meta.json", dict(seconds=perf_counter()-start, python=sys.executable, numpy=np.__version__,
                                    solver_calls=0))
    print("PASS", read(out/"results.json"), flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
