"""Frozen parent acquisition and child placement for the fresh 154 panel."""
from pathlib import Path
from time import perf_counter
import csv
import sys

import numpy as np
import yaml

from phc2d.replay.sparse_parent import parent_grid
from .band_sampling import BandSampler
from .child_locations import choose
from .direction_transfer import combine
from .edit_direction import digest, verify
from .fixed_history import no_feedback
from .online_parent import read, write
from .query_budget import interpolate
from .sampling_transfer import score_archive
from .spectral_replay import support_index


def inputs(cfg):
    """Load the historical parent prior and the exact two sets of 3 x 3 checkpoints."""
    locks = dict(cfg["locks"])
    geometry = Path(cfg["geometry"]) / "geometry_lock.json"
    locks[geometry.as_posix()] = cfg["geometry_sha256"]
    verify(locks)
    verify(read(geometry))
    root, old = Path(cfg["development"]), Path(cfg["archive"])
    freeze = read(Path(cfg["history"]))
    previous = read(old / "freeze.json")
    for path in (root / "network.json", old / "k.npy", old / "choices.npy"):
        locks[path.as_posix()] = previous[path.as_posix()]
    train = (root / "pairs.npz").as_posix()
    locks[train] = freeze["hashes"][train]
    verify(locks)
    net = read(root / "network.json")
    for fit in cfg["fits"]:
        prefix = "" if fit == "original" else "refit_"
        for method in cfg["methods"]:
            for seed in net["seeds"]:
                name = (root / f"{prefix}{method}_{seed}.npz").as_posix()
                locks[name] = previous[name]
    if len({k for k in locks if k.startswith(root.as_posix()+"/")}) != 20:
        raise ValueError("expected 18 checkpoints, architecture and training data")
    verify(locks)
    with np.load(train) as z:
        keep = np.array(freeze["keep"])
        if keep.min() < 0 or keep.max() >= int(z["h"]):
            raise ValueError("invalid history indices")
        history = z["omega"][keep[z["band"][keep] == 7], 0]
        k = z["k"]
    if history.shape != (57, 2076, 2) or net["targets"] != cfg["targets"][8]:
        raise ValueError("wrong B8 history or targets")
    solve_k = np.load(old / "k.npy")
    np.testing.assert_array_equal(k, solve_k.astype(k.dtype))
    return locks, net, k, solve_k, history


def samplers(cfg, k, history):
    settings = yaml.safe_load(Path(cfg["sampler"]).read_bytes())["acquisition"]
    support = support_index(k, parent_grid(9, boundary=True))
    settings = dict(settings, extra=24)
    active = BandSampler(k, support, history, settings)
    kernel = BandSampler(k, support, np.zeros((2, len(k), 2)), settings)
    if len(active.base) != 44 or settings["batch"] != 8:
        raise ValueError("unexpected initial support or increment")
    return active, kernel, no_feedback(active), active.reps[active.fixed["historical"]]


def acquire(controls, observe):
    """Share identical parent solves. Each arm sees only the IDs it asks for."""
    active, kernel, blind, fixed = controls
    bank, rounds, plans, values = {}, [], {}, {}

    def fetch(ids):
        if len(set(ids)) != len(ids):
            raise ValueError("repeated location in a single request")
        fresh = np.array([int(j) for j in ids if j not in bank], dtype=int)
        if fresh.size:
            y = np.asarray(observe(fresh.copy()), dtype=np.float32)
            if y.shape != (len(fresh), 2) or not np.isfinite(y).all():
                raise ValueError("invalid parent frequencies")
            bank.update(zip(fresh, y, strict=True))
            rounds.append(fresh.tolist())
        return np.stack([bank[j] for j in ids])

    for arm, sampler in (("adaptive", active), ("kernel", kernel)):
        plans[arm] = sampler.query("adaptive", fetch)[0]
    plans.update(blind=blind, fixed=fixed)
    for arm, ids in plans.items():
        if len(ids) != 68 or len(set(ids)) != 68 or not np.array_equal(ids[:44], plans["adaptive"][:44]):
            raise ValueError("invalid query path")
        values[arm] = fetch(ids)
    if len(bank) > 44 + 4*24:
        raise ValueError("exceeded parent budget")
    return plans, values, rounds


def child_locations(k, ids, values, budget):
    """Only historical adaptive measurements 1 to 52 may guide edit placement."""
    n, size = len(ids), budget["parent"]
    prefix, obs = ids[:, :size], values[:, :size]
    loc = choose(obs, k[prefix], np.zeros((1, n, 2, size, 2)), "spread", budget)[0]
    np.testing.assert_array_equal(loc[:, 0], loc[:, 1])
    return np.take_along_axis(prefix, loc[:, 0], axis=1)


def assemble(records, cfg, k):
    plans, observations = {}, {}
    for arm in cfg["arms"]:
        for size in cfg["prefixes"]:
            key = arm + str(size)
            plans[key] = np.stack([item[0][arm][:size] for item in records])
            observations[key] = np.stack([item[1][arm][:size] for item in records])
    children = child_locations(k, plans["adaptive52"], observations["adaptive52"], cfg["queries"])
    return plans, observations, children


def scores(cfg, active, net, masks, k, plans, observations):
    import torch

    if (torch.cuda.device_count() != 1 or cfg["budget"]["device"] not in torch.cuda.get_device_name()):
        raise RuntimeError("expected the designated GPU")
    torch.set_num_threads(cfg["budget"]["threads"])
    if masks.shape != (32, 3, 64, 64) or set(plans) != set(observations):
        raise ValueError("expected 32 original triplets")
    with torch.no_grad():
        estimates = {key: interpolate(active, ids, observations[key], k) for key, ids in plans.items()}
        # score_archive consults its reference only for the omitted full-grid condition.
        raw = score_archive(cfg, net, cfg, masks, 8, k, estimates, Path(cfg["controls"])/"102_B8.npz")
    return {key: v.mean(0) for key, v in raw.items()}


def regression(cfg, controls, k, net, device):
    """Only the already opened 102 panel supplies parent and child observations here."""
    root = Path(cfg["archive"])
    with np.load(root / "aligned.npz") as z:
        omega = z["omega"]
    records = [acquire(controls, lambda ids: row[ids]) for row in omega[:, 0]]
    plans, measured, points = assemble(records, cfg, k)
    path = Path(cfg["controls"])
    with np.load(path / "102_B8.npz") as old, np.load(path / "fixed_102_B8.npz") as fixed:
        for arm in cfg["arms"]:
            for n in cfg["prefixes"]:
                key = arm + str(n)
                if arm in ("adaptive", "kernel"):
                    ix, y = old["plan/"+key], old["values/"+key]
                else:
                    pre = "blind_" if arm == "blind" else ""
                    ix, y = fixed[pre+"plan"][:, :n], fixed[pre+"values"][:, :n]
                np.testing.assert_array_equal(plans[key], ix)
                np.testing.assert_array_equal(measured[key], y)
        print("PASS 256 parent paths and observations", flush=True)
        delta = None
        if device:
            masks = np.load(root / "choices.npy").reshape(32, 3, 64, 64)
            pred = scores(cfg, controls[0], net, masks, k, plans, measured)
            if len(pred) != 48:
                raise ValueError("missing control comparisons")
            delta = {}
            for name, y in pred.items():
                ref = (fixed[name] if name in fixed else old["scores/"+name])[0]
                np.testing.assert_allclose(y, ref, rtol=0, atol=cfg["max_score_error"])
                np.testing.assert_array_equal(y.argmax(1), ref.argmax(1))
                delta[name] = float(np.max(abs(y-ref)))
            print("PASS 48 ensemble score arrays, max difference", max(delta.values()), flush=True)
    with np.load(Path(cfg["children"]) / "102_B8_plans.npz") as z:
        np.testing.assert_array_equal(points, z["points/original/siamese/spread"][0, :, 0])
    original = np.stack([omega[i, 1:][:, p] for i, p in enumerate(points)])
    direction = Path(cfg["direction"])
    with np.load(direction / "transfer.npz") as z:
        np.testing.assert_array_equal(z["original"], original)
        np.testing.assert_array_equal(z["parent"], measured["adaptive52"])
        np.testing.assert_array_equal(z["points"], points)
        actions, values, *_ = combine(z, z["ids"], z["reverse"])
    with np.load(Path(cfg["children"]) / "102_B8_actions.npz") as z:
        np.testing.assert_array_equal(actions["original"], z["direct/original/siamese/spread"][0])
    with (direction / "history.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    for name, action in actions.items():
        np.testing.assert_array_equal(action.ravel(), [int(r[name]) for r in rows])
        np.testing.assert_array_equal(values[name].ravel(), [float(r["margin_"+name]) for r in rows])
    unique = [sum(map(len, record[2])) for record in records]
    print("PASS 32 child plans and 640 policy choices. Parent union", sum(unique))
    return dict(panel="102_B8", parent_points=unique, child_points=points.tolist(),
                ensemble_max_error=delta, actions_checked=sum(x.size for x in actions.values()))


def preflight(config, out, device):
    start = perf_counter()
    cfg = yaml.safe_load(config.read_bytes())
    locks, net, k, solve_k, history = inputs(cfg)
    controls = samplers(cfg, k, history)
    report = regression(cfg, controls, k, net, device)
    if not device:
        return
    out.mkdir(exist_ok=False, parents=True)
    with (out / "config.resolved.yaml").open("xb") as f:
        f.write(config.read_bytes())
    with (out / "prior.npz").open("xb") as f:
        np.savez_compressed(f, k=k, solve_k=solve_k, history=history, blind=controls[2], fixed=controls[3])
    write(out / "regression.json", dict(**report, seconds=perf_counter()-start))
    files = [out / "config.resolved.yaml", out / "prior.npz", out / "regression.json"]
    files += [Path(__file__).with_name(name + ".py") for name in (
        "fresh_acquisition", "band_sampling", "fixed_history", "query_budget", "sampling_transfer",
        "edit_pairs", "child_locations", "child_measurements", "direction_transfer", "direction_scores", "spectral_replay")]
    files.append(Path("src/phc2d/replay/sparse_parent.py"))
    files += [Path("src/phc2d/models/band") / name for name in ("edit_response.py", "sparse_spectrum.py")]
    for f in files:
        locks[f.resolve().relative_to(Path.cwd()).as_posix()] = digest(f)
    verify(locks)
    write(out / "acquisition_lock.json", locks)
    print("Preflight, no 154 measurements", digest(out / "acquisition_lock.json"))


if __name__ == "__main__":
    preflight(Path(sys.argv[1]), Path(sys.argv[2]), "--cpu-only" not in sys.argv[3:])
