"""Build the offline B8 extrema check from the original 152 replay inputs."""
import csv
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np


def checked(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError("source changed: " + path.name)
    return data


def inputs(core, trace):
    manifest = json.loads(checked(trace / "inputs.json",
        "f846a4b426e928dc8b7c4d6dba8c5c65a1d79699127ad4e10df3d50ebd2eb7bb"))
    locks = manifest["files"]
    index = {}
    for name, h in locks.items():
        if not name.endswith("/manifest.json"):
            continue
        path = Path(name)
        seed = next((s for s in (20262382, 20262383) if str(s) in path.parts), 20262381)
        for j, row in enumerate(json.loads(checked(path, h))):
            key = seed, row["index"], row["action"]
            if key in index:
                raise ValueError("repeated cell")
            index[key] = path.parent / f"mpb/out/cell_{j}", row["sha256"]

    def raw(path):
        return checked(path, locks[path.as_posix()])

    keys, points, bands, offsets = [], [], [], [0]
    fields = {k: [] for k in ("enabled", "converged", "plan", "spread", "error",
                               "target", "noise", "clean", "chosen")}
    with ZipFile(BytesIO(checked(core, manifest["core"]))) as z:
        grid = np.load(BytesIO(z.read("141/grid.npy")))
        for seed in (20262381, 20262382, 20262383):
            with np.load(BytesIO(z.read(f"142/{seed}_plan.npz"))) as q:
                np.testing.assert_array_equal(grid, q["k"])
                for name in ("enabled", "plan", "spread"):
                    fields[name].append(q[name])
                fields["target"].append(q["targets"][:, 0])
            with np.load(BytesIO(z.read(f"137/{seed}_data.npz"))) as d:
                for name in ("converged", "error", "noise", "clean"):
                    fields[name].append(d[name])
                fields["chosen"].append(d["original"])
                masks = d["masks"]
            full = fields["enabled"][-1].all(1) & fields["converged"][-1].all(1)
            for i in np.flatnonzero(full):
                for a in (1, 2):
                    key = seed, int(i), a
                    folder, expected = index[key]
                    ident = json.loads(raw(folder / "identity.json"))
                    if (ident["mask_sha256"] != expected or ident["lower_band"] != 8
                            or sha256(masks[i, a].tobytes()).hexdigest() != expected):
                        raise ValueError("mask mismatch")
                    with np.load(BytesIO(raw(folder / "refined_spectrum.npz"))) as y:
                        points.append(y["k_points"])
                        bands.append(y["bands"][:, 7:9])
                    keys.append(key)
                    offsets.append(offsets[-1] + len(points[-1]))
    if len(keys) != 698:
        raise ValueError("incomplete archive")
    result = BytesIO()
    np.savez(result, keys=keys, offsets=offsets, grid=grid, points=np.vstack(points),
             bands=np.vstack(bands), **{k: np.stack(v) for k, v in fields.items()})
    return result.getvalue()


def build(core, trace, output):
    files = {
        "spectra.npz": inputs(core, trace),
        "verify.py": Path(__file__).with_name("verify_peaks.py").read_bytes(),
        "peaks.csv": checked(trace / "peaks.csv", "9c74874644a94d57d80212dc49e6090ddf2dd3300ba17488b8a3b1a34f390141"),
        "pairs.csv": checked(trace / "pairs.csv", "f8fd8469828ccbad6fc7dd971c600f4a2b1c7d3976807aec731145efd90c801b"),
        "metrics.json": checked(trace / "metrics.json", "e190767578c2b6064ac0af711f2dbe7455428a322d550544833338c9ec70aea4"),
    }
    hashes = {name: sha256(data).hexdigest() for name, data in files.items()}
    with ZipFile(output, "x", compression=ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)
        z.writestr("hashes.json", json.dumps(hashes, indent=2))
    print("Built", output.stat().st_size, sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
