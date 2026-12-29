"""Exploratory transfer of the fixed spectrum estimator to existing generated panels."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import yaml

from phc2d.replay.sparse_parent import parent_grid
from .edit_pairs import child_endpoint
from .spectral_decisions import predict, read
from .spectral_replay import digest, support_index


def noise_contrast(delta, noise, complete, *, seed, draws):
    """Resample shared noise offsets, retaining their unequal valid denominators."""
    _, indices = np.unique(noise, return_inverse=True)
    sums = np.bincount(indices, weights=np.where(complete, delta, 0.))
    counts = np.bincount(indices, weights=complete)
    if not counts.sum():
        raise ValueError("no resolved choices")
    selected = np.random.default_rng(seed).integers(len(counts), size=(draws, len(counts)))
    size = counts[selected].sum(1)
    mean = sums[selected].sum(1)[size > 0] / size[size > 0]
    return dict(delta=float(sums.sum() / counts.sum()), draws=len(mean),
                interval=np.quantile(mean, [.025, .975]).tolist())


def panel(source, seed, cfg):
    spec = yaml.safe_load((source / "config.resolved.yaml").read_text())
    first = seed == spec["training_seeds"][0]
    folder = source / str(seed)
    block = (source if first else folder) / "block08"
    run = Path(spec["parent_run"])
    if not first:
        run = run / f"seed_{seed}"
    band = spec["band"]
    if spec["targets"] != cfg["targets"][band] or spec["weights"] != cfg["development"]:
        raise ValueError("different models or targets")
    coords = np.load(Path(spec["weights"]) / "aligned.npz")["k"]
    locked = read(folder / "lock.json")["rows"]
    raw = np.load(folder / "pool.npy")
    audit = read(folder / "parent84_actions.json")
    if audit["lock"] != digest(folder / "lock.json"):
        raise ValueError("parent decisions have changed")
    locations = {}
    for arm in spec["generators"]:
        for base in [run / arm / "paired", *sorted((run / arm).glob("wave[0-9][0-9]"))]:
            for j, row in enumerate(read(base / "manifest.json")):
                if row["lower_band"] == band:
                    key = (arm, row["frequency"], row["noise_offset"])
                    locations[key] = base / f"mpb/out/cell_{j}"
    parent_rows = read(run / "cumulative_23.json")
    endpoints = read(block / "results.json")["endpoints"]
    children = {locked[x["index"]]["sha256"][x["action"]]: x for x in endpoints}
    truth, ends = [], []
    for i, row in enumerate(locked):
        key = row["arm"], row["frequency"], row["noise_offset"]
        truth.append(child_endpoint(locations[key], raw[i, 0], coords, band)[0])
        parent, = [x for x in parent_rows[key[0]]["rows"] if x["sha256"] == row["sha256"][0]
                   and x["frequency"] == key[1] and x["noise_offset"] == key[2]]
        ends.append([parent] + [children[h] if row["matched"] else parent for h in row["sha256"][1:]])
    truth = np.stack(truth)
    idx = support_index(coords, parent_grid(cfg["side"], boundary=cfg["boundary"]))
    data = (raw, coords, truth, truth[:, idx], None)
    labels = {k: np.array([[x[k] for x in group] for group in ends])
              for k in ("converged", "status", "margin")}
    labels.update(noise=np.array([row["noise_offset"] for row in locked]),
                  target=np.array([row["target"] for row in locked]))
    return data, labels, audit["actions"], band


def summarize(scores, labels, reference, bootstrap):
    margin, status = labels["margin"], labels["status"]
    complete = labels["converged"].all(1)
    rows = np.arange(len(margin))
    values = {key: s.mean(0).argmax(1)[rows, labels["target"]] for key, s in scores.items()}
    summary = {"complete": int(complete.sum()), "parents": len(rows), "methods": {}}
    for key, acts in values.items():
        fit, arm, name = key.split("/")
        if fit == "original" and name in ("center84", "proxy", "known"):
            label = "sparse" if name == "center84" else name
            np.testing.assert_array_equal(acts, reference[f"{label}_{arm}"])
        chosen = margin[rows, acts]
        hit = status[rows, acts] == "hit"
        diff = {}
        for ref in ("center84", "idw"):
            a = values[f"{fit}/{arm}/{ref}"]
            diff[ref] = noise_contrast(margin[rows, a] - chosen, labels["noise"], complete, **bootstrap)
        summary["methods"][key] = dict(
            regret=float((margin.max(1) - chosen)[complete].mean()),
            retained=int((hit & (status[:, 0] == "hit")).sum()),
            repaired=int((hit & (status[:, 0] == "miss")).sum()), comparison=diff)
    return summary


def transfer(out):
    import torch

    cfg = yaml.safe_load((out / "config.resolved.yaml").read_text())
    extra = yaml.safe_load((out / "generated.resolved.yaml").read_text())
    meta = read(out / "run.meta.json")
    for file, sha in meta["checkpoints"].items():
        if digest(out / file) != sha:
            raise ValueError("spectrum estimator changed")
    torch.set_num_threads(3)
    results = {}
    for seed in extra["panels"]:
        data, labels, reference, band = panel(Path(extra["source"]), seed, cfg)
        with torch.no_grad():
            scores, _ = predict(cfg, out, data, band)
        results[seed] = summarize(scores, labels, reference, cfg["bootstrap"])
        np.savez_compressed(out / f"generated_{seed}.npz", **labels, **scores)
        print(seed, results[seed]["methods"]["original/response/learned"], flush=True)
    (out / "generated.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    transfer(Path(sys.argv[1]))
