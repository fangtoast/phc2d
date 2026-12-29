"""Validate the additional native samples and summarize decisions at fixed resolution."""
from pathlib import Path
import sys

import numpy as np
import yaml

from .edit_coverage import select
from .edit_pairs import child_endpoint
from .generated_spectra import noise_contrast
from .native_coverage import at_eight, verify
from .online_parent import read, write
from .spectral_replay import digest


def archive(out, cfg):
    """Use the existing eight paired checks solely for their previously sampled frequencies."""
    root = Path(cfg["reuse"])
    verify(root, {"results.json":cfg["reference"], "paired/manifest.json":cfg["manifest"]})
    files = read(root/"results.json")["files"]
    grid = np.load(out/"k.npy")
    cells = np.load(Path(cfg["sources"][135][0])/"masks.npy")
    bank = {}
    for j, row in enumerate(read(root/"paired/manifest.json")):
        i, a = row["index"], row["action"]
        folder = root/f"paired/mpb/out/cell_{j}"
        for filename in ("identity.json", "refinement.json", "refined_spectrum.npz"):
            f = folder/filename
            if digest(f) != files[str(f.as_posix())]:
                raise ValueError(f"modified reference {f}")
        y, _, _, _ = child_endpoint(folder, cells[i, a], grid, row["lower_band"])
        if not np.isfinite(y).all():
            raise ValueError("incomplete archived frequencies")
        bank[row["sha256"]] = y
    if len(bank) != 16:
        raise ValueError("wrong size of archived panel")
    return bank


def collect(out, x, b, roster, bank, used, jobs, tolerance):
    values = np.full((len(x["ids"]), 2, 16, 2), np.nan, np.float32)
    values[:, :, :8] = x["values"]
    peak = 0.
    for j in np.flatnonzero(x["enabled"]):
        record = roster[x["ids"][j]]
        points = x["points16"][j]
        for arm, key in enumerate(record["sha256"][1:]):
            if key in used:
                raise ValueError("duplicate spectrum")
            used.add(key)
            if x["prior"][j]:
                raw = bank[key][points]
                peak = max(peak, float(np.max(np.abs(x["values"][j, arm]-raw[:8]))))
                if peak > tolerance or key in jobs:
                    raise ValueError("archive disagreement or duplicate solve")
                values[j, arm, 8:] = raw[8:]
            else:
                with np.load(out/f"{key}.npz") as z:
                    if key != str(z["mask"]) or key in bank or jobs[key]["arm"] != arm+1:
                        raise ValueError("mismatched spectrum")
                    np.testing.assert_array_equal(z["ids"], points[8:])
                    np.testing.assert_array_equal(jobs[key]["ids"], points[8:])
                    if z["bands"].shape != (8, 10) or not np.isfinite(z["bands"]).all():
                        raise ValueError("invalid extra sample")
                    values[j, arm, 8:] = z["bands"][:, b-1:b+1]
    return values, peak


def assess(x, values, status, bootstrap):
    """Compare sparse choices. No archived child outcome is used to compute any action."""
    valid = x["enabled"]
    t = x["targets"][:, 0]
    n = len(t)
    idx = np.arange(n)
    def fetch(i, j, points):
        if not valid[i].all() or not np.array_equal(points, x["points16"][i[:, 0], :points.shape[1]]):
            raise ValueError("unauthorized query")
        return values[i, j-1, np.arange(points.shape[1])]

    def score(y):
        return np.minimum(t[:, None]-y[..., 0].max(2).astype(float), y[..., 1].min(2).astype(float)-t[:, None])
    np.testing.assert_array_equal(values[:, :, :8], x["values"])
    if not np.isfinite(values[valid]).all() or not np.isnan(values[~valid, :, 8:]).all():
        raise ValueError("unobserved or extra location")
    first = at_eight(x, x["values"])
    s8, s16 = score(x["values"]), score(values)
    if np.any(s16[valid] > s8[valid]):
        raise ValueError("non-nested scores")
    baseline = first["both8"]
    methods, table = {}, {}
    for key, prev in first.items():
        np.testing.assert_array_equal(prev, x["first/"+key])
        count = x["count/"+key]
        answer = select(x["margin"], t, count, x["points16"], fetch)
        np.testing.assert_array_equal(count.sum(1), 16*valid)
        if key == "both8":
            np.testing.assert_array_equal(answer, prev)
        elif np.any((answer != prev) & (answer != 0)):
            raise ValueError("expanded single-edit queries cannot promote an edit")
        table[key] = answer
        def result(a, measured, points):
            chosen = np.column_stack([x["margin"], measured])[idx, a]
            diff = a != baseline
            flip = (a != 0) & (baseline != 0) & diff
            new_hit = (a != 0) & (status == "miss") & (chosen > 0)
            return dict(points=int(points), selected=np.bincount(a, minlength=3).tolist(),
                        differences=int(diff.sum()), edit_flips=int(flip.sum()),
                        divergence=noise_contrast(diff.astype(float), x["noise"], idx >= 0, **bootstrap),
                        positive=int((chosen > 0).sum()), candidates=x["ids"][new_hit].tolist(),
                        changed_hit=x["ids"][(status == "hit") & (a != 0)].tolist())
        methods[key] = dict(before=result(prev, s8, 52*n+int(np.minimum(8, count).sum())),
                            after=result(answer, s8 if key == "both8" else s16, 52*n+int(count.sum())),
                            changed=x["ids"][prev != answer].tolist(),
                            changed_new=x["ids"][(prev != answer) & ~x["prior"]].tolist())
    # Exploratory only: both arms at sixteen locations exceed the matched point budget.
    order = np.sign(s8[:, 0]-s8[:, 1]) != np.sign(s16[:, 0]-s16[:, 1])
    revised = np.column_stack([x["margin"], np.where(valid[:, None], s16, -np.inf)]).argmax(1)
    extra = dict(order_changed=x["ids"][valid & order].tolist(),
                 both_changed=x["ids"][baseline != revised].tolist(),
                 decreased=int((s16[valid] < s8[valid]).sum()))
    return dict(n=n, matched=int(x["matched"].sum()), skipped=int(x["skip"].sum()),
                enabled=int(valid.sum()), reused=int((valid & x["prior"]).sum()),
                diagnostic=extra, methods=methods), table


def run(out, cfg):
    verify(out, read(out/"plans.json"))
    verify(Path("."), read(out/"code.json"))
    hashes, jobs = read(out/"measurements.json"), read(out/"jobs.json")
    plan, meta = read(out/"summary.json"), read(out/"run.meta.json")
    if (set(hashes) != set(jobs) or len(jobs) != plan["children"] or meta["points"] != plan["additional_points"]
            or meta["points"]+meta["calibration"] > cfg["budget"]["max_points"]
            or meta["seconds"] > 60*cfg["budget"]["local_minutes"]):
        raise ValueError("invalid budget or missing jobs")
    verify(out, {k+".npz":v for k, v in hashes.items()})
    bank = archive(out, cfg)
    used, results, actions, peaks = set(), {}, {}, []
    for src, (folder, h) in cfg["sources"].items():
        root = Path(folder)
        verify(root, {"decisions.json":h})
        verify(root, read(root/"decisions.json"))
        verify(root, read(root/"plans.json"))
        roster = read(root/"roster.json")
        for b in cfg["targets"]:
            key = f"{src}_B{b}"
            x = dict(np.load(out/(key+".npz")))
            values, peak = collect(out, x, b, roster, bank, used, jobs, cfg["solver"]["tolerance"])
            peaks.append(peak)
            with np.load(root/f"B{b}_parent.npz") as ref:
                t = x["targets"][:, 0]
                lo, hi = ref["edges"].T
                v = np.minimum(t-lo, hi-t)
                status = np.where(ref["converged"] & (abs(v) > ref["error"]),
                                  np.where(v > 0, "hit", "miss"), "unresolved")
            stats, table = assess(x, values, status, cfg["bootstrap"])
            results[key] = stats
            actions[key+"/values"] = values
            actions[key+"/status"] = status
            actions.update({key+"/"+k:v for k, v in table.items()})
            print(key, {k:m["changed"] for k, m in stats["methods"].items()})
    if used-set(bank) != set(jobs) or len(used) != 2*sum(x["enabled"] for x in results.values()):
        raise ValueError("wrong number of used spectra")
    with (out/"actions.npz").open("xb") as stream:
        np.savez_compressed(stream, **actions)
    write(out/"metrics.json", results)
    files = ("plans.json", "measurements.json", "jobs.json", "calibration.json", "run.meta.json",
             "actions.npz", "metrics.json")
    write(out/"results.json", dict(files={name:digest(out/name) for name in files},
                                   script=digest(Path(__file__)), reused=len(used & set(bank)),
                                   max_archive_difference=max(peaks),
                                   unchanged=all(not d["methods"]["broad16"]["changed"] for d in results.values())))


if __name__ == "__main__":
    path = Path(sys.argv[1])
    run(path, yaml.safe_load((path/"config.resolved.yaml").read_bytes()))
