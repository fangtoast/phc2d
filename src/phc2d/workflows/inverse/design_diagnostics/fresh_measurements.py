"""Two-stage local sparse MPB measurements on the locked 154 panel."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from multiprocessing import get_context
from pathlib import Path
from time import perf_counter, time
import os
import sys

import numpy as np
import yaml

from .direction_transfer import combine
from .edit_direction import digest, verify
from .fresh_acquisition import acquire, assemble, samplers, scores
from .online_parent import read, solve_part, write
from .screen_decisions import geometry


def save(path, **arrays):
    with path.open("xb") as f:
        np.savez_compressed(f, **arrays)


def load(path):
    with np.load(path) as data:
        return dict(data)


def inputs(cfg):
    previous = Path(cfg["acquisition"])
    path = previous / "acquisition_lock.json"
    if digest(path) != cfg["acquisition_sha256"]:
        raise ValueError("changed acquisition lock")
    verify(read(path))
    base = yaml.safe_load((previous / "config.resolved.yaml").read_bytes())
    root = Path(base["geometry"])
    pin = root / "geometry_lock.json"
    if digest(pin) != base["geometry_sha256"]:
        raise ValueError("changed geometry lock")
    verify(read(pin))
    roster, cells = read(root / "roster.json"), np.load(root / "choices.npy")
    hashes = [sha256(x.tobytes()).hexdigest() for x in cells]
    if (len(roster) != 32 or cells.shape != (156, 64, 64) or len(set(hashes)) != 156
            or hashes != [h for r in roster for h in r["sha256"]]
            or [i for i, r in enumerate(roster) if r["count"] != 5] != [16, 22]):
        raise ValueError("unexpected fresh geometry")
    return base, roster, cells, load(previous / "prior.npz")


def freeze(config, out):
    cfg = yaml.safe_load(config.read_bytes())
    base, roster, cells, prior = inputs(cfg)
    old = load(Path(base["direction"]) / "transfer.npz")
    ids = np.array(cfg["controls"])
    if (len(ids) != 4 or len(set(ids)) * 8 != cfg["budget"]["control_points_per_phase"]
            or not np.all((0 <= ids) & (ids < 32))):
        raise ValueError("wrong control budget")
    # Shared order for the parent phase and all available edits. No outcome filtering.
    order = np.random.default_rng(cfg["order_seed"]).permutation(len(roster))
    flags, clean = geometry(cells[:, None], cfg["geometry"])
    np.testing.assert_array_equal(prior["solve_k"].astype(np.float32), prior["k"])
    out.mkdir(parents=True, exist_ok=False)
    (out / "config.resolved.yaml").write_bytes(config.read_bytes())
    save(out / "design.npz", order=order, clean=clean[:, 0], flags=flags[:, 0],
         control_ids=old["points"][ids], control_masks=old["masks"][ids, :2],
         control_values=np.stack([old["anchors"][ids], old["original"][ids, 0]], axis=1))
    files = [out / "config.resolved.yaml", out / "design.npz", Path(__file__)]
    files.extend(Path(__file__).with_name(f + ".py") for f in ("online_parent", "screen_decisions",
                                                                 "edit_direction"))
    files.extend(Path("src/phc2d") / f for f in ("solvers/full_cell.py", "replay/generated_masks.py",
                                                "inverse/morphology.py"))
    locks = {p.resolve().relative_to(Path.cwd()).as_posix(): digest(p) for p in files}
    write(out / "lock.json", locks)
    print("Prepared 32 parents, 124 children. No MPB.", digest(out / "lock.json"))


def solve(pool, mask, points, solver):
    parts = np.array_split(points, min(len(points), solver["workers"]))
    jobs = [pool.submit(solve_part, mask, p, solver["resolution"]) for p in parts]
    blocks = [job.result() for job in jobs]
    bands = np.vstack([item[0] for item in blocks])
    cpu = sum(item[1] for item in blocks)
    meta = blocks[0][2]
    expected = {"grid_sha256": sha256(mask.tobytes()).hexdigest(), "resolution": 128,
                "mesh_size": 3, "polarization": "TE", "num_bands": 10, "band_guard_count": 4,
                "epsilon_material": 8.9, "epsilon_air": 1., "eigensolver_tolerance": 1e-7}
    if (any(meta.get(key) != val for key, val in expected.items())
            or not np.isfinite(cpu) or cpu < 0 or not np.isfinite(bands).all()
            or any(m != meta or y.shape != (len(p), 10)
                   for (y, _, m), p in zip(blocks, parts, strict=True))
            or np.any(np.diff(bands, axis=1) < -1e-7)):
        raise ValueError("invalid physical measurement")
    return bands, cpu, meta


def collect(path, mask, k, sample, *, controls=None, points=None, reference=None, limit):
    """Keep the actual observations in order, before any mirroring or interpolation."""
    ids, chunks, elapsed, cpu, meta = [], [], [], [], {}

    def observe(request):
        start = perf_counter()
        if (not len(request) or len(set(request).union(ids)) != len(ids) + len(request)
                or len(ids) + len(request) > limit or min(request) < 0 or max(request) >= len(k)):
            raise ValueError("invalid, repeated or excess locations")
        y, seconds, info = sample(mask, k[request])
        if meta and info != meta:
            raise ValueError("inconsistent solver")
        meta.update(info)
        ids.extend(map(int, request))
        chunks.append(y)
        elapsed.append(perf_counter() - start)
        cpu.append(seconds)
        return y[:, 7:9].astype(np.float32)

    difference = None
    if controls is not None:
        acquire(controls, observe)
    else:
        values = observe(points)
        if reference is not None:
            difference = float(np.max(np.abs(values - reference[0])))
    save(path, ids=ids, k=k[ids], bands=np.vstack(chunks), cpu=cpu, wall=elapsed,
         sizes=[len(c) for c in chunks], mask=mask)
    if difference is not None and (not np.isfinite(difference) or difference > reference[1]):
        raise ValueError(f"control point discrepancy {path.name} {difference}")
    return dict(points=len(ids), cpu=sum(cpu), seconds=sum(elapsed), solver=meta,
                max_control_error=difference, sha256=digest(path))


def parent_record(record, mask, solve_k, controls):
    """Regenerate all four trajectories without exposing any unrequested location."""
    ids, bands = record["ids"], record["bands"]
    np.testing.assert_array_equal(record["mask"], mask)
    np.testing.assert_array_equal(record["k"], solve_k[ids])
    if len(ids) != len(bands) or sum(record["sizes"]) != len(ids):
        raise ValueError("inconsistent parent record")
    cursor = 0

    def observe(query):
        nonlocal cursor
        start = cursor
        cursor += len(query)
        np.testing.assert_array_equal(query, ids[start:cursor])
        return bands[start:cursor, 7:9]

    result = acquire(controls, observe)
    np.testing.assert_array_equal([len(r) for r in result[2]], record["sizes"])
    if cursor != len(ids):
        raise ValueError("unconsumed data")
    return result


def measure(stage, out, cfg, base, roster, cells, prior, design):
    """Run a single phase. Its completion record is required by the next phase."""
    started = perf_counter()
    parent = stage == "parents"
    frozen = None if parent else load(out / "predictions.npz")["child_ids"]
    controls = samplers(base, prior["k"], prior["history"]) if parent else None
    budget = cfg["budget"][stage]
    k = prior["solve_k"]
    records = {}
    points = 0
    with ProcessPoolExecutor(max_workers=4, mp_context=get_context("spawn")) as pool:
        def sample(mask, query):
            if (out / "STOP.json").exists() or perf_counter() - started > 60 * budget["minutes"]:
                raise RuntimeError("local phase stopped or timed out")
            return solve(pool, mask, query, cfg["solver"])

        j = 0 if parent else 1
        for n, q in enumerate(design["control_ids"]):
            path = out / f"control_{stage}_{n}.npz"
            ref = design["control_values"][n, j], cfg["solver"]["max_difference"]
            records[path.name] = collect(path, design["control_masks"][n, j], k, sample,
                                         points=q, reference=ref, limit=8)
        for i in design["order"]:
            row = roster[i]
            for arm in ([0] if parent else range(1, row["count"])):
                path = out / f"cell_{i}_{arm}.npz"
                limit = min(140 if parent else 8, budget["max_points"]-points)
                rec = collect(path, cells[row["first"]+arm], k, sample, controls=controls,
                              points=None if parent else frozen[i], limit=limit)
                points += rec["points"]
                records[path.name] = rec
                if perf_counter() - started > 60 * budget["minutes"]:
                    raise TimeoutError("local phase budget exceeded")
            print(stage, int(i), "cumulative points", points, flush=True)
    if (not parent and points != 992) or len(records) != (36 if parent else 128):
        raise ValueError("incomplete phase")
    write(out / f"{stage}_cost.json", dict(records=records, new_points=points, control_points=32,
                                           wall=perf_counter()-started))
    return [out / name for name in records] + [out / f"{stage}_cost.json"]


def predict(out, base, roster, cells, prior):
    k = prior["k"]
    controls = samplers(base, k, prior["history"])
    np.testing.assert_array_equal(controls[2], prior["blind"])
    np.testing.assert_array_equal(controls[3], prior["fixed"])
    records, masks = [], []
    for i, r in enumerate(roster):
        first = r["first"]
        masks.append(cells[first:first+3])
        records.append(parent_record(load(out / f"cell_{i}_0.npz"), cells[first], prior["solve_k"], controls))
    ids, values, child = assemble(records, base, k)
    net = read(Path(base["development"]) / "network.json")
    estimates = scores(base, controls[0], net, np.stack(masks), k, ids, values)
    if len(estimates) != 48 or any(y.shape != (32, 3, 2) or not np.isfinite(y).all()
                                   for y in estimates.values()):
        raise ValueError("missing control scores")
    arrays = {"child_ids": child}
    for prefix, mapping in (("plan", ids), ("values", values), ("score", estimates)):
        arrays.update({f"{prefix}/{key}": val for key, val in mapping.items()})
    arrays.update({f"action/{key}": v.argmax(1) for key, v in estimates.items()})
    save(out / "predictions.npz", **arrays)
    return [out / "predictions.npz"]


def decide(out, base, roster, cells, prior):
    pred = load(out / "predictions.npz")
    original, reverse, available = [], [], []
    for i, r in enumerate(roster):
        obs = []
        for arm in range(1, r["count"]):
            record = load(out / f"cell_{i}_{arm}.npz")
            np.testing.assert_array_equal(record["mask"], cells[r["first"]+arm])
            np.testing.assert_array_equal(record["ids"], pred["child_ids"][i])
            np.testing.assert_array_equal(record["k"], prior["solve_k"][record["ids"]])
            obs.append(record["bands"][:, 7:9])
        original.append(obs[:2])
        if len(obs) == 4:
            available.append(i)
            reverse.append(obs[2:])
    b = dict(parent=pred["values/adaptive52"], original=np.array(original),
             targets=np.tile(base["targets"][8], (len(roster), 1)), add=np.array([r["add"] for r in roster]))
    actions, values, costs, _, _ = combine(b, available, np.array(reverse))
    for name, choice in actions.items():
        if np.any((choice < 0) | (choice >= np.array([r["count"] for r in roster])[:, None])):
            raise ValueError("selected missing option")
    save(out / "decisions.npz", **{f"action/{k}": v for k, v in actions.items()},
         **{f"margin/{k}": v for k, v in values.items()})
    write(out / "costs.json", costs)
    return [out / "decisions.npz", out / "costs.json"]


def run(stage, out, pin):
    phases = ["parents", "predict", "children", "decide"]
    position = phases.index(stage)
    if sys.platform != "linux" or Path(sys.prefix).name != "meep_env":
        raise RuntimeError("expected Ubuntu meep_env")
    if (out / "STOP.json").exists():
        raise ValueError("stopped")
    checkpoint = out / ("lock.json" if not position else phases[position-1] + "_done.json")
    if digest(checkpoint) != pin:
        raise ValueError("wrong predecessor digest")
    locks = read(checkpoint)
    verify(locks)
    required = ["design.npz", "config.resolved.yaml"]
    for previous in phases[:position]:
        required.append(previous + "_start.json")
    if any((out / name).as_posix() not in locks for name in required):
        raise ValueError("incomplete chain")
    cfg = yaml.safe_load((out / "config.resolved.yaml").read_bytes())
    base, roster, cells, prior = inputs(cfg)
    design = load(out / "design.npz")
    start = out / f"{stage}_start.json"
    write(start, dict(pin=pin, pid=os.getpid(), time=time()))
    locks[start.as_posix()] = digest(start)
    try:
        if stage in ("parents", "children"):
            artifacts = measure(stage, out, cfg, base, roster, cells, prior, design)
        elif stage == "predict":
            artifacts = predict(out, base, roster, cells, prior)
        else:
            artifacts = decide(out, base, roster, cells, prior)
        locks[checkpoint.as_posix()] = pin
        verify(locks)
        if (out / "STOP.json").exists():
            raise ValueError("stopped")
        for path in artifacts:
            locks[path.as_posix()] = digest(path)
        done = out / f"{stage}_done.json"
        write(done, locks)
        print("PASS", stage, digest(done))
    except Exception as exc:
        if not (out / "STOP.json").exists():
            write(out / "STOP.json", dict(stage=stage, error=str(exc)))
        raise


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        freeze(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        run(sys.argv[1], Path(sys.argv[2]), sys.argv[3])
