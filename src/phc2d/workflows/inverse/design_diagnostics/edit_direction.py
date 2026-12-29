"""Measure the missing direction of a development-only, two-site editing design."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from multiprocessing import get_context
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from phc2d.inverse.local_edits import matched_boundaries
from .online_parent import read, solve_part, write


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def cross(parent, children, add, size):
    """Order parent, observed thin/broad and opposite thin/broad, at fixed area."""
    if parent.dtype != np.uint8 or not np.isin(parent, [0, 1]).all() or size not in (8, 16, 32):
        raise ValueError("invalid geometry or area")
    cells = [parent]
    for sign in (add, not add):
        pair = matched_boundaries(parent, size, add=sign)
        if not pair:
            raise ValueError("incomplete matched pair")
        for mask, _, _ in pair:
            diff = mask.astype(int)-parent
            if np.count_nonzero(diff) != size or diff.sum() != (size if sign else -size):
                raise ValueError("direction or area mismatch")
            cells.append(mask)
    cells = np.stack(cells)
    if len(np.unique(cells, axis=0)) != 5 or not np.array_equal(cells[1:3], children):
        raise ValueError("source pair mismatch")
    return cells


def design(out, cfg):
    root = Path(cfg["development"])
    locks = dict(cfg["locks"])
    files = [Path(__file__), Path(__file__).with_name("online_parent.py"), out/"config.resolved.yaml",
             Path("src/phc2d/inverse/local_edits.py"), Path("src/phc2d/solvers/full_cell.py"),
             Path("src/phc2d/replay/generated_masks.py")]
    locks.update({str(p.relative_to(Path.cwd()) if p.is_absolute() else p): digest(p) for p in files})
    verify(locks)
    q = dict(np.load(cfg["plan"]))
    bank = dict(np.load(root/"development.npz"))
    data = dict(np.load(root/"aligned_64.npz"))
    rows = read(root/"development.json")
    ids, plan, points = q["ids"], q["plan"], q["spread"]
    eligible = (data["split"] == "train") & data["converged"].all(1)
    np.testing.assert_array_equal(ids, np.flatnonzero(eligible))
    np.testing.assert_array_equal(q["targets"], np.tile([.76, .80], (46, 1)))
    np.testing.assert_array_equal(q["k"], data["k"].astype(np.float32))
    if len(ids) != 46 or plan.shape != (46, 52) or points.shape != (46, 8):
        raise ValueError("changed panel")
    cells, groups, signs, sizes, controls = [], [], [], [], {}
    for j, i in enumerate(ids):
        pair = rows[2*i:2*i+2]
        r, s = pair
        if (any(r[key] != s[key] for key in ("add", "pixels", "group", "parent_sha256"))
                or (r["arm"], s["arm"]) != ("thin", "broad") or r["group"] in groups
                or len(set(plan[j])) != 52 or len(set(points[j])) != 8
                or not set(points[j]) <= set(plan[j])):
            raise ValueError("invalid pair or queries")
        x = cross(bank["parents"][i], bank["children"][2*i:2*i+2], r["add"], r["pixels"])
        for mask, h in zip(x[:3], (r["parent_sha256"], r["sha256"], s["sha256"]), strict=True):
            if sha256(mask.tobytes()).hexdigest() != h:
                raise ValueError("mask digest changed")
        groups.append(r["group"])
        cells.append(x)
        signs.append(r["add"])
        sizes.append(r["pixels"])
        controls.setdefault((r["add"], r["pixels"]), j)
    if len(controls) != 6:
        raise ValueError("incomplete controls")
    omega = data["omega"][ids]
    ii = np.arange(len(ids))[:, None]
    np.testing.assert_array_equal(q["parent"], omega[ii, 0, plan])
    path = out/"design.npz"
    with path.open("xb") as f:
        np.savez_compressed(f, cells=cells, groups=groups, ids=ids, add=signs, sizes=sizes,
                            plan=plan, points=points, k=data["k"][points], targets=q["targets"],
                            parent=q["parent"], original=omega[ii, 1:, points].transpose(0, 2, 1, 3),
                            controls=list(controls.values()), edges=data["edges"][ids], error=data["error"][ids])
    locks[str(path)] = digest(path)
    write(out/"lock.json", locks)
    print("Locked", len(cells), "families", list(controls.values()))


def verify(locks):
    for path, h in locks.items():
        if digest(Path(path)) != h:
            raise ValueError(f"changed {path}")


def measure(out, cfg):
    start = perf_counter()
    locks = read(out/"lock.json")
    verify(locks)
    x = dict(np.load(out/"design.npz"))
    tasks = [(int(i), 2) for i in x["controls"]]+[(i, arm) for i in range(len(x["ids"])) for arm in (3, 4)]
    solver = cfg["solver"]
    if len(tasks)*8 > cfg["budget"]["max_points"] or solver["workers"] != 4:
        raise ValueError("point or worker budget")
    write(out/"started.json", dict(tasks=tasks, lock=digest(out/"lock.json")))
    costs, records = [], {}
    with ProcessPoolExecutor(4, mp_context=get_context("spawn")) as pool:
        for pos in range(0, len(tasks), 2):
            pair = tasks[pos:pos+2]
            started = perf_counter()
            jobs = [pool.submit(solve_part, x["cells"][i, arm], pts, solver["resolution"])
                    for i, arm in pair for pts in np.split(x["k"][i], 2)]
            results = [job.result() for job in jobs]
            wall = perf_counter()-started
            for j, (i, arm) in enumerate(pair):
                parts = results[2*j:2*j+2]
                y = np.vstack([p[0] for p in parts])
                if y.shape != (8, 10) or not np.isfinite(y).all() or (np.diff(y, axis=1) < -1e-7).any():
                    raise ValueError("invalid spectrum")
                diff = None
                if arm == 2:
                    diff = float(np.abs(y[:, 7:9]-x["original"][i, 1]).max())
                    if diff > solver["max_difference"]:
                        raise ValueError(f"control discrepancy {diff}")
                path = out/f"{i}_{arm}.npz"
                with path.open("xb") as f:
                    np.savez(f, bands=y, k=x["k"][i], mask=x["cells"][i, arm])
                records[path.name] = digest(path)
                costs.append(dict(index=i, arm=arm, difference=diff, cpu=sum(p[1] for p in parts),
                                  pair_wall=wall, metadata=[p[2] for p in parts]))
            print("Measured", len(costs), "of", len(tasks), "elapsed", round(perf_counter()-start, 2),
                  "control differences", [r["difference"] for r in costs[-2:]], flush=True)
    verify(locks)
    elapsed = perf_counter()-start
    write(out/"run.meta.json", dict(points=len(tasks)*8, seconds=elapsed, points_per_second=len(tasks)*8/elapsed,
                                    cpu=sum(r["cpu"] for r in costs), records=records, costs=costs))


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    {"design": design, "measure": measure}[sys.argv[2]](
        directory, yaml.safe_load((directory/"config.resolved.yaml").read_bytes()))
