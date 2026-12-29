"""Evaluate finite query budgets with frozen networks and matched reciprocal supports."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from phc2d.models.band.sparse_spectrum import build_sparse_spectrum
from phc2d.replay.sparse_parent import parent_grid
from .band_sampling import BandSampler
from .grouped_order import load_arrays
from .sampling_replay import edges, predict, read
from .sampling_transfer import score_archive
from .seed_mixture import measure
from .spectral_replay import digest, support_index


def select(sampler, rows, rule):
    """Record one observation per actual query and test independence of hidden entries."""
    selected = []
    for row in rows:
        seen = []
        def observe(indices):
            seen.extend(indices)
            return row[indices]
        indices = sampler.query(rule, observe)[0]
        np.testing.assert_array_equal(seen, indices)
        masked = np.full_like(row, np.nan)
        masked[indices] = row[indices]
        duplicate = sampler.query(rule, lambda ix: masked[ix])[0]
        np.testing.assert_array_equal(duplicate, indices)
        selected.append(indices)
    return np.stack(selected)


def plans(cfg, main, archive, panel, k, rows, training):
    support = support_index(k, parent_grid(9, boundary=True))
    blank = np.zeros((2, len(k), 2))
    kernel = BandSampler(k, support, blank, main["acquisition"])
    fixed = select(kernel, rows, "farthest")
    results = {"mirror44": fixed[:, :44]}
    with np.load(archive/("queries.npz" if panel == "dev" else panel+".npz")) as old:
        stored = old["farthest" if panel == "dev" else "queries/farthest"]
        np.testing.assert_array_equal(fixed, stored)
    for policy in cfg["policies"]:
        if policy == "farthest":
            trace = fixed
        else:
            sampler = (kernel if policy == "kernel"
                       else BandSampler(k, support, training, main["acquisition"]))
            trace = select(sampler, rows, "adaptive")
            with np.load(archive/f"ablation_{panel}_{policy}.npz") as old:
                np.testing.assert_array_equal(trace, old["ids"])
        for n in [*cfg["prefixes"], 84]:
            results[policy+str(n)] = trace[:, :n]
    for name, (extra, batch) in cfg["rounds"].items():
        options = dict(main["acquisition"], extra=extra, batch=batch)
        results[name] = select(BandSampler(k, support, blank, options), rows, "adaptive")
    return results, kernel


def expand(sampler, plan):
    """Mirror only the current prefix. Retain the IDW ordering of the archived supports."""
    if not np.array_equal(sampler.reps[sampler.base], plan[:len(sampler.base)]):
        raise ValueError("starting points changed")
    extra = plan[len(sampler.base):]
    opposite = sampler.opposite[plan]
    if len(set(plan) | set(opposite)) != 2*len(plan)-4:
        raise ValueError("duplicate or dependent queries")
    lookup = {int(j): i for i, pair in enumerate(zip(plan, opposite)) for j in pair}
    full = np.concatenate([sampler.support, extra, sampler.opposite[extra]])
    return full, np.array([lookup[int(j)] for j in full])


def interpolate(sampler, plan, measured, k):
    import torch

    if not np.isfinite(measured).all() or plan.shape != measured.shape[:2]:
        raise ValueError("missing measurements")
    unique, inverse = np.unique(plan, axis=0, return_inverse=True)
    estimates = torch.empty((len(plan), len(k), 2), dtype=torch.float32, device="cuda")
    for index, points in enumerate(unique):
        ix = np.flatnonzero(inverse.reshape(-1) == index)
        full, cols = expand(sampler, points)
        interp = build_sparse_spectrum(k[full], k, neighbors=8, width=8, scale=.01).cuda()
        x = torch.as_tensor(measured[ix][:, cols], device="cuda", dtype=torch.float32)
        estimates[ix] = interp(x, interpolate_only=True)
    return estimates


def paired(delta, samples):
    family = delta.mean((0, 2))
    ci = np.quantile(family[samples].mean(1), [.025, .975])
    groups = delta.mean((1, 2))
    return dict(difference=float(family.mean()), interval=ci.tolist(), groups=groups.tolist(),
                passes=bool(ci[1] < 0 and np.all(groups < 0)))


def summarize(scores, labels, valid, cfg):
    targets, truth = labels["targets"], labels["edges"][valid]
    margin = np.minimum(targets-truth[..., :1], truth[..., 1:]-targets)
    rng = np.random.default_rng(cfg["bootstrap"]["seed"])
    samples = rng.integers(len(margin), size=(cfg["bootstrap"]["draws"], len(margin)))
    stats, losses, actions = {}, {}, {}
    for name, x in scores.items():
        if not np.isfinite(x).all():
            raise ValueError("invalid score")
        method, policy = name.rsplit("/", 1)
        a = x[:, valid].argmax(2)
        actions[name] = x.argmax(2)
        full = scores[method+"/known"][:, valid].argmax(2)
        mismatch = a != full
        if "error" in labels:
            row, loss = measure(a, margin, labels["error"][valid])
        else:
            selected = np.take_along_axis(margin[None], a[:, :, None], 2)[:, :, 0]
            loss = margin.max(1)[None]-selected
            row = dict(regret=float(loss.mean()))
        row.update(mismatches=int(mismatch.sum()), decisions=int(mismatch.size),
                   families=int(mismatch.any((0, 2)).sum()))
        stats[name], losses[name] = row, loss
    comparisons = {}
    pairs = [tuple(cfg["primary"]), ("kernel60", "farthest60"), ("kernel68", "farthest68"),
             ("kernel60x16", "kernel60"), ("kernel84x20", "kernel84"), ("kernel84x40", "kernel84")]
    pairs.extend((f"adaptive{n}", f"kernel{n}") for n in cfg["prefixes"])
    for method in sorted({k.rsplit("/", 1)[0] for k in scores}):
        for x, y in pairs:
            delta = losses[f"{method}/{x}"]-losses[f"{method}/{y}"]
            comparisons[f"{method}/{x}_minus_{y}"] = paired(delta, samples)
    return dict(methods=stats, comparisons=comparisons, valid=int(valid.sum())), actions


def panel_run(panel, cfg, main, base, freeze, k, history, masks, raw, out):
    import torch

    start = perf_counter()
    archive = Path(cfg["archive"])
    development = panel == "dev"
    if development:
        band = 8
        ids = np.array(freeze["eligible"])
        rows = raw["omega"][ids, 0]
        with np.load(archive/"held_out.npz") as old:
            np.testing.assert_array_equal(ids, old["ids"])
            labels = {key: old[key] for key in ("edges", "targets", "converged", "error")}
    else:
        cohort, suffix = panel.split("_B")
        band = int(suffix)
        extra = yaml.safe_load((archive/"transfer.resolved.yaml").read_text())
        root = Path(extra["archive"])
        source = yaml.safe_load((root/"config.resolved.yaml").read_text())
        dev = Path(source["development"])
        directory = dev if cohort == "086" else Path(source["replay"])
        cells = np.load(directory/"choices.npy")
        x = cells.reshape(-1, 3, *cells.shape[1:])
        with np.load(archive/(panel+".npz")) as old:
            rows = old["parent"]
            ids = np.arange(len(rows))
            np.testing.assert_allclose(k, old["k"], atol=1e-7, rtol=0)
            labels = dict(edges=old["truth"], targets=old["targets"])
            if "converged" in old:
                labels.update(converged=old["converged"], error=old["error"])
    keep = np.array(freeze["keep"])
    train = history["omega"][keep[history["band"][keep] == band-1], 0]
    queries, sampler = plans(cfg, main, archive, panel, k, rows, train)
    observed, inputs = {}, {}
    for name, points in queries.items():
        measured = rows[np.arange(len(rows))[:, None], points].astype("float32")
        observed[name] = measured
        inputs[name] = interpolate(sampler, points, measured, k)
    inputs["known"] = torch.as_tensor(rows, dtype=torch.float32, device="cuda")
    if development:
        predictions = predict(dict(main, arms=list(inputs)), base, freeze, masks, k, inputs)
        scores = {key: v.reshape(3, 3, *v.shape[1:]).mean(1) for key, v in predictions.items()}
        reference = read(archive/"results.json")
        reference.update(read(archive/"full_actions.json"))
    else:
        predictions = score_archive(source, read(dev/"network.json"), extra, x, band, k, inputs,
                                    root/(panel+".npz"))
        scores = {key: v.mean(0, keepdims=True) for key, v in predictions.items()}
        reference = {key: np.array(x)[None] for key, x in read(archive/(panel+".json")).items()}
    valid = (labels["converged"].all(1) if "converged" in labels else np.ones(len(ids), bool))
    result, actions = summarize(scores, labels, valid, cfg)
    old_arms = dict(kernel84="adaptive", adaptive84="adaptive", farthest84="farthest",
                    mirror44="mirror", known="known")
    for key, act in actions.items():
        method, policy = key.rsplit("/", 1)
        if policy in old_arms:
            recorded = np.asarray(reference[method+"/"+old_arms[policy]])
            np.testing.assert_array_equal(act[:, valid], recorded[:, valid])
    result["edge_mae"] = {name: float(abs(edges(m)-labels["edges"][:, 0]).mean())
                          for name, m in observed.items()}
    np.savez_compressed(out/(panel+".npz"), **labels, ids=ids, valid=valid, k=k,
                        **{"plan/"+key: v for key, v in queries.items()},
                        **{"values/"+key: v for key, v in observed.items()},
                        **{"scores/"+key: v for key, v in scores.items()})
    (out/(panel+".json")).write_text(json.dumps({key:v.tolist() for key, v in actions.items()}))
    print(panel, result["valid"], round(perf_counter()-start, 2), flush=True)
    return result


def run(out):
    import torch

    start = perf_counter()
    torch.set_num_threads(2)
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    archive = Path(cfg["archive"])
    main = yaml.safe_load((archive/"config.resolved.yaml").read_text())
    root = Path(main["reference"])
    freeze = read(root/"freeze.json")
    base = yaml.safe_load((root/"config.resolved.yaml").read_text())
    if cfg["budget"]["device"] not in torch.cuda.get_device_name():
        raise RuntimeError("unexpected GPU")
    for lock in (freeze["hashes"], read(archive/"lock.json"), read(archive/"transfer.lock.json")):
        for path, sha in lock.items():
            if digest(Path(path)) != sha:
                raise ValueError(f"input mismatch: {path}")
    files = [out/"config.resolved.yaml", Path(__file__), archive/"lock.json", archive/"transfer.lock.json",
             archive/"full_actions.json", archive/"results.json", archive/"queries.npz", archive/"held_out.npz"]
    for panel in cfg["panels"]:
        if panel != "dev":
            files.extend([archive/(panel+".npz"), archive/(panel+".json")])
        files.extend(archive/f"ablation_{panel}_{name}.npz" for name in ("adaptive", "kernel"))
    with (out/"lock.json").open("x") as f:
        json.dump({str(path):digest(path) for path in files}, f, indent=2)
    history, masks, k, raw = load_arrays(base)
    metrics = {}
    with torch.no_grad():
        for panel in cfg["panels"]:
            metrics[panel] = panel_run(panel, cfg, main, base, freeze, k, history, masks, raw, out)
    primary = metrics["dev"]["comparisons"]["siamese/"+"_minus_".join(cfg["primary"])]
    with (out/"history.csv").open("w") as f:
        writer = csv.writer(f)
        writer.writerow(["panel", "method", "regret", "different", "decisions"])
        for panel, rows in metrics.items():
            for key, row in rows["methods"].items():
                writer.writerow([panel, key, row["regret"], row["mismatches"], row["decisions"]])
    (out/"metrics.json").write_text(json.dumps(metrics, indent=2))
    (out/"results.json").write_text(json.dumps(primary, indent=2))
    (out/"run.meta.json").write_text(json.dumps(dict(seconds=perf_counter()-start,
        device=torch.cuda.get_device_name(), torch=torch.__version__), indent=2))
    print("primary", primary)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
