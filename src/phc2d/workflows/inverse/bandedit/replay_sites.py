"""Independent sparse replay and conditional repair counts on the opened 155 development set."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np

PINS = {
    "observations.npz": "af2459edb556fe58a199801aee2d3aa82aff74b794642b1f3f84f0b320c76727",
    "144.json": "ea8bf6dc95d502ac55814739fbab4a5891babdb0b441e7a6622283310b648532",
    "3.json": "29c928bfd2a7de833c242bb760c7502a2cc15f63df33ce29bc97ea6b905faf57",
    "4.json": "0b1ee14867396b863115adf17965476954eb5b78d7fc6709a70859730eba8a2b",
    "proposals.npz": "9caf3197aa71149e48d4228330ac86f5044262fb89f40d27457a0acefcd19bcc",
    "decisions.npz": "f8b039f5450317ccef48a73054b73ee7eae1d77341611c99d316e0be8c1718f0",
    "screen.json": "9e2f471206cf54300f44c2fd644e64c071ccb39fe5da6c9fd07915b69f97bb0e",
    "design.npz": "8c663f1445dbf6a0e1044a98c331f68ad2a578ddf40a4ec187be5c5efcc7d15d",
    "costs.json": "7fc1ead628c1bd94af3d5281a22a2f55ce43e209ca5551f31bc110a395944ae8",
}
TOL = 5e-6
POLICIES = ("broad", "thin", "random", "average", "worst_seed")
eq = np.testing.assert_array_equal


def margin(edge, target):
    return min(target - float(edge[0]), float(edge[1]) - target)


def possible(value, known):
    """True for known hits or a site still able to hit under the same-point tolerance."""
    if not np.isfinite(value):
        raise ValueError("nonfinite margin")
    if known is None:
        return value + TOL > 0
    dense, radius = known
    if not np.isfinite(known).all() or radius < 0 or dense > value + TOL:
        raise ValueError("invalid reference or inconsistent sparse bound")
    return dense > radius


def read_np(data):
    with np.load(BytesIO(data)) as z:
        return dict(z)


def sites(p, x):
    scores = p["scores"]
    gain = (
        np.maximum(
            np.maximum(scores[:, :, 1:19, None, :], scores[:, :, None, 19:, :]),
            scores[:, :, 0, None, None, :],
        )
        - scores[:, :, 0, None, None, :]
    ).mean(-1)
    eq(gain.transpose(1, 0, 2, 3), p["gains"])
    for name, reducer in (("average", np.mean), ("worst_seed", np.min)):
        k = reducer(gain, axis=0).reshape(46, -1).argmax(1)
        eq(p[name], np.column_stack(divmod(k, 18)))
    eq(p["random"], np.random.default_rng(20261216155).integers(2, 18, (46, 2)))
    eq(p["broad"], 0)
    eq(p["thin"], 1)
    eq(p["ids"], x["ids"])
    eq(p["points"], x["points"])
    for i, d in np.ndindex(46, 2):
        masks = p["banks"][i, d]
        assert len({m.tobytes() for m in masks}) == 18
        diff = masks.astype(int) - x["cells"][i, 0]
        eq(abs(diff).sum((1, 2)), x["sizes"][i])
        eq(diff.sum((1, 2)), (1 - 2 * d) * x["sizes"][i])


def measurements(files, x, p, design, result):
    grid = {
        (i / n, j / n)
        for n in (9, 17, 25, 33)
        for i in range(-(n // 2), n // 2 + 1)
        for j in range(-(n // 2), n // 2 + 1)
    }
    grid.update([(-0.5, 0), (0, -0.5), (-0.5, -0.5)])
    assert len(grid) == 2076 and all(tuple(q) in grid for q in x["k"].reshape(-1, 2))
    cases = {(i, d, int(p[k][i, d])) for k in POLICIES for i, d in np.ndindex(46, 2)}
    assert len(cases) == 348
    eq(sorted(cases), design["selected"])
    eq(result["selected"], design["selected"])
    raw = {}
    known = {}
    prior = json.loads(files["144.json"])
    for i, d, s in sorted(cases):
        if s >= 2:
            continue
        mask = p["banks"][i, d, s]
        (a,) = [j for j in range(1, 5) if np.array_equal(mask, x["cells"][i, j])]
        raw[i, d, s] = x["children"][i, a - 1]
        if a < 3:
            known[i, d, s] = (x["edges"][i, a], float(x["error"][i, a]))
        elif x["ids"][i] == prior["family"]:
            assert (
                sha256(mask.tobytes()).hexdigest() == json.loads(files[f"{a}.json"])["mask_sha256"]
            )
            r = prior["results"][str(a)]
            assert r["converged"]
            known[i, d, s] = ((r["lower"], r["upper"]), r["radius"])
    assert len(known) == 94 and len(raw) == 184
    costs = json.loads(files["costs.json"])
    records = costs["records"]
    assert len(records) == 168 and costs["points"] == 1344
    assert sum(r["cpu"] for r in records.values()) == costs["cpu"]
    errors = []
    for task, name in zip(design["tasks"], records, strict=True):
        i, d, s = task
        assert name == f"raw_{i}_{d}_{s}.npz"
        record = records[name]
        assert sha256(files[name]).hexdigest() == record["sha256"]
        z = read_np(files[name])
        eq(z["mask"], p["banks"][i, d, s])
        eq(z["k"], x["k"][i])
        eq(z["ids"], np.arange(8))
        y = z["bands"]
        assert y.shape == (8, 10) and np.isfinite(y).all() and np.all(np.diff(y, axis=1) >= -1e-7)
        assert record["solver"]["grid_sha256"] == sha256(z["mask"].tobytes()).hexdigest()
        v = y[:, 7:9].astype(np.float32)
        if s < 2:
            error = float(abs(raw[i, d, s] - v).max())
            assert error == record["max_control_error"] and error <= TOL
            errors.append(error)
        else:
            raw[i, d, s] = v
    assert set(raw) == cases and len(errors) == 4
    eq(result["observations"], np.stack([raw[k] for k in sorted(cases)]))
    return raw, known, max(errors)


def replay(files):
    for name, pin in PINS.items():
        if sha256(files[name]).hexdigest() != pin:
            raise ValueError("changed input: " + name)
    x, p, design, result = [
        read_np(files[k + ".npz"]) for k in ("observations", "proposals", "design", "decisions")
    ]
    sites(p, x)
    raw, known, control = measurements(files, x, p, design, result)
    log = json.loads(files["screen.json"])
    assert len(log["requests"]) == 92 and log["confirmed_comparison"] is None
    scores = {k: np.zeros((46, 2)) for k in POLICIES}
    counts = {k: dict(confirmed=[], pending=[], unresolved=[]) for k in POLICIES}
    changes = []
    for i, j in np.ndindex(46, 2):
        row = log["requests"][2 * i + j]
        f, t = int(x["ids"][i]), float(x["targets"][i, j])
        assert (f, t) == (row["family"], row["target"])
        parent = margin(x["edges"][i, 0], t)
        err = x["error"][i, 0]
        status = "hit" if parent > err else "miss" if parent < -err else "unresolved"
        assert row["parent"] == status

        def score(y):
            return margin((y[:, 0].max(), y[:, 1].min()), t)

        for k in POLICIES:
            keys = [(i, d, p[k][i, d]) for d in (0, 1)]
            vals = [score(x["parent"][i])] + [score(raw[key]) for key in keys]
            eq(vals, result["margin/" + k][i, j])
            tie = [0, 1, 2] if x["add"][i] else [0, 2, 1]
            pos = max(tie, key=vals.__getitem__)
            action = 0 if pos == 0 else int(1 + 18 * (pos - 1) + p[k][i, pos - 1])
            assert result["action/" + k][i, j] == action
            row_value = vals[pos]
            assert row["policies"][k] == dict(action=action, sparse=row_value)
            scores[k][i, j] = row_value
            if status == "miss" and pos:
                key = keys[pos - 1]
                record = known.get(key)
                label = None if record is None else (margin(record[0], t), record[1])
                if possible(row_value, label):
                    counts[k]["pending" if label is None else "confirmed"].append([f, t, action])
                elif label is not None and abs(label[0]) <= label[1]:
                    counts[k]["unresolved"].append([f, t, action])
        if (scores["broad"][i, j] > 0) != (scores["worst_seed"][i, j] > 0):
            changes.append([f, t])
    ix = np.random.default_rng(202612161553).integers(46, size=(10000, 46))
    for k, v in scores.items():
        d = v - scores["broad"]
        m = log["summary"][k]
        q = m["versus_broad"]
        assert m["positive"] == int((v > 0).sum())
        assert m["gained"] == int(((v > 0) & (scores["broad"] <= 0)).sum())
        assert m["lost"] == int(((v <= 0) & (scores["broad"] > 0)).sum())
        assert [q[r] for r in ("better", "worse", "ties")] == [
            int((d > 0).sum()),
            int((d < 0).sum()),
            int((d == 0).sum()),
        ]
        eq(d.mean(1).mean(), q["mean"])
        eq(np.quantile(d.mean(1)[ix].mean(1), [0.025, 0.975]), q["interval"])
    missing = {(int(x["ids"][i]), int(1 + 18 * d + s)) for i, d, s in set(raw) - set(known)}
    assert len(log["dense_queue"]) == len(missing) == 254
    assert {(r["family"], r["action"]) for r in log["dense_queue"]} == missing
    return dict(
        repairs=counts,
        sign_changes=changes,
        control=control,
        reference_grid_points=2076,
        same_point_tolerance=TOL,
        scope="development only, pending counts are conditional upper bounds",
    )


def build(run, dest):
    from tempfile import TemporaryDirectory
    import subprocess

    meter = run / "measurements"
    if any((meter / name).exists() for name in ("PAUSE", "STOP.json")):
        raise ValueError("paused")
    if (
        sha256((meter / "done.json").read_bytes()).hexdigest()
        != "f4ee061623e9dca9ee53c48b36011a3b932dde5403c36ee610bcc71d476da555"
    ):
        raise ValueError("measurement lock")
    for name, pin in json.loads((meter / "done.json").read_bytes()).items():
        assert sha256(Path(name).read_bytes()).hexdigest() == pin
    prior = Path("runs/20261215/EXP-INV-144_202612152355")
    old = Path("runs/20261215/EXP-INV-143_202612152346/observations.npz")
    aligned = Path("runs/20261213/EXP-INV-083_202612132214/aligned_64.npz")
    assert (
        sha256(aligned.read_bytes()).hexdigest()
        == "bfe835513371990f24b492837e3a0fac037501284c86de3be399b353e54e8dce"
    )
    with np.load(old) as data, np.load(aligned) as base:
        ids = data["ids"]
        assert base["converged"][ids].all() and (base["split"][ids] == "train").all()
        for key in ("edges", "error"):
            eq(base[key][ids], data[key])
    files = {n: (run / n).read_bytes() for n in ("proposals.npz", "screen.json", "decisions.npz")}
    files.update({n: (meter / n).read_bytes() for n in ("costs.json", "design.npz")})
    files.update({n: (meter / n).read_bytes() for n in json.loads(files["costs.json"])["records"]})
    files["observations.npz"] = old.read_bytes()
    files["144.json"] = (prior / "results.json").read_bytes()
    for a in ("3", "4"):
        folder = prior / ("arm" + a)
        files[a + ".json"] = (folder / "identity.json").read_bytes()
        assert (
            sha256((folder / "refined_spectrum.npz").read_bytes()).hexdigest()
            == json.loads(files["144.json"])["results"][a]["sha"]
        )
    files["bounds.json"] = json.dumps(replay(files), indent=2, allow_nan=False).encode()
    files["verify.py"] = Path(__file__).read_bytes().replace(b"\r\n", b"\n")
    files["README.md"] = b"""# Open development panel, EXP-INV-155

Internal draft. Run python -I verify.py in a fresh extraction with Python 3.11+ and NumPy 2.x.
The replay starts from saved model scores, cached band edges and new eight-point MPB outputs.
It checks edit geometry, 14,904 pair gains, 460 choices and the 46-family paired intervals.
No weights are trained and no solver is run. The five policies share an archive of measurements.
Each policy separately pays for 52 parent points and two sets of 8 child points per family.

In bounds.json, a repair requires a confirmed parent miss and a confirmed edited hit.
Confirmed and unresolved refer only to existing dense references. Pending denotes an upper
bound on additional repairs if all eight points recur within 0.000005 in the dense grid.
The third integer of each entry is the action. Actions 1-18 add material and 19-36 remove it.
This follow-up check does not resolve dense regret, numerical convergence or transfer.
AI assistance was used to implement verification. Review before redistribution.
"""
    files["SHA256SUMS"] = "".join(
        f"{sha256(b).hexdigest()}  {n}\n" for n, b in sorted(files.items())
    ).encode()
    buf = BytesIO()
    with ZipFile(buf, "w") as z:
        for n, b in sorted(files.items()):
            z.writestr(ZipInfo(n), b, compress_type=ZIP_DEFLATED)
    with TemporaryDirectory() as tmp:
        with ZipFile(buf) as z:
            assert z.testzip() is None
            z.extractall(tmp)
        subprocess.run([sys.executable, "-I", "verify.py"], cwd=tmp, check=True)
    with dest.open("xb") as stream:
        stream.write(buf.getvalue())
    print("Verified ZIP", sha256(buf.getvalue()).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    if len(sys.argv) == 1:
        root = Path(__file__).resolve().parent
        files = {f.name: f.read_bytes() for f in root.iterdir() if f.is_file()}
        checks = files.pop("SHA256SUMS").decode().splitlines()
        assert checks == [f"{sha256(b).hexdigest()}  {n}" for n, b in sorted(files.items())]
        summary = replay(files)
        assert summary == json.loads(files["bounds.json"])
        print("PASS 460 sparse actions, 168 MPB tasks and repair bounds", summary)
    elif len(sys.argv) == 4 and sys.argv[1] == "--build":
        build(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        raise ValueError("use --build RUN OUTPUT or no arguments in an extracted archive")
