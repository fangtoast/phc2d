"""Sparse, development-only candidate comparisons. No imputation of dense edited edges."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np


def margins(edges, targets):
    return np.minimum(targets[..., None]-edges[:, None, :, 0],
                      edges[:, None, :, 1]-targets[..., None])


def alternatives(parent, children, targets, add):
    """Compare two-edit rules. Direction is fixed using only parent information."""
    n = len(add)
    if (parent.shape != (n, 52, 2) or children.shape != (n, 4, 8, 2)
            or add.shape != (n,) or add.dtype.kind != "b" or targets.shape != (n, 2)
            or not all(np.isfinite(x).all() for x in (parent, children, targets))):
        raise ValueError("invalid measurement panel")
    def extremes(y):
        return np.stack([y[..., 0].max(-1), y[..., 1].min(-1)], axis=-1).astype(float)
    ends = np.concatenate([extremes(parent)[:, None], extremes(children)], axis=1)
    score = margins(ends, targets)
    lower = targets-ends[:, 0, 0:1]
    upper = ends[:, 0, 1:2]-targets
    want_add = lower <= upper
    index = np.arange(5)
    same = (index == 1) | (index == 2)
    def by_direction(plus):
        return same == (plus == add[:, None])[..., None]
    rules = dict(original=same, opposite=~same, broad=(index % 2 == 0), thin=(index % 2 == 1),
                 directed=by_direction(want_add), reverse=by_direction(~want_add),
                 add=by_direction(True), remove=by_direction(False), all_four=index >= 0)
    # Exploratory. When both targets request the same direction, share those
    # two locations. Otherwise share the two broad edits of opposite signs.
    agree = want_add[:, :1] == want_add[:, 1:]
    rules["shared"] = np.where(agree[..., None], rules["directed"], rules["broad"])
    choices, costs = {}, {}
    for key, ok in rules.items():
        allowed = np.broadcast_to(ok | (index == 0), score.shape)
        choices[key] = np.where(allowed, score, -np.inf).argmax(-1)
        single = 52+8*allowed[..., 1:].sum(-1)
        pooled = 52+8*allowed[..., 1:].any(1).sum(-1)
        costs[key] = dict(per_request=int(single[0, 0]), two_target_points=int(pooled.sum()),
                          families_over_68=int((pooled > 68).sum()))
    return score, choices, costs, want_add


def paired(delta, draws):
    if delta.ndim != 2 or delta.shape[1] != 2 or not np.isfinite(delta).all():
        raise ValueError("resample whole two-target families")
    avg = delta.mean(axis=1)
    interval = np.quantile(avg[draws].mean(axis=1), [.025, .975])
    return dict(mean=float(avg.mean()), interval=interval.tolist(), by_target=delta.mean(0).tolist(),
                better=int((delta > 0).sum()), worse=int((delta < 0).sum()),
                ties=int((delta == 0).sum()), worst=float(delta.min()), best=float(delta.max()))


def analyze(x, children, seed, repeats):
    score, actions, costs, direction = alternatives(x["parent"], children, x["targets"], x["add"])
    n = len(score)
    draws = np.random.default_rng(seed).integers(0, n, size=(repeats, n))
    def take(matrix, a):
        return np.take_along_axis(matrix, a[..., None], axis=2)[..., 0]
    chosen = {k:take(score, a) for k, a in actions.items()}
    base, parent = chosen["original"], score[:, :, 0]
    summary = {}
    for key, picked in chosen.items():
        summary[key] = dict(cost=costs[key], contrast=paired(picked-base, draws),
                            gain=float((picked-parent).mean()), gap_to_four=float((chosen["all_four"]-picked).mean()),
                            positive=int((picked > 0).sum()), new_positive=int(((parent <= 0) & (picked > 0)).sum()),
                            original_nonpositive_to_positive=int(((base <= 0) & (picked > 0)).sum()),
                            original_positive_to_nonpositive=int(((base > 0) & (picked <= 0)).sum()),
                            action_counts=np.bincount(actions[key].ravel(), minlength=5).tolist())
    # Only the three original options have dense references.
    dense = margins(x["edges"], x["targets"])
    radius = x["error"][:, None, :]
    err = score[:, :, :3]-dense
    idx = actions["original"]
    chosen_dense = take(dense, idx)
    misses = dense[:, :, 0] < -radius[:, :, 0]
    selected_error = take(np.broadcast_to(radius, dense.shape), idx)
    confirmed = chosen_dense > selected_error
    calibration = dict(original_dense_regret=float((dense.max(2)-chosen_dense).mean()),
                       abs_max=float(np.abs(err).max()), abs_mean=float(np.abs(err).mean()),
                       old_positive=int((base > 0).sum()), old_confirmed=int(confirmed.sum()),
                       old_nonconfirmed_positive=int(((base > 0) & ~confirmed).sum()),
                       old_repairs=int((misses & confirmed).sum()),
                       old_confirmed_misses=int(misses.sum()))
    lines = []
    for i, j in np.ndindex(n, 2):
        lines.append(dict(family=int(x["ids"][i]), target=float(x["targets"][i, j]),
                          original_add=int(x["add"][i]), pixels=int(x["sizes"][i]),
                          prefer_add=int(direction[i, j]),
                          **{f"margin_{k}":float(v) for k, v in enumerate(score[i, j])},
                          **{k:int(v[i, j]) for k, v in actions.items()},
                          broad_delta=float(chosen["broad"][i, j]-base[i, j]),
                          original_dense_chosen=float(chosen_dense[i, j]),
                          original_dense_radius=float(selected_error[i, j])))
    balanced = (chosen["thin"]+chosen["broad"]-chosen["original"]-chosen["opposite"])/2
    metrics = dict(families=n, requests=2*n, methods=summary,
                   exploratory_balanced=paired(balanced, draws),
                   exploratory_shared_minus_broad=paired(chosen["shared"]-chosen["broad"], draws), calibration=calibration,
                   directed_minus_broad=paired(chosen["directed"]-chosen["broad"], draws),
                   directed_minus_reverse=paired(chosen["directed"]-chosen["reverse"], draws),
                   primary_pass=summary["broad"]["contrast"]["interval"][0] > 0)
    return metrics, lines, actions


def run(out):
    import yaml
    from .edit_direction import digest, verify
    from .online_parent import read, write

    verify(read(out/"lock.json"))
    started = read(out/"started.json")
    if digest(out/"lock.json") != started["lock"]:
        raise ValueError("changed lock")
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_bytes())
    x = dict(np.load(out/"design.npz"))
    meta = read(out/"run.meta.json")
    tasks = [[int(i), 2] for i in x["controls"]]+[[i, arm] for i in range(46) for arm in (3, 4)]
    if (started["tasks"] != tasks or meta["points"] != 784 or len(meta["records"]) != len(tasks)
            or cfg["primary"] != "broad" or cfg["control"] != "original"):
        raise ValueError("changed task list or comparison")
    children = np.full((len(x["ids"]), 4, 8, 2), np.nan, np.float32)
    children[:, :2] = x["original"]
    controls = []
    for (i, arm), row in zip(tasks, meta["costs"], strict=True):
        path = out/f"{i}_{arm}.npz"
        if digest(path) != meta["records"][path.name] or (row["index"], row["arm"]) != (i, arm):
            raise ValueError("changed solver output")
        with np.load(path) as z:
            np.testing.assert_array_equal(z["mask"], x["cells"][i, arm])
            np.testing.assert_array_equal(z["k"], x["k"][i])
            value = z["bands"][:, 7:9]
            if arm == 2:
                controls.append(float(np.abs(value-children[i, 1]).max()))
            else:
                children[i, arm-1] = value
    if max(controls) > cfg["solver"]["max_difference"]:
        raise ValueError("control tolerance")
    metrics, rows, actions = analyze(x, children, cfg["bootstrap"]["seed"], cfg["bootstrap"]["draws"])
    ref = Path(cfg["plan"]).with_name("dev_actions.npz")
    if digest(ref) != "0398cdf080b3bd40e4ac3d7146c5a644455f2827fd443ac16817355b8d94f5f5":
        raise ValueError("changed prior actions")
    with np.load(ref) as z:
        np.testing.assert_array_equal(actions["original"], z["action/spread"])
        np.testing.assert_array_equal(x["original"].reshape(-1, 8, 2), z["obs/spread"])
    with (out/"history.csv").open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with (out/"observations.npz").open("xb") as f:
        np.savez_compressed(f, **x, children=children)
    write(out/"metrics.json", metrics)
    names = ["history.csv", "observations.npz", "metrics.json", "run.meta.json", "lock.json", "started.json"]
    write(out/"results.json", dict(experiment_id=cfg["experiment_id"], controls=controls,
                                  analysis=sha256(Path(__file__).read_bytes()).hexdigest(),
                                  hashes={name:digest(out/name) for name in names},
                                  solver_replay=metrics["calibration"], sparse=metrics["methods"],
                                  physical_validation_new_edits=None))
    print("PASS", metrics["requests"], "sparse decisions per rule. Primary", metrics["primary_pass"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
