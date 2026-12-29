"""Freeze dense B8 coverage and validate spectra independently of action scores."""
from pathlib import Path
import sys

import numpy as np
import yaml

from phc2d.data.full_cell_grid import build_full_bz_grid
from phc2d.physics.bz_gap_refinement import propose_gap_extrema_refinement_points
from phc2d.replay.generated_masks import gap_record
from .edit_pairs import child_endpoint
from .fresh_measurements import digest, inputs, load, read, verify, write


def schedule(roster, cfg):
    """Measure each structure exactly once, retaining whole families in the same batch."""
    size = cfg["budget"]["families_per_batch"]
    counts = [r["count"] for r in roster]
    if (len(roster) != 32 or [i for i, c in enumerate(counts) if c == 3] != [16, 22]
            or set(counts) != {3, 5} or sum(counts) != cfg["budget"]["max_new"]
            or [r["first"] for r in roster] != np.cumsum([0] + counts[:-1]).tolist()
            or size != 2):
        raise ValueError("changed coverage or batching")
    order = np.random.default_rng(cfg["order_seed"]).permutation(len(roster)).tolist()
    blocks = []
    for offset in range(0, len(order), size):
        entries = []
        for i in order[offset:offset + size]:
            row = roster[i]
            for a in range(row["count"]):
                entries.append(dict(family=i, arm=a, index=row["first"]+a, sha256=row["sha256"][a]))
        blocks.append(entries)
    if len({e["sha256"] for block in blocks for e in block}) != sum(counts):
        raise ValueError("duplicate scheduled mask")
    return blocks


def trace(points, bands):
    """Reconstruct the grids and the four local refinements in the raw file."""
    if (points.shape != (len(bands), 2) or bands.shape != (len(points), 10)
            or not np.isfinite(points).all() or not np.isfinite(bands).all()):
        raise ValueError("invalid raw spectrum")
    records, cursor = [], 0
    for side, step in ((9, None), (17, None), (25, None), (None, 1/50), (None, 1/100),
                       (33, None), (None, 1/100), (None, 1/200)):
        if side:
            expected = build_full_bz_grid(side)[0]
            if side == 25:
                expected = np.vstack([expected, [[0, 0], [-.5, 0], [0, -.5], [-.5, -.5]]])
        else:
            expected = propose_gap_extrema_refinement_points(
                points[:cursor], bands[:cursor], step=step,
                lower_band_min_one_based=8, lower_band_max_one_based=8)
        np.testing.assert_array_equal(points[cursor:cursor + len(expected)], expected)
        cursor += len(expected)
        records.append(gap_record(bands[:cursor], 8, .76))
    if cursor != len(points):
        raise ValueError("unexpected extra locations")
    return records


def reference(folder, mask, k, observed, cfg):
    """Check all sparse observations, both resolution shards and the numerical gate."""
    ident = read(folder / "identity.json")
    if (any(ident.get(key) != value for key, value in cfg["solver"].items())
            or ident.get("epsilon_material", 8.9) != 8.9 or ident["shape"] != [64, 64]):
        raise ValueError("unexpected reference solver")
    report = read(folder / "refinement.json")
    if any(report[key] != ident[key] for key in ("lower_band", "frequency", "tolerance")):
        raise ValueError("changed reference target")
    raw = load(folder / "refined_spectrum.npz")
    points = raw["k_points"]
    rows = trace(points, raw["bands"])
    if report["sampled_grids_and_refinement"] != rows:
        raise ValueError("stored sampling history differs from raw spectrum")
    y, edges, error, ok = child_endpoint(folder, mask, k, 8)
    if (not len(k) or k.shape != (len(k), 2) or y.shape != (len(k), 2)
            or observed.shape != y.shape or not np.isfinite(observed).all()
            or len(np.unique(k, axis=0)) != len(k)):
        raise ValueError("invalid sparse coordinates or values")
    diff = float(np.abs(y.astype(float) - observed).max())
    if diff > cfg["same_point_tolerance"]:
        raise ValueError("sparse/dense discrepancy")
    last = rows[-1]
    extrema = points[[last["lower_edge_k_index"], last["upper_edge_k_index"]]]
    levels = [last]
    files = ["identity.json", "refinement.json", "refined_spectrum.npz"]
    for level in (160, 192):
        head = f"resolution_{level}/identity.json"
        data = f"resolution_{level}/shards/candidate.npy"
        files.extend([head, data])
        info = read(folder / head)
        solver = dict(resolution=level, polarization="TE", num_bands=10, band_guard_count=4,
                      mesh_size=3, epsilon_air=1., epsilon_material=8.9, eigensolver_tolerance=1e-7)
        if (any(info["solver"].get(key) != val for key, val in solver.items())
                or info["mask_sha256"] != ident["mask_sha256"]
                or not np.array_equal(info["k_points"], extrema)):
            raise ValueError("resolution identity mismatch")
        high = np.load(folder / data)
        if high.shape != (2, 10) or not np.isfinite(high).all():
            raise ValueError("invalid resolution shard")
        levels.append(dict(lower_edge_frequency=float(high[0, 7]), upper_edge_frequency=float(high[1, 8])))

    def change(sequence):
        values = np.array([[r["lower_edge_frequency"], r["upper_edge_frequency"]] for r in sequence])
        return float(np.abs(np.diff(values, axis=0)).max())

    sampling = change(rows[-4:])
    resolution = change(levels)
    if (levels != report["resolution_edges"] or sampling != report["sampling_error"]
            or resolution != report["resolution_error"] or error != sampling + resolution
            or ok != (max(sampling, resolution) <= cfg["solver"]["tolerance"])
            or report["target_hit"] != (ok and last["target_margin"] > error)):
        raise ValueError("inconsistent convergence or margin")
    return dict(edges=list(edges), error=error, converged=ok, sampling=sampling,
                resolution=resolution, max_difference=diff, checked=len(k), points=len(points)+4,
                hashes={name: digest(folder / name) for name in files})


def regression(base, grid, cfg):
    """Use only the 96 archived 102 spectra. No new 154 data or solver access."""
    from hashlib import sha256

    root = Path(base["archive"])
    old = load(root / "aligned.npz")
    np.testing.assert_array_equal(old["k"], grid)
    masks = np.load(root / "choices.npy").reshape(32, 3, 64, 64)
    lookup = {sha256(mask.tobytes()).hexdigest(): (i, a)
              for i, row in enumerate(masks) for a, mask in enumerate(row)}
    reports = {}
    for part in ("parents0", "parents1", "children0", "children1", "children2", "children3"):
        for path in sorted((root / part / "mpb/out").glob("cell_*")):
            i, a = lookup.pop(read(path / "identity.json")["mask_sha256"])
            rec = reference(path, masks[i, a], grid, old["omega"][i, a], cfg)
            if (not np.array_equal(rec["edges"], old["edges"][i, a])
                    or rec["error"] != old["error"][i, a]
                    or rec["converged"] != old["converged"][i, a] or rec["max_difference"] != 0):
                raise ValueError("archive disagreement")
            reports[path.as_posix()] = rec
    if lookup or len(reports) != 96:
        raise ValueError("missing control spectra")
    return reports


def settings(cfg):
    comparison = Path(cfg["comparisons"])
    pin = comparison / "lock.json"
    if digest(pin) != cfg["comparison_sha256"]:
        raise ValueError("comparison lock changed")
    verify(read(pin))
    prior = yaml.safe_load((comparison / "config.resolved.yaml").read_bytes())
    root = Path(prior["measurements"])
    verify(read(root / "lock.json"))
    meter = yaml.safe_load((root / "config.resolved.yaml").read_bytes())
    base, roster, cells, data = inputs(meter)
    if [r["count"] for r in roster] != read(comparison / "protocol.json")["counts"]:
        raise ValueError("changed action availability")
    return root, base, roster, cells, data


def freeze(config, out):
    cfg = yaml.safe_load(config.read_bytes())
    root, base, roster, _, data = settings(cfg)
    if list(root.glob("*_start.json")) or (root / "STOP.json").exists():
        raise ValueError("reference plan must precede measurements")
    blocks = schedule(roster, cfg)
    reports = regression(base, data["solve_k"], cfg)
    out.mkdir(parents=True, exist_ok=False)
    (out / "config.resolved.yaml").write_bytes(config.read_bytes())
    write(out / "schedule.json", blocks)
    write(out / "regression.json", reports)
    files = [Path(__file__), out / "config.resolved.yaml", out / "schedule.json", out / "regression.json",
             Path(cfg["comparisons"]) / "lock.json"]
    files.extend(Path("src/phc2d") / path for path in (
        "data/full_cell_grid.py", "physics/bz_gap_refinement.py", "physics/bandgaps.py",
        "solvers/mpb_parallel.py"))
    locks = {p.resolve().relative_to(Path.cwd()).as_posix(): digest(p) for p in files}
    verify(locks)
    write(out / "lock.json", locks)
    print("PASS 96 old spectra. Planned 156 new spectra in 16 batches. No MPB.", digest(out / "lock.json"))


if __name__ == "__main__":
    freeze(Path(sys.argv[1]), Path(sys.argv[2]))
