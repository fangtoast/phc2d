"""Stress fixed-action regret contrasts under archived numerical error estimates."""
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .generated_spectra import noise_contrast
from .online_parent import read, write
from .spectral_replay import digest


def envelope(margin, error, actions, weights):
    """Combine coefficients before perturbing any selected margin, including interactions."""
    if (margin.ndim != 2 or margin.shape != error.shape or margin.shape[1] != 3
            or not np.isfinite(margin).all() or not np.isfinite(error).all()
            or (error < 0).any() or not weights or sum(weights.values()) != 0):
        raise ValueError("invalid reference or contrast")
    rows = np.arange(len(margin))
    coeff = np.zeros_like(margin, dtype=float)
    for key, weight in weights.items():
        chosen = actions[key]
        if (chosen.shape != rows.shape or chosen.dtype.kind not in 'iu'
                or not np.isin(chosen, [0, 1, 2]).all()):
            raise ValueError("invalid action")
        coeff[rows, chosen] -= weight
    return (coeff * margin).sum(1), (abs(coeff) * error).sum(1), (coeff != 0).any(1)


def summarize(delta, radius, active, noise, complete, bootstrap):
    ok = active & complete
    negative = int(((delta + radius < 0) & ok).sum())
    positive = int(((delta - radius > 0) & ok).sum())
    stats = [noise_contrast(d, noise, complete, **bootstrap)
             for d in (delta - radius, delta, delta + radius)]
    return dict(lower=stats[0], nominal=stats[1], upper=stats[2],
                active=int(ok.sum()), excluded_active=int((active & ~complete).sum()),
                negative=negative, positive=positive, ambiguous=int(ok.sum()) - positive - negative)


def panel(cfg, seed, checked):
    src = cfg["sources"]
    ref = Path(src["feedback"]["folder"]) / f"{seed}_reference.npz"
    lock = Path(src["allocation"]["folder"]) / "lock.json"
    hashes = read(checked(lock, cfg["reference_lock"]))
    with np.load(checked(ref, hashes[ref.as_posix()])) as z:
        data = {k: z[k] for k in ["margin", "error", "noise", "matched", "converged"]}
    complete = data["converged"].all(1)
    noise = data["noise"]
    if (data["margin"].shape != (256, 3) or data["converged"].shape != (256, 3)
            or not np.array_equal(np.sort(noise), np.repeat(np.arange(64), 4))):
        raise ValueError("unexpected B8 panel")
    actions = {}
    for key, source in src.items():
        folder = Path(source["folder"])
        name = f"{seed}_actions.npz"
        idx = read(checked(folder / "decisions.json", source["actions"]))
        result = read(checked(folder / "metrics.json", source["metrics"]))[str(seed)]
        with np.load(checked(folder / name, idx[name if key == "screen" else str(seed)])) as a:
            for label in source["methods"]:
                action = a[label]
                if (action[~data["matched"]] != 0).any():
                    raise ValueError("edited unmatched parent")
                m = data["margin"]
                regret = m.max(1) - m[np.arange(len(m)), action]
                np.testing.assert_allclose(regret[complete].mean(), result["methods"][label]["regret"],
                                           rtol=0, atol=1e-14)
                actions[label] = action
    for label in ("screen_positive", "adaptive/spread"):
        np.testing.assert_array_equal(actions[label], actions["balanced"])
    return data, actions


def run(out):
    start = perf_counter()
    inputs = {}

    def checked(path, expected=None):
        value = digest(path)
        if expected is not None and value != expected:
            raise ValueError(f"changed input: {path}")
        inputs[path.as_posix()] = value
        return path

    cfg = yaml.safe_load(checked(out / "config.resolved.yaml").read_text())
    checked(Path(__file__))
    panels = {seed: panel(cfg, seed, checked) for seed in cfg["seeds"]}
    write(out / "lock.json", inputs)
    metrics, artifacts = {}, {}
    for seed, (data, actions) in panels.items():
        complete = data["converged"].all(1)
        result = dict(complete=int(complete.sum()), comparisons={})
        for name, weights in cfg["contrasts"].items():
            values = envelope(data["margin"], data["error"], actions, weights)
            result["comparisons"][name] = summarize(*values, data["noise"], complete, cfg["bootstrap"])
        metrics[str(seed)] = result
        raw = out / f"{seed}.npz"
        with raw.open("xb") as stream:
            np.savez_compressed(stream, **data, **actions)
        artifacts[raw.name] = digest(raw)
    write(out / "metrics.json", metrics)
    write(out / "results.json", dict(seconds=perf_counter()-start, artifacts=artifacts,
                                     metrics=digest(out / "metrics.json"), solver_calls=0))
    print("PASS", len(metrics), "panels", len(cfg["contrasts"]), "contrasts per panel")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
