"""Matched three-model comparisons across disjoint triplets of new training seeds."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import numpy as np
import yaml

from .sibling_evaluation import assemble
from .spectral_replay import digest


def decisions(paired, ranked):
    """Stack decisions in group-major order, then rotate the singleton seed."""
    if paired.shape != ranked.shape or paired.shape[0] != 9 or paired.shape[2] != 3:
        raise ValueError("expected nine matched seeds and three actions")
    if not (np.isfinite(paired).all() and np.isfinite(ranked).all()):
        raise ValueError("nonfinite scores")
    by_arm = {k: [] for k in ("paired", "ranked", "mix21", "mix12", "staged")}
    for group in np.arange(9).reshape(3, 3):
        a, b = paired[group], ranked[group]
        for i in range(3):
            other = np.arange(3) != i
            gate = a[other].mean(0).argmax(1)
            order = b[i, :, 1:].argmax(1) + 1
            by_arm["staged"].append(np.where(gate == 0, 0, order))
            by_arm["paired"].append(a.mean(0).argmax(1))
            by_arm["ranked"].append(b.mean(0).argmax(1))
            for name, many, one in (("mix21", a, b), ("mix12", b, a)):
                mean = np.concatenate((many[other], one[i:i+1])).mean(0)
                by_arm[name].append(mean.argmax(1))
    return {k: np.stack(v) for k, v in by_arm.items()}


def measure(actions, margin, error):
    """Return losses by assignment, family and target. Never pool scores across assignments."""
    families = np.arange(len(margin))[None, :, None]
    freq = np.arange(margin.shape[2])[None, None, :]
    selected = margin[families, actions, freq]
    loss = margin.max(1)[None] - selected
    initial = margin[:, 0] > error[:, :1]
    miss = margin[:, 0] < -error[:, :1]
    repairable = miss & (margin > error[..., None]).any(1)
    success = selected > error[families, actions]
    report = dict(regret=float(loss.mean()), by_target=loss.mean((0, 1)).tolist(),
                  by_assignment=loss.mean((1, 2)).tolist(), initial=int(initial.sum()),
                  repairable=int(repairable.sum()),
                  retained=(success & initial).sum((1, 2)).tolist(),
                  repaired=(success & repairable).sum((1, 2)).tolist())
    return report, loss


def contrast(loss, control, folds, samples):
    delta = loss - control
    family = delta.mean((0, 2))
    by_group = delta.reshape(3, 3, *delta.shape[1:]).mean((1, 2, 3))
    ci = np.quantile(family[samples].mean(1), [.025, .975])
    return dict(difference=float(family.mean()), interval=ci.tolist(),
                by_group=by_group.tolist(), by_assignment=delta.mean((1, 2)).tolist(),
                by_target=delta.mean((0, 1)).tolist(),
                by_fold=[float(family[folds == i].mean()) for i in np.unique(folds)],
                priority=bool(ci[1] < 0 and np.all(by_group < 0)))


def sensitivity(candidate, control, margin, error):
    """Conditional envelope when each margin varies within its solver tolerance."""
    candidate, control = np.asarray(candidate), np.asarray(control)
    # Repeated selection of the same action shares the same physical outcome.
    coeff = np.stack([((control == i).mean(0) - (candidate == i).mean(0))
                      for i in range(margin.shape[1])], axis=1)
    delta = float((coeff*margin).sum(1).mean())
    radius = float((np.abs(coeff)*error[..., None]).sum(1).mean())
    return dict(lower=delta-radius, upper=delta+radius, radius=radius,
                mean_changed=float((candidate != control).sum((1, 2)).mean()))


def analyze(scores, labels, folds, cfg):
    rng = np.random.default_rng(cfg["bootstrap"]["seed"])
    samples = rng.integers(len(folds), size=(cfg["bootstrap"]["draws"], len(folds)))
    methods, contrasts, actions = {}, {}, {}
    for source in ("idw", "known"):
        prefix = source + "/30/"
        arms = decisions(scores[prefix+"paired"], scores[prefix+"ranked"])
        losses = {}
        for arm, choices in arms.items():
            key = source + "/" + arm
            actions[key] = choices.tolist()
            methods[key], losses[arm] = measure(choices, labels["margin"], labels["error"])
        for arm in ("mix21", "mix12", "staged", "ranked"):
            contrasts[f"{source}/{arm}_minus_paired"] = contrast(
                losses[arm], losses["paired"], folds, samples)
        contrasts[f"{source}/mix21_minus_staged"] = contrast(
            losses["mix21"], losses["staged"], folds, samples)
    primary = contrasts[cfg["primary"]]
    envelope = sensitivity(actions["idw/mix21"], actions["idw/paired"], labels["margin"], labels["error"])
    return dict(primary=primary, sensitivity=envelope, methods=methods, contrasts=contrasts), actions


def evaluate(out):
    cfg = yaml.safe_load((out / "config.resolved.yaml").read_text())
    freeze = json.loads((out / "freeze.json").read_text())
    meta = json.loads((out / "run.meta.json").read_text())
    base = Path(cfg["reference"])
    expected = {**freeze["hashes"], str(base / "freeze.json"): cfg["reference_freeze"],
                str(base / "held_out.npz"): cfg["reference_labels"]}
    for path, sha in expected.items():
        if digest(Path(path)) != sha:
            raise ValueError(f"changed input {path}")
    prior = json.loads((base / "freeze.json").read_text())
    original = yaml.safe_load((base / "config.resolved.yaml").read_text())
    if (len(set(cfg["seeds"])) != 9 or set(cfg["seeds"]) & set(original["seeds"])
            or len(meta["fits"]) != 54 or digest(out / "freeze.json") != meta["freeze"]):
        raise ValueError("invalid seeds, training inventory or lock")
    if freeze["keep"] != prior["keep"]:
        raise ValueError("historical examples changed")
    for x, y in zip(freeze["folds"], prior["folds"], strict=True):
        if x["valid"] != y["valid"] or x["train"]["30"] != y["train"]["30"]:
            raise ValueError("reference partition changed")
    scores, ids, folds = assemble(out, cfg, freeze, meta)
    with np.load(base / "held_out.npz") as z:
        np.testing.assert_array_equal(ids, z["ids"])
        np.testing.assert_array_equal(folds, z["folds"])
        np.testing.assert_array_equal(cfg["targets"], z["targets"])
        labels = {k: z[k] for k in ("margin", "error", "edges", "targets", "converged")}
    if not labels["converged"].all():
        raise ValueError("incomplete reference solution")
    metrics, actions = analyze(scores, labels, folds, cfg)
    np.savez_compressed(out / "held_out.npz", **scores, **labels, ids=ids, folds=folds)
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2))
    (out / "results.json").write_text(json.dumps(actions))
    print(cfg["primary"], metrics["primary"])


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]))
