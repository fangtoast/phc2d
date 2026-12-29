"""Audit edit ordering separately from selecting an edit over no change."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import yaml

from .generated_spectra import noise_contrast
from .spectral_replay import digest


def outcome(scores, labels):
    """Keep both target decisions within each parent, or select its generated target."""
    m = labels["margin"]
    if "target" in labels:
        rows = np.arange(len(m))
        scores = scores[rows, :, labels["target"]][..., None]
        m = m[..., None]
    if scores.shape != m.shape or m.shape[1] != 3 or not np.isfinite(scores).all():
        raise ValueError("expected three scores per request")
    actions = scores.argmax(1)
    selected = np.take_along_axis(m, actions[:, None], 1)[:, 0]
    loss = m.max(1) - selected
    valid = labels["converged"].all(1) if "converged" in labels else np.ones(len(m), bool)
    resolved = np.broadcast_to(valid[:, None], actions.shape)
    if not valid.any():
        raise ValueError("no valid families")
    wrong = (loss > 0) & resolved
    missed = wrong & (actions == 0)
    excess = wrong & (actions != 0) & (m[:, 0] == m.max(1))
    reversed_edits = wrong & ~missed & ~excess
    counts = {}
    for key, mask in (("missed_edit", missed), ("unnecessary_edit", excess),
                      ("reversed_edits", reversed_edits)):
        counts[key] = dict(count=int(mask.sum()), contribution=float(loss[mask].sum()/resolved.sum()))
    ordered = m[:, 1] - m[:, 2]
    sign = scores[:, 1] - scores[:, 2]
    comparable = (ordered != 0) & resolved
    if "error" in labels:
        comparable &= abs(ordered) > labels["error"][:, 1:].sum(1)[:, None]
    summary = dict(regret=float(loss[valid].mean()), valid=int(valid.sum()),
                   by_target=loss[valid].mean(0).tolist(), wrong=int(wrong.sum()),
                   parts=counts, comparable=int(comparable.sum()),
                   correct_order=int(((sign * ordered > 0) & comparable).sum()),
                   tied_predictions=int(((sign == 0) & comparable).sum()))
    if "status" in labels or "error" in labels:
        if "status" in labels:
            hit = (labels["status"] == "hit")[..., None]
            miss = (labels["status"] == "miss")[..., None]
            eligible = np.ones_like(resolved)
        else:
            hit = m > labels["error"][..., None]
            miss = m < -labels["error"][..., None]
            eligible = resolved
        success = np.take_along_axis(hit, actions[:, None], 1)[:, 0]
        summary.update(initial=int((hit[:, 0] & eligible).sum()),
                       retained=int((success & hit[:, 0] & eligible).sum()),
                       repairable=int((hit.any(1) & miss[:, 0] & eligible).sum()),
                       repaired=int((success & miss[:, 0] & eligible).sum()))
    return summary, actions, loss, valid


def compare(scores, labels, bootstrap):
    stats, actions, losses = {}, {}, {}
    for name, predictions in scores.items():
        stats[name], actions[name], losses[name], valid = outcome(predictions.mean(0), labels)
        stats[name]["seed_regret"] = [outcome(x, labels)[0]["regret"] for x in predictions]
    contrasts = {}
    for name in scores:
        condition, method = name.split("/")
        if method != "ranked":
            continue
        for other in ("paired", "forward", "siamese", "response"):
            key = f"{condition}/{other}"
            delta = losses[name] - losses[key]
            result = noise_contrast(delta.mean(1), labels["noise"], valid, **bootstrap)
            result.update(changed=int((actions[name][valid] != actions[key][valid]).sum()),
                          better=int((delta[valid] < 0).sum()), worse=int((delta[valid] > 0).sum()))
            contrasts[f"{condition}/ranked_minus_{other}"] = result
    return dict(methods=stats, contrasts=contrasts), {k: a.tolist() for k, a in actions.items()}


def diagnose(out, spec):
    """Explain the train/development gap and account for previously observed reversals."""
    root = Path(spec["ranking"])
    net = yaml.safe_load((root / "config.resolved.yaml").read_text())
    split = net["complete_train_families"]
    result = {}
    with np.load(out / "training_order.npz") as data:
        for group, section in [("training", slice(None, split)), ("development", slice(split, None))]:
            y = data["margin"][section, 1] - data["margin"][section, 2]
            result[group] = {}
            for arm in net["methods"]:
                scores = data[arm][:, section]
                diff = scores[:, :, 1] - scores[:, :, 2]
                result[group][arm] = dict(total=int((y != 0).sum()),
                                          correct=int((diff.mean(0)*y > 0).sum()),
                                          seed_correct=(diff*y > 0).sum((1, 2)).tolist(),
                                          median_absolute_gap=float(np.median(abs(diff.mean(0)))),
                                          truth_median=float(np.median(abs(y))))
    panel, condition, contrast = spec["primary"].split("/")
    cases = json.loads((Path(spec["spectrum"]) / "residual.json").read_text())["cases"]
    idx, cols = zip(*[(c["family"], net["targets"].index(c["frequency"])) for c in cases])
    with np.load(out / f"{panel}.npz") as data:
        best = data["margin"].argmax(1)
        np.testing.assert_array_equal(best[idx, cols], [c["best"] for c in cases])
        actions = {k: data[k].mean(0).argmax(1) for k in data if k.startswith(("known/", condition+"/"))}
        result["residual"] = {k: int((a[idx, cols] == best[idx, cols]).sum()) for k, a in actions.items()}
        b, a = [actions[condition+"/"+k] for k in contrast.split("_minus_")]
        result["changes"] = [
            dict(family=int(i), target=net["targets"][j], paired=int(a[i, j]),
                 ranked=int(b[i, j]), best=int(best[i, j]), margin=data["margin"][i, :, j].tolist(),
                 uncertainty=data["error"][i].tolist())
            for i, j in np.argwhere((a != b) & data["converged"].all(1)[:, None])
        ]
    return result


def evaluate(out):
    spec = yaml.safe_load((out / "config.resolved.yaml").read_text())
    meta = json.loads((out / "run.meta.json").read_text())
    if digest(out / "freeze.json") != meta["inputs"]:
        raise ValueError("input record changed")
    for path, value in json.loads((out / "freeze.json").read_text()).items():
        if digest(Path(path)) != value:
            raise ValueError(f"source changed: {path}")
    results, actions = {}, {}
    for name in spec["panels"]:
        with np.load(out / f"{name}.npz") as z:
            labels = {k: z[k] for k in z if "/" not in k}
            scores = {k: z[k] for k in z if "/" in k}
        results[name], actions[name] = compare(scores, labels, spec["bootstrap"])
        print(name, results[name]["contrasts"]["idw/ranked_minus_paired"], flush=True)
    (out / "diagnosis.json").write_text(json.dumps(diagnose(out, spec), indent=2))
    (out / "metrics.json").write_text(json.dumps(results, indent=2))
    (out / "results.json").write_text(json.dumps(actions))


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]))
