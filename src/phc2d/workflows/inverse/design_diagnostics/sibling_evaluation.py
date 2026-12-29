"""Reassemble held-out family scores and compare sibling losses on identical folds."""
import json
import sys
from pathlib import Path

import numpy as np
import yaml

from .edit_pairs import paired_regret
from .order_outcomes import outcome
from .spectral_replay import digest


def assemble(out, cfg, freeze, meta):
    ids = np.array(freeze["eligible"])
    held = np.concatenate([row["valid"] for row in freeze["folds"]])
    if not np.array_equal(np.sort(held), ids) or len(set(ids)) != len(ids):
        raise ValueError("held-out families must occur exactly once")
    order = np.argsort(held)
    folds = np.concatenate([np.full(len(row["valid"]), i) for i, row in enumerate(freeze["folds"])])
    scores = {}
    for arm in cfg["arms"]:
        for size in cfg["partition"]["sizes"]:
            rows = {"known": [], "idw": []}
            for seed in cfg["seeds"]:
                parts = {key: [] for key in rows}
                for i, split in enumerate(freeze["folds"]):
                    train = split["train"][str(size)]
                    if (len(set(train)) != size or set(train) & set(split["valid"])
                            or not set(train).issubset(ids)):
                        raise ValueError("invalid training family set")
                    name = f"f{i}_{size}_{seed}_{arm}"
                    for ext, tag in (("pt", "weights"), ("npz", "scores")):
                        if digest(out / f"{name}.{ext}") != meta["fits"][name][tag]:
                            raise ValueError(f"{name} {tag} changed")
                    with np.load(out / f"{name}.npz") as f:
                        np.testing.assert_array_equal(f["valid"], split["valid"])
                        for key in parts:
                            parts[key].append(f[key])
                for key in parts:
                    rows[key].append(np.concatenate(parts[key])[order])
            for key in rows:
                scores[f"{key}/{size}/{arm}"] = np.stack(rows[key])
    return scores, ids, folds[order]


def contrast(m, a, b, folds, **bootstrap):
    paired = paired_regret(m, a, b, np.ones(len(m), bool), **bootstrap)
    def chosen(x):
        return np.take_along_axis(m, x[:, None], axis=1)[:, 0]
    delta = chosen(b) - chosen(a)
    paired.update(changed=int((a != b).sum()), better=int((delta < 0).sum()),
                  worse=int((delta > 0).sum()), per_fold=[float(delta[folds == i].mean())
                                                        for i in np.unique(folds)])
    return paired


def summarize(scores, labels, folds, cfg):
    methods, actions, contrasts = {}, {}, {}
    for method, values in scores.items():
        row, act, _, _ = outcome(values.mean(0), labels)
        row["seed_regrets"] = [outcome(v, labels)[0]["regret"] for v in values]
        methods[method], actions[method] = row, act
    for method, acts in actions.items():
        condition, size, arm = method.split("/")
        refs = []
        if arm != "paired":
            refs.append((f"{condition}/{size}/paired", method + "_minus_paired"))
        small = str(min(cfg["partition"]["sizes"]))
        if size != small:
            refs.append((f"{condition}/{small}/{arm}", method + "_minus_" + small))
        for ref, key in refs:
            contrasts[key] = contrast(labels["margin"], acts, actions[ref], folds, **cfg["bootstrap"])
    return dict(methods=methods, contrasts=contrasts), {k: a.tolist() for k, a in actions.items()}


def evaluate(out):
    cfg = yaml.safe_load((out / "config.resolved.yaml").read_text())
    freeze = json.loads((out / "freeze.json").read_text())
    meta = json.loads((out / "run.meta.json").read_text())
    if digest(out / "freeze.json") != meta["freeze"]:
        raise ValueError("fold lock changed")
    for path, sha in freeze["hashes"].items():
        if digest(Path(path)) != sha:
            raise ValueError(f"input changed: {path}")
    scores, ids, folds = assemble(out, cfg, freeze, meta)
    with np.load(Path(cfg["development"]) / "aligned_64.npz") as z:
        expected = (z["split"] == "train") & z["converged"].all(1)
        np.testing.assert_array_equal(ids, np.flatnonzero(expected))
        edges, freq = z["edges"][ids], np.asarray(cfg["targets"])
        margin = np.minimum(freq - edges[..., :1], edges[..., 1:] - freq)
        labels = dict(margin=margin, error=z["error"][ids], converged=z["converged"][ids])
        w = z["omega"][ids].astype(float)
        grid = np.minimum(freq - w[..., 0].max(2)[..., None], w[..., 1].min(2)[..., None] - freq)
    metrics, actions = summarize(scores, labels, folds, cfg)
    metrics["primary"] = metrics["contrasts"][cfg["primary"]]
    metrics["grid_order_changes"] = int(((grid[:, 1]-grid[:, 2])*(margin[:, 1]-margin[:, 2]) < 0).sum())
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2))
    (out / "results.json").write_text(json.dumps(actions))
    np.savez_compressed(out / "held_out.npz", **scores, **labels, ids=ids, edges=edges, folds=folds,
                        grid=grid, targets=freq)
    print(cfg["primary"], metrics["primary"])


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]))
