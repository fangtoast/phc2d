"""Matched development-fold comparison of learned edit responses and differences."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import numpy as np
import yaml

from .seed_mixture import contrast, measure, sensitivity
from .sibling_evaluation import assemble
from .spectral_replay import digest


def request_classes(margin, error):
    """Keep requests with unresolved reachability separate from confirmed failures."""
    hit = margin > error[..., None]
    miss = margin < -error[..., None]
    masks = dict(initial=hit[:, 0], repairable=miss[:, 0] & hit[:, 1:].any(1),
                 unreachable=miss.all(1))
    masks["unresolved"] = ~np.logical_or.reduce(list(masks.values()))
    return masks


def triplets(scores, method):
    """Match all nine mixed assignments. Pure methods repeat the same vote per triplet."""
    if method == "mix21":
        a, b = scores["paired"], scores["ranked"]
        return np.stack([np.concatenate([a[g[g != i]], b[i:i+1]]).mean(0)
                         for g in np.arange(9).reshape(3, 3) for i in g])
    x = scores[method]
    return np.repeat(x.reshape(3, 3, *x.shape[1:]).mean(1), 3, axis=0)


def analyze(scores, labels, folds, cfg):
    margin, error = labels["margin"], labels["error"]
    masks = request_classes(margin, error)
    freq_diff = margin[:, 1] - margin[:, 2]
    clear = np.abs(freq_diff) > error[:, 1:].sum(1)[:, None]
    rng = np.random.default_rng(cfg["bootstrap"]["seed"])
    samples = rng.integers(len(folds), size=(cfg["bootstrap"]["draws"], len(folds)))
    methods, comparisons, actions = {}, {}, {}
    for source in ("idw", "known"):
        data = {arm: scores[f"{source}/30/{arm}"]
                for arm in ("paired", "ranked", "forward", "siamese")}
        if any(x.shape != (9, *margin.shape) or not np.isfinite(x).all() for x in data.values()):
            raise ValueError("missing or invalid fold scores")
        losses = {}
        for arm in ("paired", "siamese", "forward", "mix21", "keep"):
            key = source + "/" + arm
            pred = None if arm == "keep" else triplets(data, arm)
            act = (np.zeros((9, len(folds), margin.shape[2]), dtype=int) if pred is None
                   else pred.argmax(2))
            row, loss = measure(act, margin, error)
            if pred is not None:
                right = (pred[:, :, 1] - pred[:, :, 2])*freq_diff > 0
                row["correct_order"] = (right & clear).sum((1, 2)).tolist()
            row["strata"] = {name: float(loss[:, mask].mean()) if mask.any() else None
                             for name, mask in masks.items()}
            methods[key], losses[arm], actions[key] = row, loss, act.tolist()
        for arm, ref in (("paired", "siamese"), ("paired", "forward"), ("mix21", "siamese"),
                         ("mix21", "forward"), ("siamese", "forward"), ("paired", "keep")):
            comp = contrast(losses[arm], losses[ref], folds, samples)
            comp["sensitivity"] = sensitivity(actions[source+"/"+arm], actions[source+"/"+ref],
                                               margin, error)
            comparisons[f"{source}/{arm}_minus_{ref}"] = comp
    return dict(primary=comparisons[cfg["primary"]], methods=methods, contrasts=comparisons,
                comparable=int(clear.sum()), counts={k: int(v.sum()) for k, v in masks.items()}), actions


def evaluate(out):
    def read(p):
        return json.loads(p.read_text())
    cfg = yaml.safe_load((out / "config.resolved.yaml").read_text())
    ref = Path(cfg["reference"])
    freeze, meta = read(out/"freeze.json"), read(out/"run.meta.json")
    inputs = {**freeze["hashes"], ref/"freeze.json": cfg["reference_freeze"],
              ref/"run.meta.json": cfg["reference_meta"], ref/"held_out.npz": cfg["reference_labels"]}
    for path, sha in inputs.items():
        if digest(Path(path)) != sha:
            raise ValueError(f"changed input {path}")
    if digest(out/"freeze.json") != meta["freeze"] or len(meta["fits"]) != 54:
        raise ValueError("missing training results or altered split")
    base = read(ref/"freeze.json")
    if any(freeze[k] != base[k] for k in ("folds", "eligible", "keep", "families")):
        raise ValueError("reference split mismatch")
    original = yaml.safe_load((ref/"config.resolved.yaml").read_text())
    for key in ("training", "historical", "development", "seeds", "partition", "epochs",
                "batch", "draws", "lr", "support", "neighbors", "targets", "band"):
        if cfg[key] != original[key]:
            raise ValueError(f"unequal {key}")
    if dict(original["model"], antisymmetric=False) != cfg["model"]:
        raise ValueError("unequal architecture")
    scores, ids, folds = assemble(out, cfg, freeze, meta)
    with np.load(ref/"held_out.npz") as z:
        np.testing.assert_array_equal(ids, z["ids"])
        np.testing.assert_array_equal(folds, z["folds"])
        np.testing.assert_array_equal(cfg["targets"], z["targets"])
        for source in ("idw", "known"):
            for arm in ("paired", "ranked"):
                key = f"{source}/30/{arm}"
                scores[key] = z[key]
        labels = {k: z[k] for k in ("margin", "error", "edges", "targets", "converged")}
    if not labels["converged"].all():
        raise ValueError("incomplete labels")
    metrics, actions = analyze(scores, labels, folds, cfg)
    fits = {**meta["fits"], **read(ref/"run.meta.json")["fits"]}
    metrics["fit_seconds"] = {k: sum(v["seconds"] for name, v in fits.items()
                                     if name.endswith("_"+k))
                              for k in ("forward", "siamese", "paired", "ranked")}
    np.savez_compressed(out/"held_out.npz", **scores, **labels, ids=ids, folds=folds)
    (out/"metrics.json").write_text(json.dumps(metrics, indent=2))
    (out/"results.json").write_text(json.dumps(actions))
    print(cfg["primary"], metrics["primary"])


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]))
