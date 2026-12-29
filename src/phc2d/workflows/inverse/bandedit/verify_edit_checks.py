"""Check the extracted edit supplement and, optionally, its two earlier companion archives."""

import csv
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

import numpy as np


ROOT = Path(__file__).resolve().parent
CORE = "a789488d4177f0afb9c2a434afd72e6a92850ea0522872fb89325ab9ef1c9c43"
COHORTS = "39339bb1e3dfe842f52477da713c83012164189b37ffcf88a839ad6eb46f5703"
equal = np.testing.assert_array_equal


def manifest():
    expected = {}
    for line in (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        h, name = line.split("  ", 1)
        if name in expected:
            raise ValueError("Duplicate manifest entry")
        expected[name] = h
    actual = {
        f.relative_to(ROOT).as_posix(): sha256(f.read_bytes()).hexdigest()
        for f in ROOT.rglob("*")
        if f.is_file() and f != ROOT / "SHA256SUMS"
    }
    if actual != expected:
        raise ValueError("Archive contents differ from manifest")
    print("Verified", len(actual), "file digests", flush=True)


def arrays(name, archive=None):
    src = ROOT / name if archive is None else BytesIO(archive.read(name))
    with np.load(src, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def rows(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def load(name):
    return json.loads((ROOT / name).read_bytes())


def link_directions():
    for key, child, name in (("143", "144", "observations.npz"), ("145", "147", "transfer.npz")):
        src = arrays(key + "/" + name)
        replay = arrays("149/" + key + "/" + name)
        for k, v in replay.items():
            equal(v, src[k], err_msg=key + "/" + k)
        prior = rows(key + "/history.csv")
        for a, b in zip(prior, rows("149/" + key + "/history.csv"), strict=True):
            assert all(float(a[k]) == float(v) for k, v in b.items())
        report = load(child + "/report.json")
        data = arrays(child + "/measurements.npz")
        family = report["family"]
        j = list(src["ids"]).index(family)
        i = j if key == "143" else family
        for k in ("parent", "edges", "error"):
            equal(src[k][i], data[k])
        if key == "143":
            equal(src["cells"][j], data["cells"])
            equal(src["children"][j], data["children"])
            equal(src["k"][j], data["points"])
        else:
            equal(src["masks"][i], data["cells"][:3])
            equal(src["new_masks"][j, 0], data["cells"][3])
            equal(src["original"][i], data["children"][:2])
            equal(src["reverse"][j, 0], data["children"][2])
        slots = [list(src["plan"][i]).index(k) for k in src["points"][i]]
        equal(data["parent_k"][slots], data["points"])
        (request,) = [
            r
            for r in prior
            if int(r["family"]) == family and float(r["target"]) == report["frequency"]
        ]
        win = int(request["all_four"])
        assert win == int(request["directed"]) and report["results"][str(win)]["status"] == "hit"
        print("Matched", key, child, "149, family", family, "selected edit", win)


def check_offsets():
    roster = load("146/roster.json")
    signals = rows("146/signals.csv")
    pairs = rows("paired.csv")
    assert len(pairs) == len({r["original"] for r in pairs}) == 6
    for r in pairs:
        selected = [j for j, v in enumerate(roster) if v["parent"] == r["chosen"]]
        assert len(selected) == 2
        bounds = []
        for j in selected:
            item = roster[j]
            assert (item["seed"], item["index"], item["target"]) == (
                int(r["seed"]),
                int(r["index"]),
                float(r["target"]),
            )
            bounds.append(
                [-float(signals[j]["excess_" + suffix]) for suffix in ("256", "320", "384")]
            )
        values = np.array(bounds)
        equal(values.min(0), [float(r["ceiling_" + k]) for k in ("256", "320", "384")])
        upper = float(np.min(values.max(1) + np.abs(np.diff(values, axis=1)).max(1)))
        assert upper == float(r["relaxed_ceiling"]) and upper - float(r["original_low"]) == float(
            r["delta_upper"]
        )
    assert [int(r["index"]) for r in pairs if float(r["delta_upper"]) < 0] == [232]
    print("Matched six post-hoc pairs to eight selected edits in 146")


def checked_archive(path, h):
    data = Path(path).read_bytes()
    if sha256(data).hexdigest() != h:
        raise ValueError("Expected the original companion ZIP")
    return ZipFile(BytesIO(data))


def bridge(core, cohorts):
    x = arrays("145/transfer.npz")
    y = arrays("102/endpoints.npz", core)
    equal(x["edges"], y["edges"])
    equal(x["error"], y["error"])
    equal(x["valid"], y["converged"].all(1))
    panels = load("151/metrics.json")
    dense = {}
    total = 0
    for panel in panels:
        new = arrays("151/" + panel + ".npz")
        data = arrays("141/" + panel + "_data.npz", core)
        choice = arrays("141/" + panel + ".npz", core)
        for k in "parent targets points plan matched noise clean skip".split():
            equal(new[k], data[k], err_msg=panel + "/" + k)
        equal(new["enabled"], choice["enabled"])
        equal(new["expected"], choice["direct"])
        equal(new["values"][new["enabled"]], data["observed"])
        total += len(new["expected"])
        if panel.isdigit():
            d = arrays(panel + "_data.npz", cohorts)
            for k in ("error", "margin", "converged"):
                equal(data[k], d[k])
            equal(new["expected"], arrays(panel + "_choices.npz", cohorts)["skip_both"])
            dense[panel] = d
    assert total == 960
    b2 = arrays("139/135_B2.npz", core)
    native = json.loads(core.read("136-audit/results.json"))["records"]
    for r in rows("151/posthoc.csv"):
        q, i = r["panel"], int(r["index"])
        a, b = int(r["early"]), int(r["full"])
        if q.isdigit():
            d = dense[q]
            assert d["converged"][i].all() and i == int(r["source_index"])
            m, e = d["margin"][i], d["error"][i]
        else:
            assert q == "135_B2" and b2["ids"][i] == int(r["source_index"])
            (item,) = [v for v in native if v["index"] == int(r["source_index"])]
            assert item["frequency"] == float(r["target"]) and item["band"] == 2
            m, e = ([s[k] for s in item["pair"]] for k in ("margin", "error"))
        equal(
            [m[a], m[b], e[a] + e[b] if a != b else 0.0],
            [float(r[k]) for k in ("early_margin", "full_margin", "radius")],
        )
    scenarios = json.loads(cohorts.read("scenarios.json"))
    for item in load("146/roster.json"):
        d = dense[str(item["seed"])]
        i, a = item["index"], item["action"]
        assert sha256(d["masks"][i, a].tobytes()).hexdigest() == item["parent"]
        assert item["target"] == float(d["targets"][i, 0])
    for r in rows("paired.csv"):
        d = dense[r["seed"]]
        i = int(r["index"])
        hashes = [sha256(v.tobytes()).hexdigest() for v in d["masks"][i]]
        assert hashes[0] == r["original"]
        a = hashes.index(r["chosen"])
        s = scenarios[hashes[0]]["scenarios"]
        assert min(v["margin"] for v in s) == float(r["worst"])
        assert min(v["margin"] - v["uncertainty"] for v in s) == float(r["original_low"])
        equal(d["margin"][i, [0, a]], [float(r["nominal"]), float(r["edited"])])
        assert (
            float(r["nominal_delta_low"])
            == d["margin"][i, a] - d["margin"][i, 0] - d["error"][i, a] - d["error"][i, 0]
        )
    print(
        "Matched 102 endpoints, 960 decisions, six third rounds and six offset pairs to the earlier archives"
    )


def main():
    if not __debug__ or len(sys.argv) not in (1, 3):
        raise ValueError("Use python -I verify.py [core.zip cohorts.zip] with assertions")
    manifest()
    for key in ("143", "144", "145", "146", "147", "149", "151"):
        # 149 uses its bundled numerical implementation in the same directory.
        cmd = (
            [
                "-c",
                "import runpy,sys; sys.path.insert(0,'.'); runpy.run_path('verify.py',run_name='__main__')",
            ]
            if key == "149"
            else ["verify.py"]
        )
        subprocess.run([sys.executable, "-I", "-B", *cmd], cwd=ROOT / key, check=True)
    link_directions()
    check_offsets()
    if len(sys.argv) == 3:
        with (
            checked_archive(sys.argv[1], CORE) as core,
            checked_archive(sys.argv[2], COHORTS) as cohorts,
        ):
            bridge(core, cohorts)
    print(
        "PASS seven archived checks",
        "with companion links" if len(sys.argv) == 3 else "without earlier archives",
    )


if __name__ == "__main__":
    main()
