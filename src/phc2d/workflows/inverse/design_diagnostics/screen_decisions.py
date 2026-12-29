"""Screen sparse decisions without access to the reference bands or convergence flags."""
from __future__ import annotations

import csv
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from phc2d.inverse.morphology import periodic_binary_geometry_metrics
from .generated_queries import evaluate
from .generated_spectra import noise_contrast
from .online_parent import read, write
from .spectral_replay import digest


def geometry(masks, config):
    result = np.empty((*masks.shape[:2], 2, 2))
    for i, j in np.ndindex(masks.shape[:2]):
        x = masks[i, j]
        value = periodic_binary_geometry_metrics(x, opening_radius_pixels=config["opening"])
        for phase, name in enumerate(("material", "void")):
            item = value[name]
            result[i, j, phase] = (
                min(item["component_areas_over_lattice_squared"], default=0)*x.size,
                item["opening_removed_fraction_of_phase"])
    clean = ((result[..., 0] >= config["min_pixels"]) &
             (result[..., 1] <= config["max_removed"])).all(-1)
    return result, clean


def decide(scores, clean, matched, method, tolerance):
    if (scores.ndim != 2 or scores.shape[1] != 3 or clean.shape != scores.shape
            or matched.shape != (len(scores),) or not np.isfinite(scores).all() or tolerance < 0):
        raise ValueError("invalid decision panel")
    positive = scores[:, 0] > 0
    protect = clean[:, 0] & positive
    if method == "screen_all":
        protect = clean[:, 0]
    elif method in ("direct", "small_gain"):
        protect = np.zeros_like(positive)
    elif method not in ("screen_positive", "combined"):
        raise ValueError(method)
    allowed = clean | ~protect[:, None]
    selected = np.where(allowed, scores, -np.inf).argmax(1)
    if method in ("small_gain", "combined"):
        best = scores[np.arange(len(scores)), selected]
        selected[positive & (best <= scores[:, 0]+tolerance)] = 0
    selected[~matched] = 0
    return selected


def observations(parent, children, targets):
    def margin(x):
        return np.minimum(targets-x[..., 0].max(-1).astype(float),
                          x[..., 1].min(-1).astype(float)-targets)
    return np.concatenate((margin(parent[:, None]), margin(children)), axis=1)


def changes(base, action, z):
    idx = np.arange(len(action))
    status, converged = z["status"], z["converged"]
    before, after = status[idx, base], status[idx, action]
    old, new = before == "unresolved", after == "unresolved"
    entered, left = ~old & new, old & ~new
    return dict(changed=np.flatnonzero(base != action).tolist(), entered=np.flatnonzero(entered).tolist(),
                left=np.flatnonzero(left).tolist(), entered_from_hit=int((entered & (before == "hit")).sum()),
                left_to_hit=int((left & (after == "hit")).sum()),
                nonconverged=int((new & ~converged[idx, action]).sum()),
                within_error=int((new & converged[idx, action]).sum()))


def compare(stats, losses, candidate, other, z, cfg):
    delta = losses[candidate]-losses[other]
    complete = z["converged"].all(1)
    result = noise_contrast(delta, z["noise"], complete, **cfg["bootstrap"])
    first, second = stats[candidate], stats[other]
    safe = all(first[k] >= second[k] for k in ("retained", "repaired"))
    result.update(original_gate=bool(safe and result["interval"][1] < 0),
                  screen_ok=first["screened"] >= second["screened"],
                  unresolved_ok=first["unresolved"] <= second["unresolved"],
                  better=int((delta[complete] < 0).sum()), worse=int((delta[complete] > 0).sum()))
    return result


def prepare(out, root, cfg, seed, inputs, source):
    data = Path(source["generated"])/str(seed)/"pool.npy"
    plan, actions = [root/f"{seed}_{name}.npz" for name in ("plans", "actions")]
    for f, expected in [(data, read(root/"lock.json")[str(data)]),
                        (plan, read(root/"plans.json")[str(seed)]),
                        (actions, read(root/"decisions.json")[str(seed)])]:
        inputs[str(f)] = digest(f)
        if inputs[str(f)] != expected:
            raise ValueError("changed inputs")
    a, p = np.load(actions), np.load(plan)
    masks = np.load(data)
    shape, clean = geometry(masks, cfg["geometry"])
    target = p["targets"][p["target"]][:, None]
    child = a["values/"+cfg["placement"]]
    score = observations(p["parent"], child, target)
    selected = {method:decide(score, clean, p["matched"], method, cfg["tolerance"]) for method in cfg["methods"]}
    np.testing.assert_array_equal(selected["direct"], a["direct/"+cfg["placement"]])
    for key in ("control", "diagnostic_control"):
        selected[key] = a[cfg[key]]
    np.savez_compressed(out/f"{seed}_actions.npz", **selected)
    np.savez_compressed(out/f"{seed}_observations.npz", parent=p["parent"], children=child, targets=target,
                        matched=p["matched"], geometry=shape, clean=clean, scores=score, masks=masks)
    print("locked", seed, flush=True)


def assess(out, root, cfg, seed, inputs, reference):
    src = root/f"{seed}_reference.npz"
    action = out/f"{seed}_actions.npz"
    observed = out/f"{seed}_observations.npz"
    for f in (action, observed):
        if digest(f) != read(out/"decisions.json")[f.name]:
            raise ValueError("changed decisions")
    inputs[str(src)] = digest(src)
    z = np.load(src)
    a = np.load(action)
    np.testing.assert_array_equal(np.load(observed)["clean"], z["clean"])
    complete = z["converged"].all(1)
    rows, losses = {}, {}
    for key in a:
        row, loss = evaluate(z["status"], z["margin"], z["clean"], complete, a[key])
        rows[key], losses[key] = row, loss
        row["vs_control"] = changes(a["control"], a[key], z)
        row["vs_direct"] = changes(a["direct"], a[key], z)
    for key, name in [("control", cfg["control"]), ("diagnostic_control", cfg["diagnostic_control"]),
                      ("direct", "direct/"+cfg["placement"])]:
        ref = reference[str(seed)]["metrics"][name]
        for metric, value in ref.items():
            if metric != "cases":
                np.testing.assert_allclose(rows[key][metric], value, rtol=0, atol=1e-12)
    contrasts = {f"{x} vs {y}": compare(rows, losses, x, y, z, cfg)
                 for x in [*cfg["methods"], "diagnostic_control"] for y in ("control", "direct") if x != y}
    np.savez_compressed(out/f"{seed}_reference.npz", **{k:z[k] for k in z})
    return dict(n=len(complete), complete=int(complete.sum()), methods=rows, comparisons=contrasts)

def run(out):
    start = perf_counter()
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    root = Path(cfg["previous"])
    source = yaml.safe_load((root/"config.resolved.yaml").read_text())
    if cfg["seeds"] != source["seeds"] or cfg["future_seed"] in cfg["seeds"]:
        raise ValueError("unexpected cohort")
    files = [out/"config.resolved.yaml", Path(__file__), root/"config.resolved.yaml",
             root/"lock.json", root/"plans.json", root/"decisions.json", root/"metrics.json"]
    inputs = {str(f):digest(f) for f in files}
    write(out/"freeze.json", dict(inputs=inputs, methods=cfg["methods"], target_seed=cfg["future_seed"],
                                  seen_offsets=40, total_offsets=64))
    for seed in cfg["seeds"]:
        prepare(out, root, cfg, seed, inputs, source)
    write(out/"decisions.json", {f.name:digest(f) for f in sorted(out.glob("*.npz"))})
    reference = read(root/"metrics.json")
    metrics = {s:assess(out, root, cfg, s, inputs, reference) for s in cfg["seeds"]}
    results = {s:r["comparisons"][cfg["primary"]+" vs control"] for s, r in metrics.items()}
    write(out/"lock.json", inputs)
    write(out/"metrics.json", metrics)
    write(out/"results.json", results)
    with (out/"history.csv").open("x", newline="") as f:
        w = csv.writer(f)
        w.writerow(["seed", "method", "regret", "retained", "repaired", "screened", "unresolved"])
        for seed, data in metrics.items():
            for key, row in data["methods"].items():
                w.writerow([seed, key, *[row[k] for k in ("regret", "retained", "repaired", "screened", "unresolved")]])
    write(out/"run.meta.json", dict(seconds=perf_counter()-start, python=sys.executable,
                                    numpy=np.__version__, solver_calls=0))
    print("PASS", results, flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
