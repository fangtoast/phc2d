"""Lock sparse actions on generated native targets. Keep partial margins distinct from truth."""
from __future__ import annotations

from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np
import yaml

from .child_measurements import margins
from .child_transfer import decide
from .online_parent import read, write
from .spectral_replay import digest


def partial_decisions(plan, measured):
    """Order actions at the requested frequency without access to reference labels."""
    n = len(plan["target"])
    if measured.shape != (n, 2, plan["points/spread"].shape[1], 2) or not np.isfinite(measured).all():
        raise ValueError("missing observations")
    values = decide(plan,{"spread":measured},["spread"])
    chosen = {}
    ix = np.arange(n)
    for name,actions in values.items():
        if name.startswith("values/"):
            continue
        action = actions[ix,plan["target"]].copy()
        action[~plan["matched"]] = 0
        chosen[name] = action
    target = plan["targets"][plan["target"]]
    parent = margins(plan["parent"],plan["targets"])[ix,plan["target"]]
    upper = margins(measured,plan["targets"])[ix,:,plan["target"]]
    data = dict(scores=np.column_stack([parent,upper]),targets=target,observed=measured)
    return chosen,data


def recover(out, band, plan, roster, locked):
    """Map each stored spectrum to its actual geometry, position and band pair."""
    values = []
    for i,ids in zip(plan["ids"],plan["points/spread"],strict=True):
        row = roster[i]
        if not row["matched"]:
            idx = len(values)
            cols = [list(plan["plan"][idx]).index(k) for k in ids]
            parent = plan["parent"][idx,cols]
            values.append([parent,parent])
            continue
        pair = []
        for h in row["sha256"][1:]:
            path = out/f"{h}.npz"
            if digest(path)!=locked[h]:
                raise ValueError("measurement file changed")
            with np.load(path) as raw:
                loc = raw["ids"].tolist()
                if h!=str(raw["mask"]) or len(loc)!=len(set(loc)):
                    raise ValueError("ambiguous coordinate or geometry")
                pairs = raw["bands"][[loc.index(k) for k in ids],band-1:band+1]
                pair.append(pairs)
        values.append(pair)
    return np.asarray(values,dtype=np.float32)


def summarize(plan, data, actions, ref, cfg):
    lo,hi = ref["edges"].T
    tick = cfg["solver"]["tolerance"]
    truth = np.minimum(data["targets"]-lo,hi-data["targets"])
    status = np.where(ref["converged"]&(abs(truth)>ref["error"]),np.where(truth>0,"hit","miss"),"unresolved")
    valid = plan["matched"]
    scores = data["scores"]
    choices = actions[cfg["primary"]["candidate"]]
    control = actions[cfg["primary"]["control"]]
    idx = np.arange(len(status))
    child = scores[:,1:]
    positive = (child.max(1)>0)&valid
    order = np.sign(child[:,0]-child[:,1])
    parent_hit = status=="hit"
    parent_miss = status=="miss"
    def ids(mask):
        return plan["ids"][mask].tolist()
    result = dict(requests=len(status),matched=int(valid.sum()),parents=dict(Counter(status.tolist())),
                  positive_edits=int((child[valid]>0).sum()),near_zero_edits=int((abs(child[valid])<=tick).sum()),
                  either_positive=ids(positive),positive_on_miss=ids(positive&parent_miss),
                  hit_edited=ids(parent_hit&(choices!=0)),changes=ids(choices!=control),
                  ordering=[int((order[valid]==v).sum()) for v in (1,-1,0)],methods={})
    for key, a in actions.items():
        name = key.rsplit("/",1)[0]+"/spread"
        result["methods"][key] = dict(counts=np.bincount(a,minlength=3).tolist(),
            differs=int((choices!=a).sum()),keep_flip=int(((a==0)!=(choices==0)).sum()),
            edit_flip=int(((a>0)&(choices>0)&(a!=choices)).sum()))
        if key.endswith("/adaptive52"):
            result["methods"][key]["reranked"]=int((a!=actions[name]).sum())
    table = []
    for i in idx:
        table.append([int(plan["ids"][i]), int(plan["noise"][i]), data["targets"][i],bool(valid[i]),
                      status[i],truth[i],*scores[i],choices[i],control[i]])
    return result,table


def run(out):
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    for name,sha in read(out/"plans.json").items():
        if digest(out/name)!=sha:
            raise ValueError("input lock changed")
    roster = read(out/"roster.json")
    locked = read(out/"measurements.json")
    if set(locked)!=set(read(out/"jobs.json")):
        raise ValueError("incomplete jobs")
    for b in cfg["targets"]:
        plan = dict(np.load(out/f"B{b}_plan.npz"))
        observed = recover(out,b,plan,roster,locked)
        actions,data = partial_decisions(plan,observed)
        np.savez_compressed(out/f"B{b}_actions.npz",**actions)
        np.savez_compressed(out/f"B{b}_observations.npz",**data)
    files = [out/"plans.json",out/"measurements.json",out/"jobs.json",out/"calibration.json"]
    files += [out/f"B{b}_{name}.npz" for b in cfg["targets"] for name in ("actions","observations")]
    write(out/"decisions.json",{f.name:digest(f) for f in files})
    write(out/"evaluation_lock.json",{str(f):digest(f) for f in (Path(__file__),out/"decisions.json",
          Path(__file__).with_name("child_transfer.py"),Path(__file__).with_name("child_measurements.py"))})
    metrics, rows = {}, []
    for b in cfg["targets"]:
        arrays = [dict(np.load(out/f"B{b}_{k}.npz")) for k in ("plan","observations","actions","parent")]
        result,table = summarize(*arrays,cfg)
        metrics[b]=result
        rows.extend([[b,*line] for line in table])
        print(b,{k:v for k,v in result.items() if k!="methods"},flush=True)
    with (out/"history.csv").open("x",newline="") as f:
        w = csv.writer(f)
        w.writerow(["band","row","offset","target","matched","original_status","original_margin",
                    "parent52","thin8","broad8","direct","cpu_control"])
        w.writerows(rows)
    write(out/"metrics.json",metrics)
    write(out/"results.json",dict(stage="sparse_only",dense_child_endpoints=0,
                                   paired_regret=None,confirmed_repairs=None,
                                   decision_lock=digest(out/"decisions.json")))


if __name__=="__main__":
    run(Path(sys.argv[1]))
