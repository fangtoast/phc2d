"""EXP-INV-152. Compare perfect single-stage corrections on fixed B8 predictions."""
from __future__ import annotations

import csv
import json
import platform
import sys
from itertools import product
from pathlib import Path

import numpy as np
import yaml

from .generated_spectra import noise_contrast
from .spectral_decisions import read
from .spectral_replay import digest


def corrections(margin, radius, score, matched):
    """Actions are parent, thin, broad. Keep scores fixed for all perturbations."""
    if (margin.shape != radius.shape or margin.shape != score.shape or margin.shape[1] != 3
            or matched.shape != (len(margin),) or np.any(radius < 0)
            or not all(np.isfinite(x).all() for x in (margin, radius, score))):
        raise ValueError("invalid triplets")
    if np.any(np.ptp(margin[~matched], axis=1)):
        raise ValueError("unmatched edits must duplicate their parent")
    a = score.argmax(1)
    top = 1 + score[:, 1:].argmax(1)
    rows = np.arange(len(a))

    def values(m):
        parent, preferred = m[:, 0], m[rows, top]
        rank = np.where(a == 0, parent, m[:, 1:].max(1))
        gate = np.maximum(parent, preferred)
        return rank, gate

    chosen = margin[rows, a]
    rank, gate = values(margin)
    # For fixed parent and other edit the difference is monotone in
    # the preferred edit. Unmatched edits share the same physical parent.
    bounds = []
    for signs in product((-1, 1), repeat=3):
        r, g = values(margin + radius * signs)
        bounds.append(np.where(matched, r - g, 0.))
    return dict(action=a, preferred=top, regret=margin.max(1) - chosen,
                rank_gain=rank - chosen, gate_gain=gate - chosen, delta=rank - gate,
                lower=np.min(bounds, axis=0), upper=np.max(bounds, axis=0))


def generated_errors(cfg, seed, data):
    """Match stored 103 margins back to the 089/092 numerical errors."""
    first = seed == "20262381"
    root = Path(cfg["generated"])
    parents = Path(cfg["parents"])
    folder = root / seed
    rows = read(folder / "lock.json")["rows"]
    table = read((parents if first else parents / f"seed_{seed}") / "cumulative_23.json")
    ends = read((root if first else folder) / "block08/results.json")["endpoints"]
    children = {(x["index"], x["action"]): x for x in ends}
    triplets = []
    for i, row in enumerate(rows):
        parent, = [x for x in table[row["arm"]]["rows"] if x["lower_band"] == 8
                   and x["sha256"] == row["sha256"][0] and x["frequency"] == row["frequency"]
                   and x["noise_offset"] == row["noise_offset"]]
        triplets.append([parent] + [children[i, j] if row["matched"] else parent for j in (1, 2)])
    for field in ("margin", "converged", "status"):
        np.testing.assert_array_equal(data[field], [[x[field] for x in t] for t in triplets])
    for field, key in (("target", "target"), ("noise", "noise_offset")):
        np.testing.assert_array_equal(data[field], [x[key] for x in rows])
    return (np.array([[x["uncertainty"] for x in t] for t in triplets]),
            np.array([x["matched"] for x in rows]))


def panel(cfg, name, data):
    source = Path(cfg["source"])
    full = data["converged"].all(1)
    if name.startswith("generated_"):
        seed = name.split("_")[1]
        errors, matched = generated_errors(cfg, seed, data)
        ref = read(source / "generated.json")[seed]["methods"]
        return (data["margin"], errors, data["noise"], full, matched,
                np.arange(len(full)), data["target"], ref, None)
    report = read(source / "metrics.json")[name]
    np.testing.assert_array_equal(report["targets"], cfg["targets"])
    row, target = np.indices((len(full), 2)).reshape(2, -1)
    f = np.asarray(cfg["targets"])[target, None]
    edges = data["edges"][row]
    margin = np.minimum(f - edges[..., 0], edges[..., 1] - f)
    return (margin, data["error"][row], row, full[row], np.ones(len(row), bool),
            row, target, report["policies"], read(source / "results.json")[name])


def analyze(cfg, name, data):
    m, e, group, valid, matched, row, target, ref, actions = panel(cfg, name, data)
    stats = {}
    detail = dict(group=group, valid=valid, matched=matched, row=row, target=target)
    detail = {k: v.tolist() for k, v in detail.items()}
    detail["methods"] = {}
    for fit, model, anchor in product(("original", "refit"), ("forward", "siamese", "response"),
                                      ("idw", "learned", "known")):
        key = f"{fit}/{model}/{anchor}"
        scores = data[key].mean(0)[row, :, target]
        result = corrections(m, e, scores, matched)
        if actions is not None:
            np.testing.assert_array_equal(result["action"], np.ravel(actions[key]))
        means = {k: float(result[k][valid].mean()) for k in ("regret", "rank_gain", "gate_gain")}
        np.testing.assert_allclose(means["regret"], ref[key]["regret"], rtol=0, atol=1e-14)
        bounds = {k: noise_contrast(result[k], group, valid, seed=cfg["seed"], draws=cfg["draws"])
                  for k in ("delta", "lower", "upper")}
        stats[key] = dict(**means, **bounds)
        detail["methods"][key] = {k: v.tolist() for k, v in result.items()}
    return dict(requests=len(m), complete=int(valid.sum()), unmatched=int((~matched).sum()),
                methods=stats), detail


def run(config, out):
    cfg = yaml.safe_load(config.read_bytes())
    for name, expected in cfg["hashes"].items():
        base, tail = name.split("/", 1)
        if digest(Path(cfg[base]) / tail) != expected:
            raise ValueError(f"changed archive {name}")
    metrics, details = {}, {}
    for name in ("086_B8", "102_B8", "generated_20262381", "generated_20262382"):
        with np.load(Path(cfg["source"]) / f"{name}.npz") as data:
            metrics[name], details[name] = analyze(cfg, name, data)
    out.mkdir(exist_ok=True, parents=True)
    (out / "config.resolved.yaml").write_bytes(config.read_bytes())
    meta = dict(experiment_id=cfg["experiment_id"], platform=platform.platform(),
                python=sys.version, numpy=np.__version__, command=sys.argv,
                script=digest(Path(__file__)), config=digest(config))
    for name, obj in (("metrics", metrics), ("results", details), ("run.meta", meta)):
        (out / f"{name}.json").write_text(json.dumps(obj, allow_nan=False, indent=2), encoding="utf8")
    with (out / "history.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(["panel", "method", "regret", "rank_gain", "gate_gain", "delta",
                         "lo", "hi", "stress_lo", "stress_hi"])
        for name, panel_stats in metrics.items():
            for key, v in panel_stats["methods"].items():
                writer.writerow([name, key, v["regret"], v["rank_gain"], v["gate_gain"],
                                 v["delta"]["delta"], *v["delta"]["interval"],
                                 v["lower"]["interval"][0], v["upper"]["interval"][1]])
            print(name, panel_stats["complete"], "complete,", panel_stats["unmatched"], "unmatched")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
