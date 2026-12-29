"""Package only a completed 148 panel. The preflight reads the 97 prior spectra only."""

from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import argparse
import csv
import json
import subprocess
import sys

import numpy as np
import yaml

from .verify_dense_panel import LOCK, MISSING, candidates, endpoint, sparse_policy


STAGES = "grid_9 grid_17 grid_25 pre_refine_0 pre_refine_1 grid_33 refine_0 refine_1".split()
HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_hashes(pins):
    for f, h in pins.items():
        if digest(Path(f)) != h:
            raise ValueError(f"Input changed: {f}")


def extract(folder, mask, frequency, queries, observed):
    h = sha256(mask.tobytes()).hexdigest()
    identity = read(folder / "identity.json")
    assert identity["mask_sha256"] == h and identity["lower_band"] == 8
    assert identity["frequency"] == frequency and identity["tolerance"] == 0.0005
    assert identity["grid_sides"] == [9, 17, 25, 33] and identity["fine_sampling_gate"]
    assert identity["base_resolution"] == 128 and identity["resolution_levels"] == [160, 192]
    with np.load(folder / "refined_spectrum.npz") as z:
        k, y = z["k_points"], z["bands"][:, 7:9]
    ends, probes = [], []
    location = None
    start = 0
    for stage in STAGES + ["resolution_160", "resolution_192"]:
        block = folder / stage
        if not block.exists():
            assert "refine" in stage
            ends.append(start)
            continue
        desc = read(block / "identity.json")
        assert desc["mask_sha256"] == h and desc["stage"] == stage
        solver = desc["solver"]
        level = int(stage.split("_")[1]) if stage.startswith("resolution_") else 128
        assert solver["resolution"] == level and solver["mesh_size"] == 3
        assert solver["polarization"] == "TE" and solver["num_bands"] == 10
        assert solver["epsilon_air"] == 1 and solver["epsilon_material"] == 8.9
        pts = np.asarray(desc["k_points"])
        if level == 128:
            end = start + len(pts)
            np.testing.assert_array_equal(k[start:end], pts)
            ends.append(end)
            start = end
        else:
            data = []
            for f in sorted((block / "shards").glob("*.npy")):
                meta = read(f.with_suffix(".json"))
                assert meta["status"] == "computed" and meta["solve_metadata"]["grid_sha256"] == h
                assert (
                    meta["sample_index"] == len(data)
                    and meta["solve_metadata"]["resolution"] == level
                )
                data.append(np.load(f))
            raw = np.concatenate(data)
            assert raw.shape == (2, 10) and np.isfinite(raw).all()
            probes.append(raw[:, 7:9])
            if location is not None:
                np.testing.assert_array_equal(location, pts)
            location = pts
    arrays = dict(k=k, y=y, ends=np.array(ends), probes=np.array(probes), location=location)
    r = endpoint(**arrays, points=queries, observed=observed)
    saved = read(folder / "refinement.json")
    assert (
        saved["lower_band"] == 8
        and saved["frequency"] == frequency
        and saved["tolerance"] == 0.0005
    )
    for key, field in (("levels", "sampled_grids_and_refinement"), ("high", "resolution_edges")):
        for (lo, hi), actual in zip(r[key], saved[field], strict=True):
            assert (lo, hi) == (actual["lower_edge_frequency"], actual["upper_edge_frequency"])
            if key == "levels":
                assert min(frequency - lo, hi - frequency) == actual["target_margin"]
    assert r["sampling"] == saved["sampling_error"] and r["resolution"] == saved["resolution_error"]
    assert r["converged"] == saved["numerical_gate"]
    lo, hi = r["edges"]
    assert saved["target_hit"] == (
        r["converged"] and min(frequency - lo, hi - frequency) > r["error"]
    )
    return arrays, r


def recovery(out, folder, check, arrays):
    """Reconcile cached blocks with the final spectrum and the conservative time charge."""
    before = read(out / "recovery_start.json")
    after = read(out / "recovery_verified.json")
    assert before["lock"] == LOCK and before["script"] == digest(out / "recover_tail.py")
    assert after["hashes"] == check["output"]["hashes"]
    assert after["charged_seconds"] == check["seconds"]
    cached = []
    for stage in STAGES[:4]:
        base = folder / stage
        parts = sorted((base / "shards").glob("*.npy"))
        assert read(base / "worker_summary.json")["resumed_count"] == len(parts)
        for part in parts:
            for f in (part, part.with_suffix(".json")):
                snapshot = out / "before_recovery_24_4" / f.relative_to(folder)
                assert digest(f) == before["files"][f.as_posix()] == digest(snapshot)
            cached.append(np.load(part)[:, 7:9])
    assert len(cached) == after["reused_shards"] == 13
    np.testing.assert_array_equal(np.vstack(cached), arrays["y"][: arrays["ends"][3]])
    return dict(
        upper_seconds=before["original_until_absence_upper_s"],
        continued_seconds=after["continued_seconds"],
        reused_blocks=len(cached),
    )


def require_complete(out):
    if (
        (out / "STOP.json").exists()
        or (out / "PAUSE").exists()
        or not all((out / f"done_{b}.json").is_file() for b in range(8))
        or not (out / "analysis/hashes.json").is_file()
    ):
        raise ValueError("Complete acquisition and verified analysis required")
    check_hashes(read(out / "analysis/hashes.json"))
    from phc2d.workflows.inverse.design_diagnostics.dense_direction_results import run

    audit = run(out, final=False)
    report = read(out / "analysis/results.json")
    assert audit["complete"] and audit == report["acquisition"] and report["lock"] == LOCK


def collect(out, prior_only):
    assert digest(out / "lock.json") == LOCK
    if not prior_only:
        require_complete(out)
    pins = read(out / "lock.json")
    check_hashes(pins)
    cfg = yaml.safe_load((out / "config.resolved.yaml").read_bytes())
    source = Path(cfg["source"])
    previous = Path(cfg["previous"])
    original = Path(cfg["original"]).parent
    x = dict(np.load(source / "transfer.npz"))
    with np.load(cfg["original"]) as z:
        grid = z["k"]
        old = z["converged"]
    rows = list(csv.DictReader((source / "history.csv").open(newline="")))
    assert len(rows) == 64 and list(x["ids"]) == [i for i in range(32) if i not in MISSING]
    ledger, measurements, seen = {}, {}, set()
    for i in range(32):
        masks, values = candidates(x, i)
        policy, _ = sparse_policy(values, bool(x["add"][i]))
        for (name, j), (a, score) in policy.items():
            f = rows[2 * i + j]
            assert int(f[name]) == a and float(f["margin_" + name]) == score
        for a, (mask, obs) in enumerate(zip(masks, values, strict=True)):
            tag = f"{i}_{a}"
            h = sha256(mask.tobytes()).hexdigest()
            assert h not in seen
            seen.add(h)
            if a < 3:
                j = i if a == 0 else 2 * i + a - 1
                prefix = "parents" if a == 0 else "children"
                folder = original / f"{prefix}{j // 16}" / "mpb/out" / f"cell_{j % 16}"
                record = dict(source=102)
            elif (i, a) == (9, 3):
                folder = previous / "arm3"
                prior = read(previous / "results.json")["results"]["3"]
                assert digest(folder / "refined_spectrum.npz") == prior["sha"]
                record = dict(source=147, seconds=prior["seconds"])
            elif prior_only:
                continue
            else:
                folder = out / f"cell_{tag}"
                check = read(out / f"check_{tag}.json")
                assert check["input"]["sha256"] == h
                record = dict(source=148, seconds=check["seconds"])
            queries = grid[x["plan" if a == 0 else "points"][i]]
            arrays, r = extract(folder, mask, 0.76 if a < 3 else 0.8, queries, obs)
            if tag == "24_4":
                record["recovery"] = recovery(out, folder, check, arrays)
            if a < 3:
                np.testing.assert_array_equal(r["edges"], x["edges"][i, a])
                assert r["error"] == x["error"][i, a] and r["converged"] == old[i, a]
            elif (i, a) == (9, 3):
                assert r["error"] == prior["radius"] and r["edges"] == (
                    prior["lower"],
                    prior["upper"],
                )
            else:
                for k in ("edges", "error", "converged", "max_difference"):
                    np.testing.assert_array_equal(r[k], check["output"][k])
            record.update(
                hash=h,
                **{k: r[k] for k in ("sampling", "resolution", "converged", "max_difference")},
            )
            ledger[tag] = record
            measurements.update({tag + "_" + name: v for name, v in arrays.items()})
    assert len(seen) == 154 and len(ledger) == (97 if prior_only else 154)
    if prior_only:
        print("PASS 96 original spectra, one reused spectrum, 154 unique masks and frozen choices")
        return
    check_hashes(pins)
    require_complete(out)
    files = {name: (source / name).read_bytes() for name in ("transfer.npz", "history.csv")}
    files.update(
        {name: (out / "analysis" / name).read_bytes() for name in ("results.json", "requests.csv")}
    )
    files["ledger.json"] = json.dumps(ledger, sort_keys=True, allow_nan=False).encode()
    buffer = BytesIO()
    np.save(buffer, grid)
    files["grid.npy"] = buffer.getvalue()
    buffer = BytesIO()
    np.savez_compressed(buffer, **measurements)
    files["measurements.npz"] = buffer.getvalue()
    return files


def package(files, dest):
    for path, name in (("verify_dense_panel.py", "verify.py"), ("DENSE_PANEL.md.in", "README.md")):
        files[name] = (HERE / path).read_bytes().replace(b"\r\n", b"\n")
    files["SHA256SUMS"] = "".join(
        f"{sha256(v).hexdigest()}  {k}\n" for k, v in sorted(files.items())
    ).encode()
    buffer = BytesIO()
    with ZipFile(buffer, "w") as z:
        for k, data in sorted(files.items()):
            entry = ZipInfo(k)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, data, compress_type=ZIP_DEFLATED)
    with TemporaryDirectory() as tmp:
        with ZipFile(buffer) as z:
            assert z.testzip() is None
            z.extractall(tmp)
        subprocess.run([sys.executable, "-I", "verify.py"], cwd=tmp, check=True)
    with dest.open("xb") as f:
        f.write(buffer.getvalue())
    print("Verified ZIP", sha256(buffer.getvalue()).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("use assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check-inputs", action="store_true")
    group.add_argument("--output", type=Path)
    args = parser.parse_args()
    payload = collect(args.out, args.check_inputs)
    if args.output:
        package(payload, args.output)
