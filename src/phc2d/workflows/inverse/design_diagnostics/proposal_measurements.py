"""Sparse B8 MPB measurements for the frozen development proposals of EXP-INV-155."""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from time import perf_counter, time
import os
import sys

import numpy as np
import yaml

from .edit_direction import digest, verify
from .fresh_measurements import collect, load, save, solve
from .online_parent import read, write
from .screen_decisions import geometry

POLICIES = ("broad", "thin", "random", "average", "worst_seed")


def legacy(add, direction, slot):
    """Map add/remove and broad/thin to the original 143 children axis."""
    return (0 if add == (direction == 0) else 2) + 1 - slot


def schedule(old, new, cfg):
    for key in ("ids", "points", "sizes"):
        np.testing.assert_array_equal(old[key], new[key])
    banks = new["banks"]
    n, directions, count = banks.shape[:3]
    if (directions != 2 or len(set(old["ids"])) != n or old["k"].shape != (n, 8, 2)
            or not np.isfinite(old["k"]).all() or not np.isfinite(old["children"]).all()
            or any(len(np.unique(k, axis=0)) != 8 for k in old["k"])):
        raise ValueError("invalid panel")
    seen = {cell.tobytes() for row in old["cells"] for cell in row}
    selected = set()
    for policy in POLICIES:
        choice = new[policy]
        if (choice.shape != (n, 2) or choice.dtype.kind not in "iu"
                or np.any((choice < 0) | (choice >= count))):
            raise ValueError("invalid choice")
        for i, d in np.ndindex(choice.shape):
            selected.add((i, d, int(choice[i, d])))
    for i, d, s in np.ndindex(n, 2, 2):
        j = legacy(old["add"][i], d, s)
        np.testing.assert_array_equal(banks[i, d, s], old["cells"][i, j + 1])
        if new[POLICIES[s]][i, d] != s:
            raise ValueError("changed baseline")
    fresh = sorted(t for t in selected if t[2] >= 2)
    for task in fresh:
        i, d, _ = task
        mask = banks[task]
        delta = mask.astype(int) - old["cells"][i, 0]
        if (mask.tobytes() in seen or not np.isin(mask, (0, 1)).all()
                or abs(delta).sum() != old["sizes"][i] or delta.sum() != (1 - 2*d)*old["sizes"][i]):
            raise ValueError("duplicate or invalid new mask")
        seen.add(mask.tobytes())
    controls = cfg["controls"]
    if (len(controls) != 4 or {tuple(t[1:]) for t in controls} != set(np.ndindex(2, 2))
            or any(tuple(t) not in selected for t in controls)
            or len(fresh)*8 != cfg["budget"]["new_points"]
            or len(controls)*8 != cfg["budget"]["control_points"]):
        raise ValueError("invalid controls or point budget")
    order = np.random.default_rng(cfg["order_seed"]).permutation(fresh)
    return np.vstack([controls, order]), np.array(sorted(selected))


def freeze(config, out):
    cfg = yaml.safe_load(config.read_bytes())
    root = Path(cfg["source"])
    lock = root / "lock.json"
    previous = Path(cfg["observations"])
    verify({lock: cfg["proposal_sha256"], previous: cfg["observations_sha256"]})
    locks = read(lock)
    verify(locks)
    new, old = load(root / "proposals.npz"), load(previous)
    design = load(Path(yaml.safe_load((root / "config.resolved.yaml").read_bytes())["source"]))
    for key in design:
        np.testing.assert_array_equal(design[key], old[key])
    if (new["banks"].shape != (46, 2, 18, 64, 64) or old["children"].shape != (46, 4, 8, 2)
            or cfg["solver"] != dict(resolution=128, workers=4, max_difference=5e-6)):
        raise ValueError("wrong source or solver")
    tasks, selected = schedule(old, new, cfg)
    masks = new["banks"][tuple(selected.T)]
    flags, clean = geometry(masks[:, None], cfg["geometry"])
    out.mkdir(parents=True, exist_ok=False)
    resolved = out / "config.resolved.yaml"
    resolved.write_bytes(config.read_bytes())
    save(out / "design.npz", tasks=tasks, selected=selected, flags=flags[:, 0], clean=clean[:, 0])
    files = [resolved, out / "design.npz", lock, previous, Path(__file__)]
    files.extend(Path(__file__).with_name(f + ".py") for f in (
        "online_parent", "screen_decisions", "edit_direction", "fresh_measurements"))
    files.extend(Path("src/phc2d") / f for f in ("solvers/full_cell.py", "replay/generated_masks.py",
                                                "inverse/morphology.py"))
    locks.update({p.resolve().relative_to(Path.cwd()).as_posix(): digest(p) for p in files})
    verify(locks)
    write(out / "lock.json", locks)
    print("Prepared", len(selected), "unique children,", len(tasks), "tasks including controls.",
          "No MPB.", digest(out / "lock.json"))


def measure(out, old, new, cfg, tasks, sample):
    started = perf_counter()
    expected, _ = schedule(old, new, cfg)
    np.testing.assert_array_equal(tasks, expected)
    records = {}
    deadline = started + 60*cfg["budget"]["minutes"]

    def check():
        if (out / "STOP.json").exists() or (out / "PAUSE").exists():
            raise ValueError("stopped")
        if perf_counter() >= deadline:
            raise TimeoutError("local time budget")

    for pos, (i, d, s) in enumerate(tasks):
        check()
        reference = None
        if s < 2:
            j = legacy(old["add"][i], d, s)
            reference = old["children"][i, j], cfg["solver"]["max_difference"]
        path = out / f"raw_{i}_{d}_{s}.npz"
        records[path.name] = collect(path, new["banks"][i, d, s], old["k"][i], sample,
                                     points=np.arange(8), reference=reference, limit=8)
        check()
        print("Verified", pos + 1, "of", len(tasks), "seconds", round(perf_counter()-started, 2),
              flush=True)
    write(out / "costs.json", dict(records=records, seconds=perf_counter()-started,
                                   cpu=sum(v["cpu"] for v in records.values()), points=8*len(tasks)))
    return {(out / k).as_posix(): v["sha256"] for k, v in records.items()}


def run(out, pin):
    if (sys.platform != "linux" or Path(sys.prefix).name != "meep_env" or not __debug__
            or any(os.getenv(k) != "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
                                                 "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"))):
        raise RuntimeError("expected Ubuntu meep_env with single-threaded workers")
    if any((out / name).exists() for name in ("PAUSE", "STOP.json", "started.json", "done.json",
                                             "costs.json")) or any(out.glob("raw_*.npz")):
        raise ValueError("paused or existing measurement")
    lock = out / "lock.json"
    verify({lock: pin})
    locks = read(lock)
    verify(locks)
    cfg = yaml.safe_load((out / "config.resolved.yaml").read_bytes())
    new = load(Path(cfg["source"]) / "proposals.npz")
    old = load(Path(cfg["observations"]))
    design = load(out / "design.npz")
    start = out / "started.json"
    write(start, dict(pin=pin, pid=os.getpid(), time=time()))
    try:
        with ProcessPoolExecutor(max_workers=4, mp_context=get_context("spawn")) as pool:
            def sample(mask, query):
                return solve(pool, mask, query, cfg["solver"])

            raw = measure(out, old, new, cfg, design["tasks"], sample)
        locks.update(raw)
        locks[lock.as_posix()] = pin
        for path in (start, out / "costs.json"):
            locks[path.as_posix()] = digest(path)
        verify(locks)
        if (out / "STOP.json").exists() or (out / "PAUSE").exists():
            raise ValueError("stopped")
        write(out / "done.json", locks)
        print("PASS", digest(out / "done.json"))
    except Exception as exc:
        if not (out / "STOP.json").exists():
            write(out / "STOP.json", dict(error=str(exc)))
        raise


if __name__ == "__main__":
    action, directory, arg = sys.argv[1:]
    {"prepare": freeze, "measure": run}[action](Path(directory), Path(arg) if action == "prepare" else arg)
