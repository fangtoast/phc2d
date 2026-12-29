"""One bounded batch of the frozen 154 reference. Never score a partial panel."""
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter, time

import numpy as np
import yaml

from .dense_direction import allowance
from .fresh_comparisons import models
from .fresh_reference import digest, load, read, reference, schedule, settings, verify, write


REFERENCE = "50aea92ceb0ed89da3c940faf3cd596aa3e44f7dfa8f0c720f89ee96cc5923b5"


def active(folder):
    if (folder / "PAUSE").exists() or (folder / "STOP.json").exists():
        raise ValueError("stopped")


def plan(out):
    active(out)
    lock = out / "lock.json"
    if digest(lock) != REFERENCE:
        raise ValueError("wrong reference plan")
    verify(read(lock))
    cfg = yaml.safe_load((out / "config.resolved.yaml").read_bytes())
    root, base, roster, masks, prior = settings(cfg)
    active(root)
    blocks = schedule(roster, cfg)
    if blocks != read(out / "schedule.json"):
        raise ValueError("changed schedule")
    return cfg, root, blocks, masks, prior["solve_k"], base


def stage_locks(root, expected):
    """Check each predecessor and that its file hashes survive every subsequent phase."""
    prior = root / "lock.json"
    locks = read(prior)
    for stage, names in (
        ("parents", ["parents_cost.json"]),
        ("predict", ["predictions.npz"]),
        ("children", ["children_cost.json"]),
        ("decide", ["decisions.npz", "costs.json"]),
    ):
        start = root / f"{stage}_start.json"
        if read(start)["pin"] != digest(prior):
            raise ValueError("wrong phase predecessor")
        locks[prior.as_posix()] = digest(prior)
        locks[start.as_posix()] = digest(start)
        prior = root / f"{stage}_done.json"
        done = read(prior)
        if not locks.items() <= done.items() or any((root / f).as_posix() not in done for f in names):
            raise ValueError("incomplete measurement chain")
        locks = done
    locks[prior.as_posix()] = expected
    verify(locks)
    return locks


def tag(entry):
    return f"cell_{entry['family']}_{entry['arm']}"


def guard_measurements(root, base, blocks, masks, k, locks):
    predictions = load(root / "predictions.npz")
    models(base, predictions)
    if predictions["child_ids"].shape != (32, 8):
        raise ValueError("missing child plan")
    choices = load(root / "decisions.npz")
    costs = read(root / "costs.json")
    names = "original opposite broad thin directed reverse add remove shared all_four".split()
    if set(costs) != set(names):
        raise ValueError("incomplete direct policies")
    counts = np.bincount([e["family"] for block in blocks for e in block], minlength=32)
    original = choices["action/original"]
    for name in costs:
        a = choices["action/" + name]
        if (a.shape != (32, 2) or a.dtype.kind not in "iu" or (a < 0).any()
                or (a >= counts[:, None]).any() or (name == "original" and (a >= 3).any())
                or not np.array_equal(a[counts == 3], original[counts == 3])):
            raise ValueError("unavailable or incomplete direct decision")
    for block in blocks:
        for e in block:
            path = root / (tag(e) + ".npz")
            if path.as_posix() not in locks:
                raise ValueError("unlocked observation")
            z = load(path)
            ids = z["ids"]
            if e["arm"] == 0:
                if not 68 <= len(ids) <= 140:
                    raise ValueError("invalid parent observation count")
            else:
                np.testing.assert_array_equal(ids, predictions["child_ids"][e["family"]])
            if (ids.ndim != 1 or ids.dtype.kind not in "iu" or len(set(ids)) != len(ids)
                    or ids.min() < 0 or ids.max() >= len(k) or z["bands"].shape != (len(ids), 10)
                    or not np.isfinite(z["bands"]).all()):
                raise ValueError("invalid sparse observations")
            np.testing.assert_array_equal(z["mask"], masks[e["index"]])
            np.testing.assert_array_equal(z["k"], k[ids])


def prepare(out):
    _, root, blocks, *_ = plan(out)
    if list(root.glob("*_start.json")):
        raise ValueError("prepare before sparse observations")
    path = out / "runner.json"
    write(path, dict(reference=REFERENCE, source=digest(Path(__file__)),
                     sizes=[len(block) for block in blocks]))
    print("Prepared. No MPB.", digest(path))


def binding(out, runner_pin, decision_pin):
    cfg, root, blocks, masks, k, base = plan(out)
    runner = out / "runner.json"
    if (digest(runner) != runner_pin or read(runner) != dict(
            reference=REFERENCE, source=digest(Path(__file__)), sizes=[len(b) for b in blocks])):
        raise ValueError("changed runner")
    locks = stage_locks(root, decision_pin)
    guard_measurements(root, base, blocks, masks, k, locks)
    return cfg, root, blocks, masks, locks


def bind(out, runner_pin, decision_pin):
    binding(out, runner_pin, decision_pin)
    dest = out / "bound.json"
    write(dest, dict(runner=runner_pin, decision=decision_pin))
    print("Bound to frozen decisions. No MPB.", digest(dest))


def inspect(out, root, entry, masks, cfg):
    z = load(root / (tag(entry) + ".npz"))
    return reference(out / tag(entry), masks[entry["index"]], z["k"], z["bands"][:, 7:9], cfg)


def audit(out, pin, blocks, budget, inspect_cell=None):
    """Validate a contiguous prefix. An unfinished batch is visible but cannot be restarted."""
    active(out)
    pending = {p.name for pattern in ("check_*", "start_*", "done_*") for p in out.glob(pattern + ".json")}
    spent, completed, verified, rows = 0., 0, 0, []
    for number, block in enumerate(blocks):
        start, done = out / f"start_{number}.json", out / f"done_{number}.json"
        if start.name not in pending:
            break
        pending.remove(start.name)
        first = read(start)
        if first["pin"] != pin or first["spent"] != spent:
            raise ValueError("changed start")
        current = []
        for entry in block:
            name = tag(entry)
            path = out / f"check_{name}.json"
            if path.name not in pending:
                break
            pending.remove(path.name)
            row = read(path)
            if row["input"] != entry or not 0 < row["seconds"] <= 60 * budget["per_mask_minutes"]:
                raise ValueError("changed input or time")
            verify({(out / name / f).as_posix(): h for f, h in row["output"]["hashes"].items()})
            if inspect_cell is not None and inspect_cell(entry) != row["output"]:
                raise ValueError("changed raw spectrum or summary")
            spent += row["seconds"]
            current.append(row)
            verified += 1
        if done.name not in pending:
            break
        pending.remove(done.name)
        if len(current) != len(block) or read(done) != dict(pin=pin, spent=spent, rows=current):
            raise ValueError("incomplete batch")
        completed += 1
        rows.extend(current)
    if pending or spent > 60 * budget["local_minutes"]:
        raise ValueError("unexpected records or over budget")
    return rows, dict(batches=completed, verified=verified, seconds=spent,
                      complete=completed == len(blocks) and len(rows) == budget["max_new"])


def solve(out, entry, mask, seconds, cfg):
    """Keep the 102 resolution and finite-grid protocol, including the check frequency."""
    name = tag(entry)
    path, dest = out / (name + ".npy"), out / name
    if dest.exists():
        raise ValueError("existing spectrum")
    with path.open("xb") as f:
        np.save(f, mask)
    solver = cfg["solver"]
    cmd = ["timeout", "-k", "10s", f"{seconds}s", sys.executable, "-u", "-m",
           "phc2d.replay.generated_masks", "refine", "--mask", str(path), "--output", str(dest),
           "--lower-band", str(solver["lower_band"]), "--frequency", str(solver["frequency"]),
           "--base-resolution", str(solver["base_resolution"]), "--resolution-levels",
           *map(str, solver["resolution_levels"]), "--grid-sides", *map(str, solver["grid_sides"]),
           "--fine-sampling-gate", "--parallel-grids", "--k-workers", str(cfg["budget"]["k_workers"])]
    with (out / (name + ".log")).open("x") as f:
        subprocess.run(cmd, check=True, stdout=f, stderr=subprocess.STDOUT)


def start(out, pin, number, context, state):
    cfg, root, blocks, masks, locks = context
    if (number != state["batches"] or number not in range(len(blocks))
            or (out / f"start_{number}.json").exists()):
        raise ValueError("wrong batch or already started")
    budget = cfg["budget"]
    spent = state["seconds"]
    allowance(spent, budget)
    active(out)
    active(root)
    for entry in blocks[number]:
        if any((out / (tag(entry) + suffix)).exists() for suffix in ("", ".npy", ".log")):
            raise ValueError("existing output")
    write(out / f"start_{number}.json", dict(pin=pin, spent=spent, pid=os.getpid(), time=time()))
    rows = []
    try:
        for entry in blocks[number]:
            active(out)
            active(root)
            if digest(out / "bound.json") != pin:
                raise ValueError("changed binding")
            verify(locks)
            seconds = allowance(spent, budget)
            print("Starting", number, tag(entry), flush=True)
            tick = perf_counter()
            solve(out, entry, masks[entry["index"]], seconds, cfg)
            result = inspect(out, root, entry, masks, cfg)
            elapsed = perf_counter() - tick
            spent += elapsed
            if not 0 < elapsed <= 60 * budget["per_mask_minutes"] or spent > 60 * budget["local_minutes"]:
                raise TimeoutError("dense budget exceeded")
            row = dict(input=entry, output=result, seconds=elapsed)
            write(out / f"check_{tag(entry)}.json", row)
            rows.append(row)
            print("Verified", tag(entry), spent, flush=True)
        verify(locks)
        write(out / f"done_{number}.json", dict(pin=pin, spent=spent, rows=rows))
        print("PASS batch", number, len(rows), "cells")
    except BaseException as exc:
        if not (out / "STOP.json").exists():
            write(out / "STOP.json", dict(batch=number, reason=repr(exc), time=time()))
        raise


def reconcile(out, pin, deep):
    bound = out / "bound.json"
    if digest(bound) != pin:
        raise ValueError("wrong binding")
    ids = read(bound)
    context = binding(out, ids["runner"], ids["decision"])
    cfg, root, blocks, masks, locks = context
    locks[bound.as_posix()] = pin
    locks[(out / "runner.json").as_posix()] = ids["runner"]
    locks[Path(__file__).as_posix()] = digest(Path(__file__))
    locks[(out / "lock.json").as_posix()] = REFERENCE
    locks.update(read(out / "lock.json"))

    def check(entry):
        return inspect(out, root, entry, masks, cfg)

    rows, state = audit(out, pin, blocks, cfg["budget"], check if deep else None)
    return context, rows, state


if __name__ == "__main__":
    if sys.platform != "linux" or Path(sys.prefix).name != "meep_env" or not __debug__:
        raise RuntimeError("expected Ubuntu meep_env")
    mode, out = sys.argv[1], Path(sys.argv[2])
    if mode == "prepare":
        prepare(out)
    elif mode == "bind":
        bind(out, sys.argv[3], sys.argv[4])
    elif mode in ("audit", "deep", "start"):
        pin = sys.argv[3]
        context, _, state = reconcile(out, pin, mode == "deep")
        print(state, flush=True)
        if mode == "start":
            start(out, pin, int(sys.argv[4]), context, state)
    else:
        raise ValueError("unknown command")
