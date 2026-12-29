"""Compare IDW on child frequencies and on parent-relative shifts at the same sites."""
from datetime import datetime, timezone
from pathlib import Path
import sys

import numpy as np
import yaml

from .band_sampling import orbit_distances
from .online_parent import read, write
from .single_edit import evaluate
from .spectral_replay import digest


def estimate(parent, coordinates, slots, observed):
    """Predict at all parent sites, preserving both measured band frequencies exactly."""
    if (parent.shape != (52, 2) or coordinates.shape != (52, 2) or slots.shape != (8,)
            or len(np.unique(slots)) != 8 or slots.min() < 0 or slots.max() >= 52
            or observed.shape != (8, 2) or not all(np.isfinite(y).all()
                                                   for y in (parent, coordinates, observed))):
        raise ValueError("incomplete interpolation problem")
    missing = np.flatnonzero(~np.isin(np.arange(52), slots))
    d = orbit_distances(coordinates.astype(float))[missing][:, slots]
    if np.any(d <= 0):
        raise ValueError("duplicate orbit")
    w = d**-2
    w /= w.sum(1, keepdims=True)
    parent = parent.astype(float)
    observed = observed.astype(float)
    delta = observed-parent[slots]
    # Rounding at the last bit cannot make a convex average a new extremum.
    ordinary = np.clip(w @ observed, observed.min(0), observed.max(0))
    out = {}
    for name, fill in (("ordinary", ordinary), ("constant", parent[missing]+delta.mean(0)),
                       ("shift", parent[missing]+w @ delta)):
        y = parent.copy()
        y[slots], y[missing] = observed, fill
        out[name] = y
    return out


def decide(data, enabled, grid):
    n = len(enabled)
    parent = data["parent"].astype(float)
    t = data["targets"][:, 0]
    v = np.minimum(t-parent[:, :, 0].max(1), parent[:, :, 1].min(1)-t)
    plan, points = data["plan"], data["points"]
    if enabled.shape != (n, 2) or enabled.dtype.kind != "b" or (enabled & ~data["matched"][:, None]).any():
        raise ValueError("ineligible measurement")
    expected = (data["matched"] & ~data["skip"])[:, None] & (
        data["clean"][:, 1:] | (~data["clean"][:, 0] | (v <= 0))[:, None])
    np.testing.assert_array_equal(expected, enabled)
    scores = {k:np.column_stack([v, np.full((n, 2), -np.inf)])
              for k in ("direct", "ordinary", "constant", "shift")}
    rows, arms = np.where(enabled)
    columns = points[:, :, None] == plan[:, None, :]
    if not (columns.sum(2) == 1).all():
        raise ValueError("query outside parent sites")
    slots = columns.argmax(2)
    fill = {k:np.empty((len(rows), 52, 2)) for k in scores if k != "direct"}
    for j, (r, a) in enumerate(zip(rows, arms, strict=True)):
        y = data["values"][r, a].astype(float)
        pred = estimate(parent[r], grid[plan[r]], slots[r], y)
        for k, z in pred.items():
            fill[k][j] = z
        for k, z in dict(pred, direct=y).items():
            scores[k][r, a+1] = min(t[r]-z[:, 0].max(), z[:, 1].min()-t[r])
    np.testing.assert_array_equal(scores["direct"], scores["ordinary"])
    acts = {k:v.argmax(1) for k, v in scores.items()}
    return acts, dict(rows=rows, arms=arms, slots=slots, **fill)


def run(out):
    locked = {}

    def check(f, h=None):
        v = digest(f)
        if h is not None and v != h:
            raise ValueError(f"changed {f}")
        locked[str(f)] = v
        return f

    cfg = yaml.safe_load(check(out/"config.resolved.yaml").read_bytes())
    b8 = read(check(Path(cfg["previous"])/"lock.json", cfg["b8_lock"]))
    native = Path(cfg["native"])
    hashes = read(check(native/"plans.json", cfg["native_lock"]))
    grid = np.load(check(native/"k.npy", hashes["k.npy"])).astype(np.float32)
    for k in ("shift_interpolation", "band_sampling", "single_edit", "regret_sensitivity", "generated_spectra"):
        path = Path(__file__).with_name(k+".py")
        check(path, b8.get(str(path)))

    def source(seed, label):
        name, = [f for f in b8 if f.endswith(f"/{seed}_{label}.npz")]
        return check(Path(name), b8[name])

    cases, freeze = {}, {}
    for key in [*cfg["cohorts"], *map(str, cfg["seeds"])]:
        if key in cfg["cohorts"]:
            f = native/(key+".npz")
            x = dict(np.load(check(f, hashes[f.name])))
            enabled = x["count/both8"] > 0
            original = x["first/both8"]
        else:
            x = dict(np.load(source(key, "decisions")))
            with np.load(source(key, "gate")) as data:
                for k in ("matched", "noise", "clean", "plan", "points", "parent", "targets"):
                    np.testing.assert_array_equal(data[k], x[k])
                x["skip"] = data["skip"]
            with np.load(source(key, "actions")) as data:
                enabled = data["counts/skip_full"] > 0
                original = data["action/skip_full"]
        actions, pred = decide(x, enabled, grid)
        np.testing.assert_array_equal(actions["direct"], original)
        f = out/(key+".npz")
        with f.open("xb") as stream:
            np.savez_compressed(stream, **actions, noise=x["noise"], enabled=enabled)
        freeze[f.name] = digest(f)
        cases[key] = x, actions, pred
    write(out/"freeze.json", dict(utc=datetime.now(timezone.utc).isoformat(), files=freeze,
                                   inputs=locked.copy()))
    print("frozen", digest(out/"freeze.json"))
    native_ref = np.load(check(native/"actions.npz", cfg["native_actions"]))
    metrics = {}
    for key, (x, actions, pred) in cases.items():
        i, a = pred["rows"], pred["arms"]
        if key in cfg["cohorts"]:
            y = native_ref[key+"/values"][i, a]
            np.testing.assert_array_equal(y[:, :8], x["values"][i, a])
            truth = y[:, 8:]
            mask = x["points16"][i, 8:, None] == x["plan"][i, None, :]
            if not (mask.sum(2) == 1).all():
                raise ValueError("extra locations missing")
            slots = mask.argmax(2)
        else:
            with np.load(source(key, "grid")) as z:
                np.testing.assert_array_equal(z["k"], grid)
                np.testing.assert_array_equal(z["noise"], x["noise"])
                np.testing.assert_array_equal(z["matched"], x["matched"])
                omega = z["omega"]
                np.testing.assert_array_equal(x["parent"], omega[np.arange(len(x["plan"]))[:, None], 0, x["plan"]])
                np.testing.assert_array_equal(x["values"][i, a], omega[i[:, None], a[:, None]+1, x["points"][i]])
                slots = np.stack([np.setdiff1d(np.arange(52), s) for s in pred["slots"][i]])
                pts = np.take_along_axis(x["plan"][i], slots, axis=1)
                truth = omega[i[:, None], a[:, None]+1, pts]
                cost = 52+8*np.bincount(i, minlength=len(x["plan"]))
                metrics[key] = evaluate(dict(z), x["clean"], actions, {k:cost for k in actions}, cfg)
        if not np.isfinite(truth).all() or (slots[:, :, None] == pred["slots"][i, None, :]).any():
            raise ValueError("invalid evaluation sites")
        result = metrics.setdefault(key, {})
        result["sites"] = int(truth.shape[1])
        result["edits"] = len(i)
        result["mae"] = {k:float(np.abs(pred[k][np.arange(len(i))[:, None], slots]-truth).mean())
                         for k in ("ordinary", "constant", "shift")}
        result["changed"] = {k:np.flatnonzero(v != actions["direct"]).tolist() for k, v in actions.items()}
        print(key, result["mae"], result["changed"])
    verify = {**locked, **{str(out/name):h for name, h in freeze.items()}}
    if any(digest(Path(k)) != h for k, h in verify.items()):
        raise ValueError("changed inputs or actions")
    write(out/"metrics.json", metrics)
    write(out/"results.json", dict(metrics=digest(out/"metrics.json"), freeze=digest(out/"freeze.json"),
                                    inputs=locked, solver_calls=0))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
