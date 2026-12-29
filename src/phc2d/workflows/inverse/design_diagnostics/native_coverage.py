"""Lock native B2/B3 routing before acquiring the second half of each edit spectrum."""
import os
from pathlib import Path
import sys

import numpy as np
import yaml

from .edit_coverage import allocate, prepare, select
from .native_band_edits import mask_id, measure, tasks
from .online_parent import read, write
from .prospective_skip import freeze_panel
from .spectral_replay import digest


def verify(folder, hashes):
    for name, h in hashes.items():
        if digest(folder/name) != h:
            raise ValueError(f"changed file {name}")


def routing(q, panel, cfg):
    points, margin, model, counts = prepare(q, panel, cfg["router"])
    enabled = panel["matched"] & ~panel["skip"]
    extra = {}
    for name in cfg["controls"]:
        pred = q["scores/"+name+"/adaptive52"]
        np.testing.assert_array_equal(pred.mean(0).argmax(1), q["initial/"+name+"/adaptive52"])
        scores = np.take_along_axis(pred[:, :, 1:], q["target"][None, :, None, None], axis=3)[..., 0]
        key = name+"/16"
        counts[key] = allocate(counts["both8"] > 0, scores)["model16"]
        extra["pred/"+name] = scores
    np.testing.assert_array_equal(model, extra["pred/original/siamese"])
    np.testing.assert_array_equal(counts["model16"], counts["original/siamese/16"])
    for key, v in counts.items():
        np.testing.assert_array_equal(v.sum(1), 16*enabled)
        extra["count/"+key] = v
    return dict(points16=points, margin=margin, enabled=enabled, **extra)


def at_eight(x, y):
    def fetch(i, j, p):
        if p.shape[1] != 8 or not np.array_equal(p, x["points"][i[:, 0]]):
            raise ValueError("unexpected location")
        return y[i, j-1, np.arange(8)]
    return {k[6:]:select(x["margin"], x["targets"][:, 0], np.minimum(8, v), x["points16"], fetch)
            for k, v in x.items() if k.startswith("count/")}


def freeze(out, cfg):
    archive = Path(cfg["reuse"])/"paired"
    verify(archive, {"manifest.json":cfg["manifest"]})
    existing = {(r["index"], r["action"]):r["sha256"] for r in read(archive/"manifest.json")}
    if len(existing) != 16:
        raise ValueError("prior panel")
    seen, rows, masks, noise, jobs, shared, logs = set(), [], [], set(), {}, None, {}
    for src, (path, h) in cfg["sources"].items():
        path = Path(path)
        verify(path, {"decisions.json":h})
        verify(path, read(path/"decisions.json"))
        verify(path, read(path/"plans.json"))
        cells, roster = np.load(path/"masks.npy"), read(path/"roster.json")
        offsets = set(read(path/"sample.json")["offsets"])
        if noise & offsets or len(roster) != 8*len(offsets):
            raise ValueError("invalid noise groups")
        noise.update(offsets)
        grid = np.load(path/"k.npy")
        if shared is not None:
            np.testing.assert_array_equal(shared, grid)
        shared = grid
        for b, frequencies in cfg["targets"].items():
            with np.load(path/f"B{b}_plan.npz") as z:
                q = {k:z[k] for k in z if "68" not in k}
            np.testing.assert_array_equal(q["k"], grid.astype(np.float32))
            np.testing.assert_array_equal(q["targets"], frequencies)
            ids = q["ids"]
            data = freeze_panel(q, cells[ids])
            data.update(routing(q, data, cfg))
            if not np.array_equal(np.sort(q["noise"]), np.repeat(sorted(offsets), 4)):
                raise ValueError("incomplete strata")
            used = np.zeros(len(ids), bool)
            for j, i in enumerate(ids):
                row = roster[i]
                hashes = list(map(mask_id, cells[i]))
                if (hashes != row["sha256"] or row["noise"] != q["noise"][j] or row["band"] != b
                        or row["frequency"] != data["targets"][j, 0] or row["matched"] != q["matched"][j]):
                    raise ValueError("row mismatch")
                if src == 135 and (i, 1) in existing:
                    np.testing.assert_array_equal(hashes[1:], [existing[i, a] for a in (1, 2)])
                    used[j] = True
                for v in (hashes if row["matched"] else hashes[:1]):
                    if v in seen:
                        raise ValueError("duplicate geometry")
                    seen.add(v)
            y = np.load(path/f"B{b}_observations.npz")["observed"]
            first = at_eight(data, y)
            np.testing.assert_array_equal(first["both8"], np.load(path/f"B{b}_actions.npz")["direct/spread"])
            active = data["enabled"] & ~used
            logs[f"{src}_B{b}"] = dict(n=len(ids), eligible=int(data["enabled"].sum()),
                                        prior=int(used.sum()), new=int(active.sum()))
            file = out/f"{src}_B{b}.npz"
            with file.open("xb") as stream:
                np.savez_compressed(stream, ids=ids, prior=used, values=y, **data,
                                    **{"first/"+k:v for k, v in first.items()})
            take = np.flatnonzero(active)
            pre = {k:q[k][take] for k in ("target", "plan", "parent", "matched")}
            pre.update(ids=ids[take]+len(rows))
            pre["points/spread"] = data["points16"][take, 8:]
            jobs.setdefault(b, []).append(pre)
        masks.append(cells)
        rows.extend(roster)
    if len(rows) != 192 or len(noise) != 24 or sum(v["prior"] for v in logs.values()) != 8:
        raise ValueError("incomplete panels")
    plans = {b:{k:np.concatenate([p[k] for p in blocks]) for k in blocks[0]} for b, blocks in jobs.items()}
    for b, q in plans.items():
        if set(q["target"]) != {0, 1}:
            raise ValueError("calibration missing")
        with (out/f"B{b}_plan.npz").open("xb") as stream:
            np.savez_compressed(stream, **q)
    queue = tasks(rows, plans)
    n = sum(len(x["ids"]) for x in queue.values())
    if n+4 > cfg["budget"]["max_points"] or n != 16*sum(v["new"] for v in logs.values()):
        raise ValueError("wrong measurement budget")
    write(out/"roster.json", rows)
    np.save(out/"k.npy", shared)
    np.save(out/"masks.npy", np.concatenate(masks))
    write(out/"summary.json", dict(panels=logs, children=len(queue), additional_points=n))
    modules = ("native_band_edits", "edit_coverage", "prospective_skip", "parent_skip", "child_locations",
               "online_parent", "native_coverage", "band_sampling", "child_measurements")
    write(out/"code.json", {str(Path(__file__).with_name(k+".py")):digest(Path(__file__).with_name(k+".py"))
                            for k in modules})
    files = sorted(f for f in out.iterdir() if f.suffix in (".npz", ".npy", ".json", ".yaml"))
    write(out/"plans.json", {f.name:digest(f) for f in files})
    print(read(out/"summary.json"))


if __name__ == "__main__":
    folder, phase = Path(sys.argv[1]), sys.argv[2]
    config = yaml.safe_load((folder/"config.resolved.yaml").read_bytes())
    if phase == "freeze":
        freeze(folder, config)
    elif phase == "measure":
        if (sys.platform != "linux" or Path(sys.prefix).name != "meep_env"
                or any(os.getenv(k) != "1" for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"))):
            raise RuntimeError("expected WSL meep_env single-thread workers")
        verify(folder, read(folder/"plans.json"))
        verify(Path("."), read(folder/"code.json"))
        measure(folder, config)
    else:
        raise ValueError(phase)
