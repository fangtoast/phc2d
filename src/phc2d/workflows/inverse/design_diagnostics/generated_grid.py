"""Recover the two complete generated panels with immutable MPB identities."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from .edit_pairs import verified_endpoint
from .online_parent import read, write
from .spectral_replay import digest


def locations(run, root, spec, lock_hash):
    parents, children = {}, {}
    for arm in spec["generators"]:
        for wave in ["paired", *[f"wave{i:02}" for i in range(1, 24)]]:
            folder = run/arm/wave
            for j, row in enumerate(read(folder/"manifest.json")):
                if row["lower_band"] == spec["band"]:
                    key = arm, row["frequency"], row["noise_offset"]
                    if key in parents:
                        raise ValueError("duplicate generated row")
                    parents[key] = row["sha256"], folder/f"mpb/out/cell_{j}"
    folders = []
    if run == Path(spec["parent_run"]):
        if read(root/"budget.json")["lock"] != lock_hash:
            raise ValueError("pilot lock changed")
        folders.extend(root/str(spec["training_seeds"][0])/arm for arm in spec["generators"])
    for i in range(1, 9):
        block = root/f"block{i:02}"
        if read(block/"budget.json")["lock"] != lock_hash:
            raise ValueError("lock changed")
        folders.extend(sorted(block.glob("b*part*")))
    for folder in folders:
        for j, row in enumerate(read(folder/"manifest.json")):
            key = row["sha256"]
            if key in children:
                raise ValueError("duplicate edited mask")
            children[key] = folder/f"mpb/out/cell_{j}"
    return parents, children


def recover(path, expected, k, band, files):
    def load(file):
        buf = (path/file).read_bytes()
        files[str(path/file)] = hashlib.sha256(buf).hexdigest()
        return buf
    ident = json.loads(load("identity.json"))
    if ident["mask_sha256"] != expected or ident["lower_band"] != band:
        raise ValueError("different cell or band")
    return verified_endpoint(load("refined_spectrum.npz"), json.loads(load("refinement.json")), k, band)


def restore(out, cfg, seed):
    start = perf_counter()
    src = Path(cfg["generated"])
    spec = yaml.safe_load((src/"config.resolved.yaml").read_text())
    folder = src/str(seed)
    first = seed == spec["training_seeds"][0]
    run = Path(spec["parent_run"])
    if not first:
        run = run/f"seed_{seed}"
    prior = Path(cfg["labels"])/f"generated_{seed}.npz"
    coord = Path(spec["weights"])/"aligned.npz"
    files = {str(f):digest(f) for f in [Path(__file__), out/"config.resolved.yaml", src/"config.resolved.yaml",
                                      prior, coord, folder/"lock.json", folder/"pool.npy"]}
    parents, children = locations(run, src if first else folder, spec, files[str(folder/"lock.json")])
    k = np.load(coord)["k"]
    masks = np.load(folder/"pool.npy")
    rows = read(folder/"lock.json")["rows"]
    if len(rows) != 256 or len(parents) != 256 or k.shape != (2076, 2):
        raise ValueError("incomplete panel")
    if set(children) != {h for r in rows if r["matched"] for h in r["sha256"][1:]}:
        raise ValueError("missing or extra child results")
    omega = np.empty((256, 3, len(k), 2), np.float32)
    edges = np.empty((256, 3, 2))
    error, converged = np.empty((256, 3)), np.empty((256, 3), bool)
    for i, r in enumerate(rows):
        parent, path = parents[r["arm"], r["frequency"], r["noise_offset"]]
        if parent != r["sha256"][0] or r["frequency"] != spec["targets"][r["target"]]:
            raise ValueError("misaligned parent")
        for j, h in enumerate(r["sha256"]):
            if hashlib.sha256(masks[i, j].tobytes()).hexdigest() != h:
                raise ValueError("pool changed")
            if j and not r["matched"]:
                if h != parent:
                    raise ValueError("nontrivial unmatched action")
                for a in (omega, edges, error, converged):
                    a[i, j] = a[i, 0]
                continue
            result = recover(children[h] if j else path, h, k, spec["band"], files)
            omega[i, j], edges[i, j], error[i, j], converged[i, j] = result
        if i % 32 == 31:
            print(seed, i+1, "of 256", flush=True)
    target = np.array([r["target"] for r in rows])
    freq = np.array(spec["targets"])[target, None]
    margin = np.minimum(freq-edges[..., 0], edges[..., 1]-freq)
    status = np.where(converged & (np.abs(margin) > error), np.where(margin > 0, "hit", "miss"), "unresolved")
    labels = dict(target=target, noise=np.array([r["noise_offset"] for r in rows]),
                  margin=margin, converged=converged, status=status)
    with np.load(prior) as ref:
        for key, value in labels.items():
            np.testing.assert_array_equal(value, ref[key])
    data = out/f"{seed}_grid.npz"
    np.savez_compressed(data, omega=omega, k=k.astype(np.float32), edges=edges, error=error,
                        matched=np.array([r["matched"] for r in rows]), **labels)
    write(out/f"{seed}_inputs.json", files)
    write(out/f"{seed}_grid.json", dict(sha=digest(data), cells=len(rows)+len(children),
                                        seconds=perf_counter()-start, labels=files[str(prior)]))
    print("PASS", seed, len(children), flush=True)


if __name__ == "__main__":
    output = Path(sys.argv[1])
    config = yaml.safe_load((output/"config.resolved.yaml").read_text())
    for value in config["seeds"]:
        restore(output, config, value)
