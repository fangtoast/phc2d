"""Freeze equal-budget B8 child probes beyond the parent's sampled inversion orbits."""
from copy import copy
from datetime import datetime, timezone
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from phc2d.replay.sparse_parent import parent_grid
from .band_sampling import BandSampler
from .child_locations import choose
from .online_parent import read, write
from .regret_sensitivity import envelope, summarize
from .single_edit import evaluate, measured
from .spectral_replay import digest, support_index


def proposals(sampler, sites, values, anchors):
    """Continue the historical sampler using only observed parent locations and values."""
    reps = sampler.reps
    lut = {k: j for j, k in enumerate(reps)}
    if (sites.ndim != 1 or values.shape != (len(sites), 2) or not np.isfinite(values).all()
            or len(set(sites)) != len(sites) or any(k not in lut for k in sites)
            or not np.array_equal(sites[:len(sampler.base)], reps[sampler.base])
            or not set(anchors) <= set(sites) or len(set(anchors)) != len(anchors)):
        raise ValueError("invalid parent observations or anchors")
    used = [lut[k] for k in sites]
    count = len(anchors)
    if not 0 < count <= sampler.cfg["batch"] or len(used)+sampler.cfg["batch"] > len(reps):
        raise ValueError("insufficient orbits")
    mean = copy(sampler)
    mean.cfg = dict(sampler.cfg, beta=0.)
    result = {}
    for name, rule in (("mean", mean), ("ucb", sampler)):
        score = rule._scores(used, values)
        if not np.isfinite(score).all():
            raise ValueError("nonfinite posterior")
        result[name] = reps[rule._batch(score, used)[:count]]
    distance = sampler.distance[[lut[k] for k in anchors]].min(0)
    distance[used] = -np.inf
    far = []
    for _ in range(count):
        pos = int(distance.argmax())
        far.append(pos)
        distance = np.minimum(distance, sampler.distance[pos])
        distance[pos] = -np.inf
    result["far"] = reps[far]
    for ids in result.values():
        if len(set(ids)) != count or set(ids) & set(sites):
            raise ValueError("invalid additional probes")
    return result


def scores(parent, target, enabled, observations):
    """Read only packed enabled edits, returning a signed margin for every legal action."""
    i, a = np.where(enabled)
    if (parent.ndim != 3 or target.shape != (len(parent),) or enabled.shape != (len(parent), 2)
            or observations.ndim != 3 or len(observations) != len(i) or parent.shape[-1] != 2
            or observations.shape[-1] != 2 or enabled.dtype.kind != "b"
            or not all(np.isfinite(x).all() for x in (parent, target, observations))):
        raise ValueError("invalid measurement shapes or frequencies")

    def margin(y, t):
        return np.minimum(t-y[..., 0].max(1).astype(float), y[..., 1].min(1).astype(float)-t)

    s = np.full((len(parent), 3), -np.inf)
    s[:, 0] = margin(parent, target)
    s[i, a+1] = margin(observations, target[i])
    return s


def run(out):
    start = perf_counter()
    locked = {}

    def check(path, expected=None):
        h = digest(path)
        if expected is not None and h != expected:
            raise ValueError(f"changed input {path}")
        locked[str(path)] = h
        return path

    cfg = yaml.safe_load(check(out/"config.resolved.yaml").read_bytes())
    for name in ("outside_parent", "band_sampling", "child_locations", "child_measurements",
                 "single_edit", "regret_sensitivity", "generated_spectra"):
        check(Path(__file__).with_name(name+".py"))
    prior = Path(cfg["prior"])
    partition = read(check(prior, cfg["prior_sha"]))
    dev = prior.parent/"config.resolved.yaml"
    spec = yaml.safe_load(check(dev, partition["hashes"][str(dev)]).read_bytes())
    params = yaml.safe_load(check(Path(cfg["parameters"]), cfg["parameter_sha"]).read_bytes())
    archive = read(check(Path(cfg["archive"]), cfg["archive_sha"]))

    def source(seed, label):
        path, = [k for k in archive if k.endswith(f"/{seed}_{label}.npz")]
        return check(Path(path), archive[path])

    with np.load(check(Path(spec["training"]), partition["hashes"][spec["training"]])) as z:
        keep = np.array(partition["keep"])
        if keep.min() < 0 or keep.max() >= int(z["h"]) or len(set(keep)) != len(keep):
            raise ValueError("training split changed")
        train = keep[z["band"][keep] == spec["band"]-1]
        if len(train) != 57 or spec["band"] != 8:
            raise ValueError("unexpected prior")
        k, past = z["k"], z["omega"][train, 0]
    support = support_index(k, parent_grid(**spec["support"]))
    sampler = BandSampler(k, support, past, params["acquisition"])
    q = cfg["queries"]
    if q["children"] != 2*q["anchors"]:
        raise ValueError("expected equal anchor and probe budgets")
    keys = ["dev", *map(str, cfg["seeds"])]
    freeze = {}
    for key in keys:
        if key == "dev":
            with np.load(check(Path(cfg["development"]), cfg["dev_sha"])) as z:
                plan, y, ids = z["plan"], z["parent"], z["ids"]
                np.testing.assert_array_equal(ids, partition["eligible"])
                np.testing.assert_array_equal(k[plan], z["k"])
                targets = np.broadcast_to(z["targets"], (len(ids), len(z["targets"])))
                enabled = np.ones((len(ids), 2), bool)
                baseline = z["points/siamese/spread"][0, :, 0]
        else:
            with np.load(source(key, "decisions")) as z, np.load(source(key, "gate")) as gate:
                for field in ("matched", "noise", "clean", "plan", "points", "parent", "targets"):
                    np.testing.assert_array_equal(z[field], gate[field])
                plan, y, baseline, targets = z["plan"], z["parent"], z["points"], z["targets"]
                ids = np.arange(len(plan))
                _, count = measured(y, targets, z["clean"], z["matched"], gate["skip"],
                                    [1, 2], lambda i, j: np.zeros((len(i), q["children"], 2)))
                enabled = count > 0
        dummy = np.zeros((1, len(ids), 2, *y.shape[1:]))
        loc = choose(y, k[plan], dummy, "spread", q)[0, :, 0]
        np.testing.assert_array_equal(np.take_along_axis(plan, loc, axis=1), baseline)
        sites = {name:baseline.copy() for name in ("spread", "mean", "ucb", "far")}
        h = q["anchors"]
        for i in np.flatnonzero(enabled.any(1)):
            for name, extra in proposals(sampler, plan[i], y[i], baseline[i, :h]).items():
                sites[name][i, h:] = extra
        f = out/(key+"_plan.npz")
        with f.open("xb") as stream:
            np.savez_compressed(stream, k=k, ids=ids, plan=plan, parent=y, targets=targets,
                                enabled=enabled, **sites)
        freeze[f.name] = digest(f)
        print("planned", key, int(enabled.sum()), flush=True)
    write(out/"freeze.json", dict(utc=datetime.now(timezone.utc).isoformat(), files=freeze,
                                  inputs=locked.copy(), train=train.tolist()))
    acquired = perf_counter()-start
    outputs = {}
    # Save every sparse action before reading any reference margins or convergence labels.
    for key in keys:
        name = key+"_plan.npz"
        x = dict(np.load(check(out/name, freeze[name])))
        if key == "dev":
            path = Path(spec["development"])/"aligned_64.npz"
            src = check(path, partition["hashes"][str(path)])
        else:
            src = source(key, "grid")
        with np.load(src) as z:
            np.testing.assert_array_equal(z["k"].astype(k.dtype), k)
            omega = z["omega"][x["ids"]]
        ii = np.arange(len(omega))
        np.testing.assert_array_equal(x["parent"], omega[ii[:, None], 0, x["plan"]])
        i, a = np.where(x["enabled"])
        log = {}
        for rule in ("spread", "mean", "ucb", "far"):
            obs = omega[i[:, None], a[:, None]+1, x[rule][i]]
            mat = np.stack([scores(x["parent"], t, x["enabled"], obs) for t in x["targets"].T], axis=1)
            log["obs/"+rule] = obs
            log["action/"+rule] = mat.argmax(2)
            log["order/"+rule] = mat[:, :, 1:].argmax(2)+1
        if key != "dev":
            with np.load(source(key, "actions")) as r, np.load(source(key, "decisions")) as d:
                np.testing.assert_array_equal(x["enabled"], r["counts/skip_full"] > 0)
                np.testing.assert_array_equal(log["obs/spread"], d["values"][i, a])
                np.testing.assert_array_equal(log["action/spread"][:, 0], r["action/skip_full"])
        f = out/(key+"_actions.npz")
        with f.open("xb") as stream:
            np.savez_compressed(stream, **log)
        outputs[f.name] = digest(f)
    write(out/"actions.json", outputs)
    analysis(out, cfg, spec, source, check, keys, locked, freeze, outputs, acquired, start)


def analysis(out, cfg, spec, source, check, keys, locked, freeze, outputs, acquired, start):
    results = {}
    primary, control = cfg["primary"], cfg["control"]
    for key in keys:
        plan, trace = [dict(np.load(check(out/f, h[f]))) for f, h in
                       [(key+"_plan.npz", freeze), (key+"_actions.npz", outputs)]]
        acts = {k[7:]:v.flatten() for k, v in trace.items() if k.startswith("action/")}
        count = plan["targets"].shape[1]
        active = np.repeat(plan["enabled"].all(1), count)
        if key == "dev":
            ids = plan["ids"]
            with np.load(Path(spec["development"])/"aligned_64.npz") as z:
                np.testing.assert_array_equal(ids, np.flatnonzero((z["split"] == "train") & z["converged"].all(1)))
                lo, hi = np.moveaxis(z["edges"][ids], -1, 0)
                t = plan["targets"][:, :, None]
                m = np.minimum(t-lo[:, None], hi[:, None]-t).reshape(-1, 3)
                e = np.repeat(z["error"][ids], count, axis=0)
                ref = dict(margin=m, error=e, noise=np.repeat(ids, count))
            ok = np.ones(len(m), bool)
            result = dict(n=len(m), complete=len(m), methods={}, comparisons={})
            for name, a in acts.items():
                loss = m.max(1)-m[np.arange(len(m)), a]
                result["methods"][name] = dict(regret=float(loss.mean()))
                if name != primary:
                    args = envelope(m, e, acts, {primary:1, name:-1})
                    result["comparisons"][name] = summarize(*args, ref["noise"], ok, cfg["bootstrap"])
            accept = True
        else:
            with np.load(source(key, "grid")) as z, np.load(source(key, "decisions")) as x:
                ref = {k:z[k] for k in ("status", "margin", "error", "converged", "noise", "matched")}
                for k in ("noise", "matched"):
                    np.testing.assert_array_equal(ref[k], x[k])
                cost = cfg["queries"]["parent"]+cfg["queries"]["children"]*plan["enabled"].sum(1)
                result = evaluate(ref, x["clean"], acts, {k:cost for k in acts}, cfg)
                ref["clean"] = x["clean"]
            ok = ref["converged"].all(1)
            m, e = ref["margin"], ref["error"]
            p, c = (result["methods"][k] for k in (primary, control))
            accept = (p["retained"] >= c["retained"] and p["clean_hits"] >= c["clean_hits"]
                      and len(p["repaired"]) >= len(c["repaired"]) and p["unresolved"] <= c["unresolved"])
        result["passed"] = bool(accept and result["comparisons"][control]["upper"]["interval"][1] < 0)
        paired = ok & active
        clear = paired & (abs(m[:, 1]-m[:, 2]) > e[:, 1:].sum(1))
        result["pairs"] = int(paired.sum())
        result["separated"] = int(clear.sum())
        result["observations"] = int(plan["enabled"].sum())*cfg["queries"]["children"]
        for name, a in acts.items():
            preferred = trace["order/"+name].flatten()
            wrong = m[np.arange(len(m)), preferred] < m[:, 1:].max(1)
            result["methods"][name].update(
                wrong=int((wrong & paired).sum()), wrong_clear=int((wrong & clear).sum()),
                changes=np.flatnonzero(a != acts[control]).tolist())
        f = out/(key+"_reference.npz")
        with f.open("xb") as stream:
            np.savez_compressed(stream, **ref)
        check(f)
        results[key] = result
        print(key, result["passed"], result["pairs"], result["methods"][primary], flush=True)
    if any(digest(Path(k)) != v for k, v in locked.items()):
        raise ValueError("an input changed during analysis")
    write(out/"metrics.json", results)
    write(out/"results.json", dict(passed=all(v["passed"] for v in results.values()),
                                    inputs=locked, solver_calls=0, planning_seconds=acquired,
                                    elapsed=perf_counter()-start, metrics=digest(out/"metrics.json"),
                                    freeze=digest(out/"freeze.json"), actions=digest(out/"actions.json")))


if __name__ == "__main__":
    run(Path(sys.argv[1]))