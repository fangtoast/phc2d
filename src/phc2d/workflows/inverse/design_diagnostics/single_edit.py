"""Replay selected single-edit policies before reading dense B8 endpoints."""
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .generated_spectra import noise_contrast
from .online_parent import read, write
from .parent_skip import gate
from .regret_sensitivity import envelope, summarize
from .spectral_replay import digest


def measured(parent, targets, clean, matched, skip, arms, fetch):
    """Choose using the parent and only the permitted child measurements."""
    n = len(parent)
    if (parent.shape != (n, 52, 2) or targets.shape != (n, 1) or clean.shape != (n, 3)
            or matched.shape != (n,) or skip.shape != (n,) or not np.isfinite(parent).all()
            or not np.isfinite(targets).all() or not arms or not set(arms) <= {1, 2}):
        raise ValueError("invalid measurement plan")
    t = targets[:, 0]
    original = np.minimum(t-parent[:, :, 0].max(1).astype(float), parent[:, :, 1].min(1).astype(float)-t)
    protected = clean[:, 0] & (original > 0)
    enabled = (matched & ~skip)[:, None] & (clean[:, 1:] | ~protected[:, None])
    enabled &= np.isin([1, 2], arms)
    scores = np.full((n, 3), -np.inf)
    scores[:, 0] = original
    i, j = np.where(enabled)
    if len(i):
        y = fetch(i, j)
        if y.shape != (len(i), 8, 2) or not np.isfinite(y).all():
            raise ValueError("missing child measurements")
        scores[i, j+1] = np.minimum(t[i]-y[:, :, 0].max(1).astype(float),
                                    y[:, :, 1].min(1).astype(float)-t[i])
    return scores.argmax(1), 8*enabled.astype(int)


def choices(data, masks):
    x = {k:data[k] for k in ("plan", "points", "parent", "targets", "matched")}
    computed = gate(masks, **x)
    np.testing.assert_array_equal(computed["skip"], data["skip"])
    matched = data["matched"]
    actions, costs = {}, {}
    for j, key in enumerate(["keep", "always_thin", "always_broad"]):
        actions[key] = j*matched.astype(int)
        costs[key] = np.zeros(len(matched), int)
    for prefix in ("", "skip_"):
        skip = data["skip"] if prefix else np.zeros_like(matched)
        for name, arms in (("thin", [1]), ("broad", [2]), ("both", [1, 2])):
            key = prefix + name
            action, count = measured(data["parent"], data["targets"], data["clean"], matched,
                                     skip, arms, lambda i,j: data["values"][i,j])
            if name=="both":
                np.testing.assert_array_equal(action, data["action/"+prefix+"full"])
                np.testing.assert_array_equal(count, data["counts/"+prefix+"full"])
            actions[key] = action
            costs[key] = 52+count.sum(1)
    return actions, costs


def evaluate(ref, clean, actions, costs, cfg):
    m, e, st, noise = (ref[k] for k in ("margin","error","status","noise"))
    ok = ref["converged"].all(1)
    row = np.arange(len(st))
    original = st[:, 0]
    primary = cfg["primary"]
    result = dict(n=len(st), complete=int(ok.sum()), matched=int(ref["matched"].sum()),
                  original_hits=int((original=="hit").sum()), original_misses=int((original=="miss").sum()),
                  methods={}, comparisons={})
    for key,a in actions.items():
        if (a[~ref["matched"]]!=0).any():
            raise ValueError("edited unmatched parent")
        chosen = st[row, a]
        hit = chosen=="hit"
        result["methods"][key] = dict(
            points=int(costs[key].sum()), actions=np.bincount(a, minlength=3).tolist(),
            changed=int((a!=actions[primary]).sum()), hits=int(hit.sum()),
            clean_hits=int((hit & clean[row,a]).sum()), unresolved=int((chosen=="unresolved").sum()),
            retained=int((hit & (original=="hit")).sum()),
            lost=np.flatnonzero(~hit & (original=="hit")).tolist(),
            repaired=np.flatnonzero(hit & (original=="miss")).tolist(),
            regret=float((m.max(1)-m[row, a])[ok].mean()))
        if key==primary:
            continue
        delta, radius, active = envelope(m,e,actions,{primary:1,key:-1})
        contrast = summarize(delta,radius,active,noise,ok,cfg["bootstrap"])
        contrast["cost"] = noise_contrast(costs[primary]-costs[key],noise,
                                          np.ones(len(m),bool),**cfg["bootstrap"])
        contrast["retained_changes"] = np.flatnonzero((original=="hit") &
            (hit != (st[row,actions[primary]]=="hit"))).tolist()
        contrast["supported"] = contrast["upper"]["interval"][1] < 0
        result["comparisons"][key] = contrast
    return result


def run(out):
    start = perf_counter()
    locked = {}
    def check(file, expected=None):
        h = digest(file)
        if expected is not None and h!=expected:
            raise ValueError(f"changed {file}")
        locked[file.as_posix()] = h
        return file

    cfg = yaml.safe_load(check(out/"config.resolved.yaml").read_bytes())
    source, prior = Path(cfg["source"]), Path(cfg["gate"])
    hashes = {k:read(check(prior/k,h)) for k,h in cfg["locks"].items()}
    inputs = hashes["inputs.json"]
    for name in ("single_edit", "parent_skip", "regret_sensitivity", "generated_spectra"):
        f = Path(__file__).with_name(name+".py")
        check(f,inputs.get(f.as_posix()))
    panels, logs = {}, {}
    for seed in cfg["seeds"]:
        d = source/f"{seed}_decisions.npz"
        masks = source/f"{seed}_masks.npy"
        data = dict(np.load(check(d,inputs[d.as_posix()])))
        for tag,table in (("gate","plans"), ("actions","actions")):
            f = prior/f"{seed}_{tag}.npz"
            with np.load(check(f,hashes[table+".json"][f.name])) as saved:
                for k in ("skip","action/full","counts/full","action/skip_full","counts/skip_full",
                          "plan","points","parent","targets","noise","matched","clean"):
                    if k in saved:
                        if k in data:
                            np.testing.assert_array_equal(saved[k],data[k])
                        data[k] = saved[k]
        np.testing.assert_array_equal(data["original"],data["action/full"])
        np.testing.assert_array_equal(np.sort(data["noise"]),np.repeat(np.arange(64),4))
        actions,costs = choices(data,np.load(check(masks,inputs[masks.as_posix()])))
        trace = out/f"{seed}_choices.npz"
        with trace.open("xb") as f:
            np.savez_compressed(f,**actions,**{"cost/"+k:v for k,v in costs.items()})
        logs[trace.name] = digest(trace)
        panels[seed] = data,actions,costs
    write(out/"decisions.json",logs)
    metrics = {}
    for seed,(data,actions,costs) in panels.items():
        f = Path(cfg["reference"][seed])
        with np.load(check(f,inputs[f.as_posix()])) as z:
            ref = {k:z[k] for k in ("margin","error","converged","status","matched","noise","edges")}
            for k in ("matched","noise"):
                np.testing.assert_array_equal(ref[k],data[k])
            y = z["omega"]
            i = np.arange(len(y))
            np.testing.assert_array_equal(data["parent"], y[i[:,None],0,data["plan"]])
            np.testing.assert_array_equal(data["values"], y[i[:,None,None],np.array([1,2])[:,None],
                                                            data["points"][:,None,:]])
        t = data["targets"]
        np.testing.assert_allclose(ref["margin"],np.minimum(t-ref["edges"][...,0],ref["edges"][...,1]-t),
                                   rtol=0,atol=1e-12)
        metrics[seed] = evaluate(ref,data["clean"],actions,costs,cfg)
        print(seed,metrics[seed]["comparisons"][cfg["control"]])
    for file,h in list(locked.items()):
        check(Path(file),h)
    write(out/"lock.json",locked)
    write(out/"metrics.json",metrics)
    write(out/"results.json",dict(scope=cfg["scope"],metrics=digest(out/"metrics.json"),
                                   decisions=digest(out/"decisions.json"),inputs=digest(out/"lock.json"),
                                   seconds=perf_counter()-start,solver_calls=0))


if __name__=="__main__":
    run(Path(sys.argv[1]))
