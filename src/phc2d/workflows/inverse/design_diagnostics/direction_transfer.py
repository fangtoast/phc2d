"""Transfer frozen two-site / two-direction rules to the opened 102 cohort."""
from hashlib import sha256
from pathlib import Path
import csv
import sys

import numpy as np
import yaml

from phc2d.inverse.local_edits import matched_boundaries
from .direction_scores import alternatives, margins, paired
from .edit_direction import digest, measure, verify
from .online_parent import read, write


def make_cells(cells, add, size):
    """Preserve neck matching. A missing reverse pair keeps the original actions."""
    if cells.shape != (3, 64, 64) or not np.isin(cells, [0, 1]).all():
        raise ValueError("invalid family")
    orig = matched_boundaries(cells[0], size, add=add, require_neck=True)
    if not orig or not np.array_equal([v[0] for v in orig], cells[1:]):
        raise ValueError("original edits changed")
    rev = matched_boundaries(cells[0], size, add=not add, require_neck=True)
    if not rev:
        return None
    result = np.concatenate([cells, [v[0] for v in rev]])
    delta = result[1:].astype(int)-cells[0]
    if (len(np.unique(result, axis=0)) != 5 or (np.abs(delta).sum((1,2)) != size).any()
            or (delta.sum((1,2)) != np.array([1,1,-1,-1])*(size if add else -size)).any()):
        raise ValueError("changed dose")
    return result


def design(out, cfg):
    locks = dict(cfg["locks"])
    for f in (out/"config.resolved.yaml", Path(__file__), Path(__file__).with_name("online_parent.py"),
              Path("src/phc2d/replay/generated_masks.py"), Path("src/phc2d/solvers/full_cell.py"),
              Path(__file__).with_name("screen_decisions.py"), Path("src/phc2d/inverse/morphology.py")):
        locks[str(f.resolve().relative_to(Path.cwd()))] = digest(f)
    verify(locks)
    root, plans = Path(cfg["source"]), Path(cfg["plans"])
    roster = read(root/"roster.json")
    old = np.load(root/"choices.npy").reshape(32, 3, 64, 64)
    grid = dict(np.load(root/"aligned.npz"))
    q = dict(np.load(plans/"102_B8_plans.npz"))
    idx = np.arange(32)
    np.testing.assert_array_equal(q["ids"], idx)
    np.testing.assert_array_equal(q["targets"], [.76,.80])
    both = q["points/original/siamese/spread"][0]
    points = both[:,0]
    np.testing.assert_array_equal(points, both[:,1])
    np.testing.assert_array_equal(q["parent"], grid["omega"][idx[:,None], 0, q["plan"]])
    np.testing.assert_array_equal(grid["k"][q["plan"]].astype(q["k"].dtype), q["k"])
    ids, cells = [], []
    for i,(masks,r) in enumerate(zip(old,roster,strict=True)):
        if ([sha256(x.tobytes()).hexdigest() for x in masks] != r["sha256"]
                or len(set(points[i])) != 8 or len(set(q["plan"][i])) != 52
                or not set(points[i]) <= set(q["plan"][i])):
            raise ValueError("unverified parent, edits or plan")
        result = make_cells(masks, r["add"], r["pixels"])
        if result is not None:
            cells.append(result)
            ids.append(i)
    if sorted(set(idx)-set(ids)) != cfg["unmatched"] or len(ids) != 29:
        raise ValueError("availability changed")
    original = grid["omega"][idx[:, None], 1:, points].transpose(0, 2, 1, 3)
    # Acquire only the missing direction. Keep the full baseline in a separate table.
    parent = q["parent"]
    ys = np.stack([np.max(parent[:,:,0],1),np.min(parent[:,:,1],1)],axis=1)
    anchors = grid["omega"][idx[:, None], 0, points].astype(float)
    np.testing.assert_array_equal(ys, np.stack([anchors[:,:,0].max(1),anchors[:,:,1].min(1)],axis=1))
    with (out/"design.npz").open("xb") as f:
        np.savez_compressed(f, ids=ids, cells=cells, original=original[ids], k=grid["k"][points[ids]],
                            controls=np.arange(6))
    with (out/"baseline.npz").open("xb") as f:
        np.savez_compressed(f, masks=old, parent=parent, plan=q["plan"], points=points, anchors=anchors,
                            original=original, add=[r["add"] for r in roster], sizes=[r["pixels"] for r in roster],
                            targets=np.tile(q["targets"], (32,1)), edges=grid["edges"], error=grid["error"],
                            valid=grid["converged"].all(1))
    for path in (out/"design.npz",out/"baseline.npz"):
        locks[str(path)] = digest(path)
    write(out/"lock.json", locks)
    print("PASS locked",len(ids),"matched families. Retained original options on",cfg["unmatched"])


def combine(base, ids, reverse):
    """Score only available actions and bill no unavailable child observations."""
    n = len(base["parent"])
    ids = np.asarray(ids)
    if (ids.ndim != 1 or not len(ids) or np.any(np.diff(ids)<=0) or ids[0]<0 or ids[-1]>=n
            or reverse.shape != (len(ids),2,8,2)):
        raise ValueError("invalid availability")
    t = base["targets"]
    def ends(y):
        return np.stack([y[...,0].max(-1), y[...,1].min(-1)], axis=-1).astype(float)
    original = margins(np.concatenate([ends(base["parent"])[:,None], ends(base["original"])],axis=1), t)
    obs = np.concatenate([base["original"][ids], reverse],axis=1)
    scores, options, cost, sign = alternatives(base["parent"][ids], obs, t[ids],base["add"][ids])
    np.testing.assert_array_equal(scores[:,:,:3],original[ids])
    actions, values, costs = {}, {}, {}
    for name, chosen in options.items():
        full = original.argmax(2)
        value = original.max(2)
        full[ids] = chosen
        value[ids] = np.take_along_axis(scores,chosen[...,None],axis=2)[...,0]
        values[name], actions[name] = value, full
        costs[name] = dict(separate=2*(cost[name]["per_request"]*len(ids)+68*(n-len(ids))),
                           shared=cost[name]["two_target_points"]+68*(n-len(ids)))
    return actions, values, costs, sign, scores


def analyze(out, cfg):
    from .screen_decisions import geometry

    verify(read(out/"lock.json"))
    started = read(out/"started.json")
    x = dict(np.load(out/"design.npz"))
    b = dict(np.load(out/"baseline.npz"))
    ids = x["ids"]
    meta = read(out/"run.meta.json")
    order = [[i,2] for i in range(6)]+[[i,a] for i in range(len(ids)) for a in (3,4)]
    if (started["lock"] != digest(out/"lock.json") or started["tasks"] != order
            or len(meta["records"]) != 64 or meta["points"] != 512):
        raise ValueError("incomplete measurements")
    reverse = np.full((len(ids),2,8,2), np.nan, np.float32)
    controls = []
    for (i,a), entry in zip(order, meta["costs"], strict=True):
        path = out/f"{i}_{a}.npz"
        if digest(path) != meta["records"][path.name] or (i,a) != (entry["index"],entry["arm"]):
            raise ValueError("changed measurement")
        with np.load(path) as z:
            np.testing.assert_array_equal(z["k"],x["k"][i])
            np.testing.assert_array_equal(z["mask"],x["cells"][i,a])
            y = z["bands"][:,7:9]
            if a == 2:
                controls.append(float(np.abs(y-x["original"][i,1]).max()))
            else:
                reverse[i,a-3] = y
    if max(controls) > cfg["solver"]["max_difference"]:
        raise ValueError("control mismatch")
    action, value, cost, sign, score = combine(b, ids, reverse)
    with np.load(Path(cfg["plans"])/"102_B8_actions.npz") as z:
        np.testing.assert_array_equal(action["original"], z["direct/original/siamese/spread"][0])
    flags = dict(opening=1, min_pixels=4, max_removed=.01)
    _, old = geometry(b["masks"], flags)
    _, new = geometry(x["cells"][:,3:], flags)
    valid = b["valid"]
    np.testing.assert_array_equal(np.flatnonzero(~valid),[19])
    if not np.isfinite(reverse).all():
        raise ValueError("missing reverse measurements")
    clean = np.zeros((32,5), bool)
    clean[:,:3], clean[ids,3:] = old, new
    dense = margins(b["edges"], b["targets"])
    ref = np.take_along_axis(dense,action["original"][...,None],2)[...,0]
    radius = b["error"][:,None,:]
    misses = (dense < -radius).all(2) & valid[:,None]
    candidates = []
    for i,j,k in np.argwhere((score[:,:,3:]>0) & misses[ids,:,None]):
        candidates.append([int(ids[i]),float(b["targets"][ids[i],j]),int(k+3),bool(new[i,k])])
    rng = np.random.default_rng(cfg["bootstrap"]["seed"])
    draws = cfg["bootstrap"]["draws"]
    sam = rng.integers(0,32,size=(draws,32))
    matched = rng.integers(0,len(ids),size=(draws,len(ids)))
    obs = np.concatenate([x["original"],reverse],axis=1)
    signed = (obs-b["anchors"][ids,None])*np.where(b["add"][ids],1,-1)[:,None,None,None]
    signed[:,2:] *= -1
    metrics = dict(n=32, matched=29, controls=controls, sign_violations=int((signed>0).sum()),
                   tested=signed.size, max_signed=float(signed.max()), candidates=candidates,
                   dense_original_n=int(valid.sum()), dense_original_regret=float((dense.max(2)-ref)[valid].mean()),
                   methods={})
    for name, a in action.items():
        d = value[name]-value["original"]
        positive = value[name]>0
        passed = clean[np.arange(32)[:,None],a]
        metrics["methods"][name] = dict(contrast=paired(d,sam), available=paired(d[ids],matched),
                                        cost=cost[name], positive=int(positive.sum()),
                                        screened=int((positive & passed).sum()),
                                        differ_full=int((a[ids]!=action["all_four"][ids]).sum()))
    metrics["primary_pass"] = metrics["methods"]["broad"]["contrast"]["interval"][0]>0
    metrics["directed_matches"] = metrics["methods"]["directed"]["differ_full"]==0
    metrics["shared_minus_broad"] = paired(value["shared"]-value["broad"],sam)
    rows = []
    for i,j in np.ndindex(32,2):
        rows.append(dict(family=i,target=float(b["targets"][i,j]),matched=int(i in ids),
                         original_complete=int(valid[i]),original_add=int(b["add"][i]),size=int(b["sizes"][i]),
                         **{k:int(a[i,j]) for k,a in action.items()},
                         **{"margin_"+k:float(v[i,j]) for k,v in value.items()}))
    with (out/"history.csv").open("x",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with (out/"transfer.npz").open("xb") as f:
        np.savez_compressed(f,ids=ids,reverse=reverse,new_masks=x["cells"][:,3:],clean=clean,**b)
    write(out/"metrics.json",metrics)
    names = ("run.meta.json","metrics.json","history.csv","transfer.npz","lock.json","started.json")
    write(out/"results.json", dict(experiment_id=cfg["experiment_id"], hashes={k:digest(out/k) for k in names},
                                   sparse=metrics, physical_validation_new_edits=None))
    print("PASS 64 requests, 29 complete pairs of directions, 3 original-only families")


def main(out, phase):
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_bytes())
    if phase == "design":
        design(out, cfg)
    elif phase == "measure":
        measure(out, cfg)
    elif phase == "analyze":
        analyze(out, cfg)
    else:
        raise ValueError("unknown phase")


if __name__ == "__main__":
    main(Path(sys.argv[1]),sys.argv[2])
