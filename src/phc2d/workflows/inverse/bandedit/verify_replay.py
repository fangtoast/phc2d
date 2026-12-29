"""Offline replay. Run with python -I verify.py from the extracted archive."""
from hashlib import sha256
import csv
import io
import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np


ROOT = Path(__file__).resolve().parent
PANELS = ("102", "103", "116", "126-B2", "136-audit", "137", "138", "139", "140", "141", "142")
equal = np.testing.assert_array_equal


def read(key, name):
    return json.loads((ROOT/key/name).read_bytes())


def arrays(key, name):
    with np.load(ROOT/key/(name+".npz"), allow_pickle=False) as z:
        return {k:z[k] for k in z.files}


def same(a, b, keys):
    for k in keys.split():
        equal(a[k], b[k], err_msg=k)


def verify_manifest():
    expected = {}
    for line in (ROOT/"SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ", 1)
        if name in expected:
            raise ValueError("Duplicate file in manifest")
        expected[name] = digest
    actual = {f.relative_to(ROOT).as_posix():sha256(f.read_bytes()).hexdigest()
              for f in ROOT.rglob("*") if f.is_file() and f != ROOT/"SHA256SUMS"}
    if expected != actual:
        changed = [k for k in sorted(expected.keys() | actual.keys()) if expected.get(k) != actual.get(k)]
        raise ValueError(f"Archive content differs: {changed[:5]}")
    print(f"Verified {len(expected)} file digests", flush=True)


def verify_families():
    same(arrays("102", "endpoints"), arrays("103", "102_B8"), "edges error converged")
    for name in ("086_B8", "102_B8"):
        a = arrays("103", name)
        b = arrays("116", name+"_reference")
        same(a, b, "edges error")
        equal(a["converged"].all(1), b["valid"])
    d = arrays("116", "dev_plans")
    p = arrays("142", "dev_plan")
    same(d, p, "ids plan parent")
    equal(d["points/siamese/spread"][0, :, 0], p["spread"])
    equal(arrays("116", "dev_actions")["direct/siamese/spread"][0],
          arrays("142", "dev_actions")["action/spread"])
    print("Matched B8 family references and development acquisition plans", flush=True)


def verify_generated():
    timed = read("140", "roster.json")
    count = 0
    for seed in ("20262381", "20262382", "20262383"):
        a = arrays("137", seed+"_data")
        b = arrays("138", seed+"_data")
        c = arrays("141", seed+"_data")
        d = arrays("142", seed+"_reference")
        base = arrays("138", seed+"_choices")
        plans = arrays("138", seed+"_plan")
        placement = arrays("142", seed+"_plan")
        direct = arrays("142", seed+"_actions")
        interp = arrays("141", seed)
        same(a, b, "plan parent noise targets matched masks clean points edges status margin error converged")
        same(b, c, "parent plan noise targets clean points matched margin status converged error")
        same(c, d, "noise clean matched margin error status converged")
        same(c, placement, "parent plan targets")
        equal(c["points"], placement["spread"])
        equal(interp["enabled"], placement["enabled"])
        equal(c["observed"], direct["obs/spread"])
        equal(a["values"][interp["enabled"]], c["observed"])
        if seed != "20262383":
            same(a, arrays("103", "generated_"+seed), "status converged margin noise")
        actions = arrays("137", seed+"_choices")
        for u in (actions["skip_both"], interp["direct"], direct["action/spread"][:, 0]):
            equal(u, base["both8"])
        equal(actions["cost/skip_both"], base["cost/both8"])
        equal(base["cost/both8"], base["cost/broad16"])
        for j, row in enumerate(timed):
            if str(row["seed"]) != seed:
                continue
            i = row["index"]
            z = arrays("140", f"{j}_input")
            equal(z["cells"], a["masks"][i, 1:])
            equal(z["points"], plans["points"][i])
            equal(z["parent"], a["parent"][i])
            equal(z["reference"], b["expanded"][i])
            equal(z["expected"][:2], [base["both8"][i], base["broad16"][i]])
            equal(a["noise"][i], row["noise"])
            count += 1
    assert count == 24
    print("Matched 768 B8 requests, shared actions, eligibility and 24 timing cases", flush=True)


def verify_native():
    cells = np.load(ROOT/"139"/"masks.npy", allow_pickle=False)
    observed = arrays("139", "actions")
    for cohort in ("126_B2", "126_B3", "135_B2", "135_B3"):
        a = arrays("139", cohort)
        b = arrays("141", cohort+"_data")
        picks = arrays("141", cohort)
        same(a, b, "parent targets plan points matched noise clean skip")
        equal(a["values"][picks["enabled"]], b["observed"])
        equal(picks["direct"], observed[cohort+"/both8"])
        i, j = np.where(picks["enabled"])
        equal(b["truth"], observed[cohort+"/values"][i, j, 8:])
        if cohort == "126_B3":
            continue  # sparse evidence only
        source = "126-B2" if cohort == "126_B2" else "136-audit"
        band = cohort[-2:]
        plan = arrays(source, band+"_plan")
        same(plan, a, "parent plan noise matched ids")
        equal(plan["points/spread"], a["points"])
        equal(arrays(source, band+"_observations")["observed"], a["values"])
        masks = np.load(ROOT/source/"masks.npy", allow_pickle=False)
        if source == "126-B2":
            equal(masks, cells[a["ids"]])
            trace = arrays(source, "traces")
            for label in ("both8", "thin16", "broad16", "model16"):
                equal(trace["B2/action/skip/"+label], observed[cohort+"/"+label])
            for label in ("ordinary", "constant", "shift"):
                equal(trace["B2/action/"+label], picks[label])
        else:
            equal(masks[a["ids"]], cells[64+a["ids"]])
    print("Matched 192 sparse requests across bands, 32 B2 triplets and the targeted cohort", flush=True)


def contrast_table(get):
    """Render selected paired results after checking all reported methods in each panel."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["panel", "sample", "candidate", "control", "metric", "denominator",
                     "n", "delta", "lo_95", "hi_95", "adverse_hi_95", "all_requests",
                     "candidate_points", "control_points", "candidate_screened_hits",
                     "control_screened_hits", "candidate_unresolved", "control_unresolved"])

    def row(panel, sample, a, b, record, units, size, metric="mean_regret", extras=None):
        delta = next(record[k] for k in ("difference", "delta", "mean_delta") if k in record)
        values = [f"{v:.12g}" for v in (delta, *record["interval"])]
        writer.writerow([panel, sample, a, b, metric, units, size, *values, *(extras or [""]*8)])

    for fit in ("original", "refit"):
        a, b = (fit+"/"+s+"/response" for s in ("sparse84", "proxy"))
        item = get("102", "metrics.json")["comparisons"][a+" - "+b]
        row("102", "102_B8", a, b, item, "families", item["families"])
    item = get("103", "metrics.json")["102_B8"]["policies"]["original/response/learned"]["vs_center84"]
    row("103", "102_B8", "original/response/learned", "original/response/center84",
        item, "families", item["families"])
    row("116", "dev", "siamese/mixed/direct", "siamese/parent/direct", get("116", "results.json"),
        "families", 46)
    for panel, a, b in (("126-B2", "direct/spread", "original/siamese/adaptive68"),
                        ("137", "skip_both", "skip_broad"), ("138", "both8", "broad16"),
                        ("141", "shift", "direct"), ("142", "ucb", "spread")):
        for sample, data in get(panel, "metrics.json").items():
            if "comparisons" not in data:
                continue
            c = data["comparisons"][b]
            left, right = (data["methods"][name] for name in (a, b))
            np.testing.assert_allclose(left["regret"]-right["regret"], c["nominal"]["delta"],
                                       atol=1e-12, rtol=0)
            extras = [f"{c['upper']['interval'][1]:.12g}", data["n"]]
            for k in ("points", "clean_hits", "unresolved"):
                extras.extend((left.get(k, ""), right.get(k, "")))
            row(panel, sample, a, b, c["nominal"], "complete_requests", data["complete"], extras=extras)
    for method, item in get("140", "results.json").items():
        row("140", "timing", method, "broad16", item["child_wall"], "paired_cases", 24,
            "child_wall_seconds")
    return out.getvalue().encode("ascii")


def verify_refit():
    data = arrays("102", "endpoints")
    e = data["edges"]
    margin = np.minimum([.76, .80]-e[..., :1], e[..., 1:]-[.76, .80])
    valid = data["converged"].all(1)
    actions = read("102", "decisions.json")
    for fit in ("original", "refit"):
        left, right = (fit+"/"+item+"/response" for item in ("sparse84", "proxy"))
        def chosen(label):
            idx = np.asarray(actions[label])
            return np.take_along_axis(margin, idx[:, None, :], axis=1)[:, 0]
        diff = (chosen(right)-chosen(left))[valid].mean(1)
        ref = read("102", "metrics.json")["comparisons"][left+" - "+right]
        draws = np.random.default_rng(20261214).choice(diff, (10000, len(diff))).mean(1)
        np.testing.assert_allclose([diff.mean(), *np.quantile(draws, [.025, .975])],
                                   [ref["difference"], *ref["interval"]], atol=1e-12, rtol=0)
    print("Matched the sparse-versus-proxy intervals for both fits", flush=True)


def main():
    if not __debug__:
        raise RuntimeError("Verification requires assertions. Disable optimized mode.")
    verify_manifest()
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    for key in PANELS:
        print(f"Checking {key}", flush=True)
        subprocess.run([sys.executable, "-I", "-B", "verify.py"], cwd=ROOT/key, env=env, check=True)
    verify_refit()
    verify_families()
    verify_generated()
    verify_native()
    table = contrast_table(read)
    if table != (ROOT/"contrasts.csv").read_bytes():
        raise ValueError("Contrast summary mismatch")
    print(f"Matched {len(table.splitlines())-1} paired results", flush=True)
    print("PASS: 11 evidence checks and shared-data checks. See README.md for exclusions.")


if __name__ == "__main__":
    main()
