"""Assess edit-specific sparse queries without reading a child before plans are locked."""
from __future__ import annotations

import csv
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .band_sampling import orbit_distances
from .child_measurements import margins, positions, reorder
from .location_models import predict
from .online_parent import read, write
from .query_budget import paired
from .selective_queries import evaluate
from .spectral_replay import digest


def choose(values, k, delta, rule, budget):
    """Local offsets within the 52 sampled locations, per group, parent and child."""
    n, count, anchors = budget["parent"], budget["children"], budget["anchors"]
    if (values.shape != (delta.shape[1], n, 2) or k.shape != values.shape
            or delta.shape[2:] != (2, n, 2) or not 0 < anchors < count <= n
            or not all(np.isfinite(v).all() for v in [k, values, delta])):
        raise ValueError("invalid acquisition data")
    base = positions(values, count)
    result = np.broadcast_to(base[None, :, None], (*delta.shape[:3], count)).copy()
    if rule == "parent":
        return result
    if rule == "spread":
        for i, grid in enumerate(k):
            dist = orbit_distances(grid.astype(float))
            used = list(base[i, :anchors])
            for _ in range(count-anchors):
                nearest = dist[used].min(0)
                nearest[used] = -np.inf
                used.append(int(nearest.argmax()))
            result[:, i] = used
    elif rule in ("mixed", "predicted"):
        predicted = values[None, :, None] + delta
        start = anchors if rule == "mixed" else 0
        for index in np.ndindex(delta.shape[:3]):
            scores = predicted[index].astype(float)*[1., -1.]
            used = list(result[index][:start])
            for j in range(start, count):
                scores[used] = -np.inf
                used.append(int(scores[:, j % 2].argmax()))
            result[index] = used
    else:
        raise ValueError(rule)
    return result


def observe(archive, plan):
    if (plan.ndim != 4 or plan.shape[1:3] != archive.shape[:2] or plan.min() < 0
            or plan.max() >= archive.shape[2] or (np.diff(np.sort(plan, axis=-1)) == 0).any()):
        raise ValueError("invalid child measurement plan")
    obs = np.take_along_axis(archive[None], plan[..., None], axis=3)
    if not np.isfinite(obs).all():
        raise ValueError("unavailable observation")
    return obs


def allocate(out, cfg):
    import torch

    torch.set_num_threads(2)
    if cfg["budget"]["device"] not in torch.cuda.get_device_name():
        raise ValueError("unexpected GPU")
    previous = Path(cfg["reference"])
    old = Path(cfg["sampling"])
    original = yaml.safe_load((previous/"config.resolved.yaml").read_text())
    archive = Path(original["archive"])
    main = yaml.safe_load((old/"config.resolved.yaml").read_text())
    freeze = Path(main["reference"])/"freeze.json"
    for mapping in [read(previous/"lock.json"), read(old/"lock.json"),
                    read(old/"transfer.lock.json"), read(freeze)["hashes"]]:
        for key, sha in mapping.items():
            if digest(Path(key)) != sha:
                raise ValueError(f"changed input {key}")
    files = [out/"config.resolved.yaml", Path(__file__), Path(__file__).with_name("location_models.py"),
             previous/"config.resolved.yaml"]
    files.extend([previous/"lock.json", previous/"metrics.json", previous/"decisions.json",
                  old/"lock.json", old/"transfer.lock.json", freeze])
    manifest = {str(f):digest(f) for f in files}
    for name in cfg["panels"]:
        src = archive/(name+".npz")
        manifest[str(src)] = digest(src)
        with np.load(src) as z, torch.no_grad():
            delta = predict(name, z, old, manifest)
            values = z["values/adaptive52"]
            plan = z["plan/adaptive52"]
            if values.shape[1] != 52:
                raise ValueError("prefix changed")
            data = dict(ids=z["ids"], parent=values, plan=plan, k=z["k"][plan], targets=z["targets"])
            for model, d in delta.items():
                data["delta/"+model] = d
                data["initial/"+model] = z["scores/"+model+"/adaptive52"].argmax(2)
                for rule in cfg["conditions"]:
                    local = choose(values, data["k"], d, rule, cfg["queries"])
                    data["points/"+model+"/"+rule] = np.take_along_axis(plan[None, :, None], local, axis=3)
        np.savez_compressed(out/(name+"_plans.npz"), **data)
        print("locked plans", name, len(delta), flush=True)
    write(out/"lock.json", manifest)
    write(out/"plans.json", {name:digest(out/(name+"_plans.npz")) for name in cfg["panels"]})
    return original, str(torch.cuda.get_device_name())


def decide(out, panel, cfg, original):
    if digest(out/(panel+"_plans.npz")) != read(out/"plans.json")[panel]:
        raise ValueError("acquisition plan changed")
    prior = Path(cfg["reference"])
    data = np.load(out/(panel+"_plans.npz"))
    source = Path(original["panels"][panel])
    if digest(source) != read(prior/"lock.json")[str(source)]:
        raise ValueError("changed spectra")
    z = np.load(source)
    plan = data["plan"]
    raw = z["omega"][data["ids"]]
    np.testing.assert_allclose(data["k"], z["k"][plan], rtol=0, atol=1e-7)
    np.testing.assert_array_equal(data["parent"], raw[np.arange(len(plan))[:, None], 0, plan])
    parent = margins(data["parent"], data["targets"])
    saved = {}
    for key in data.files:
        if not key.startswith("points/"):
            continue
        model, rule = key[7:].rsplit("/", 1)
        points = data[key]
        values = observe(raw[:, 1:], points)
        for group, obs in zip(points, values, strict=True):
            hidden = np.full_like(raw[:, 1:], np.nan)
            np.put_along_axis(hidden, group[..., None], obs, axis=2)
            np.testing.assert_array_equal(observe(hidden, group[None])[0], obs)
        child = margins(values, data["targets"])
        scores = np.concatenate([np.broadcast_to(parent[None, :, None],
                                 (*child.shape[:2], 1, 2)), child], 2)
        tag = model+"/"+rule
        saved["values/"+tag] = values
        saved["direct/"+tag] = scores.argmax(2)
        saved["reorder/"+tag] = np.stack([reorder(a[None], s)[0] for a, s in
                                        zip(data["initial/"+model], scores, strict=True)])
    np.savez_compressed(out/(panel+"_actions.npz"), **saved)


def assess(out, panel, cfg, original):
    prior = Path(cfg["reference"])
    data = np.load(out/(panel+"_plans.npz"))
    actions = np.load(out/(panel+"_actions.npz"))
    if digest(out/(panel+"_actions.npz")) != read(out/"decisions.json")[panel]:
        raise ValueError("actions changed")
    if digest(prior/(panel+".npz")) != read(prior/"decisions.json")[panel]:
        raise ValueError("reference changed")
    old = np.load(prior/(panel+".npz"))
    z = np.load(Path(original["archive"])/(panel+".npz"))
    valid = z["valid"]
    t, e = z["targets"], z["edges"][valid]
    truth = np.minimum(t-e[..., :1], e[..., 1:]-t)
    boot = cfg["bootstrap"]
    samples = np.random.default_rng(boot["seed"]).integers(
        valid.sum(), size=(boot["draws"], valid.sum()))
    report = {}
    for key in data.files:
        if not key.startswith("delta/"):
            continue
        model = key[6:]
        full = z["scores/"+model+"/known"].argmax(2)
        stats, base = {}, {}
        for rule in cfg["conditions"]:
            tag = model+"/"+rule
            v = actions["values/"+tag][:, valid]
            measured = np.stack([v[..., 0].max(3), v[..., 1].min(3)], axis=-1)
            error = np.abs(measured-e[None, :, 1:])
            estimates = dict(edge_mae=float(error.mean()), max_error=float(error.max()),
                             above_tolerance=int((error.max(-1) > .0005).sum()),
                             child_count=int(np.prod(error.shape[:3])))
            if rule == "parent":
                np.testing.assert_array_equal(data["points/"+tag],
                    np.broadcast_to(old["indices8"][None, :, None], data["points/"+tag].shape))
            for decision in ("direct", "reorder"):
                act = actions[decision+"/"+tag]
                row, loss = evaluate(act, full, truth, valid, z["error"])
                if rule == "parent":
                    ref = old["direct8" if decision == "direct" else model+"/reorder8"]
                    np.testing.assert_array_equal(act, np.broadcast_to(ref, act.shape))
                    base[decision] = act[:, valid], row, loss
                else:
                    ref, control, baseline = base[decision]
                    diff = loss-baseline
                    contrast = paired(diff, samples)
                    safe = all(np.all(np.array(row[k]) >= control[k]) for k in ("retained", "repaired"))
                    contrast.update(eligible=bool(safe and contrast["passes"]),
                                    changed=int((act[:, valid] != ref).sum()),
                                    better=int((diff < 0).sum()), worse=int((diff > 0).sum()))
                    row["vs_parent"] = contrast
                estimates[decision] = row
            stats[rule] = estimates
        report[model] = stats
    raw = np.load(original["panels"][panel])["omega"][data["ids"]][:, 1:]
    all52 = np.take_along_axis(raw, data["plan"][:, None, :, None], axis=2)
    pointwise = np.stack([all52[..., 0].max(2), all52[..., 1].min(2)], axis=-1)
    np.savez_compressed(out/(panel+"_reference.npz"), valid=valid, error=z["error"],
                        edges=z["edges"], all52=all52)
    return dict(models=report, diagnostic52=float(np.abs(pointwise[valid]-e[:, 1:]).mean()))


def run(out):
    start = perf_counter()
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    original, device = allocate(out, cfg)
    for panel in cfg["panels"]:
        decide(out, panel, cfg, original)
    write(out/"decisions.json", {p:digest(out/(p+"_actions.npz")) for p in cfg["panels"]})
    results = {p:assess(out, p, cfg, original) for p in cfg["panels"]}
    write(out/"metrics.json", results)
    m = cfg["primary"]
    primary = results[m["panel"]]["models"][m["model"]][m["rule"]][m["decision"]]["vs_parent"]
    write(out/"results.json", primary)
    with (out/"history.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["panel", "model", "rule", "edge_mae", "direct", "reorder"])
        for p, r in results.items():
            for model, stats in r["models"].items():
                for name, values in stats.items():
                    writer.writerow([p, model, name, values["edge_mae"],
                                     values["direct"]["regret"], values["reorder"]["regret"]])
    write(out/"run.meta.json", dict(seconds=perf_counter()-start, device=device,
                                    python=sys.executable, numpy=np.__version__))
    print("PASS", primary, flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
