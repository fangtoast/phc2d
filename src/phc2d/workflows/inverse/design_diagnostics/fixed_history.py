"""Post hoc EXP-INV-110 comparison of fixed historical rankings and zero-innovation plans."""
from pathlib import Path
import json
import sys

import numpy as np
import yaml

from .band_sampling import BandSampler
from .grouped_order import load_arrays
from .query_budget import interpolate
from .sampling_replay import predict, read
from .sampling_transfer import score_archive
from .spectral_replay import digest, support_index
from phc2d.replay.sparse_parent import parent_grid


def no_feedback(sampler):
    """Keep conditional variance updates but set innovations to zero for acquisition."""
    prior = np.full((len(sampler.opposite), 2), np.nan)
    prior[sampler.reps] = sampler.mean * np.array([1., -1.])
    np.testing.assert_allclose(prior[sampler.reps[sampler.base]].mean(0), 0., atol=1e-12)
    return sampler.query("adaptive", lambda ix: prior[ix])[0]


def run(out):
    import torch

    torch.set_num_threads(2)
    cfg = yaml.safe_load((out/"config.resolved.yaml").read_text())
    if cfg["budget"]["device"] not in torch.cuda.get_device_name():
        raise RuntimeError("unexpected GPU")
    archive = Path(cfg["archive"])
    main = yaml.safe_load((archive/"config.resolved.yaml").read_text())
    extra = yaml.safe_load((archive/"transfer.resolved.yaml").read_text())
    root = Path(extra["archive"])
    ref = Path(main["reference"])
    base = yaml.safe_load((ref/"config.resolved.yaml").read_text())
    freeze = read(ref/"freeze.json")
    source = yaml.safe_load((root/"config.resolved.yaml").read_text())
    dev = Path(source["development"])
    for lock in (read(out/"lock.json"), freeze["hashes"], read(archive/"lock.json"),
                 read(archive/"transfer.lock.json")):
        for path, sha in lock.items():
            if digest(Path(path)) != sha:
                raise ValueError(f"input changed: {path}")
    panels = ("dev", "086_B8", "102_B8")
    files = [Path(__file__), archive/"observations.npz", out/"metrics.json", out/"lock.json"]
    files.extend(out/(panel+".npz") for panel in panels)
    with (out/"fixed.lock.json").open("x") as f:
        json.dump({str(path): digest(path) for path in files}, f, indent=2)
    history, masks, k, raw = load_arrays(base)
    keep = np.array(freeze["keep"])
    train = history["omega"][keep[history["band"][keep] == 7], 0]
    assert len(train) == 57
    sampler = BandSampler(k, support_index(k, parent_grid(9, boundary=True)),
                          train, main["acquisition"])
    blind = no_feedback(sampler)
    with torch.no_grad():
        for panel in panels:
            z = np.load(out/(panel+".npz"))
            if panel == "dev":
                rows = raw["omega"][z["ids"], 0]
                plan = np.load(archive/"queries.npz")["historical"]
                values = np.load(archive/"observations.npz")["historical"]
            else:
                prev = np.load(archive/(panel+".npz"))
                rows, plan = prev["parent"], prev["queries/historical"]
                values = rows[:, plan[0]]
            np.testing.assert_array_equal(plan, np.broadcast_to(plan[0], plan.shape))
            np.testing.assert_array_equal(plan[:, :44], z["plan/mirror44"])
            np.testing.assert_array_equal(values, rows[:, plan[0]])
            np.testing.assert_allclose(k, z["k"], atol=1e-7, rtol=0)
            inputs = {f"fixed{n}": interpolate(sampler, plan[:, :n], values[:, :n], k)
                      for n in (52, 68, 84)}
            np.testing.assert_array_equal(plan[0], sampler.reps[sampler.fixed["historical"]])
            blind_plan = np.broadcast_to(blind, plan.shape)
            blind_values = rows[:, blind]
            for n in (52, 68, 84):
                inputs[f"blind{n}"] = interpolate(sampler, blind_plan[:, :n], blind_values[:, :n], k)
            inputs["known"] = torch.as_tensor(rows, dtype=torch.float32, device="cuda")
            if panel == "dev":
                pred = predict(dict(main, arms=list(inputs)), base, freeze, masks, k, inputs)
                scores = {key: v.reshape(3, 3, *v.shape[1:]).mean(1) for key, v in pred.items()}
                old = np.load(archive/"held_out.npz")
            else:
                folder = dev if panel == "086_B8" else Path(source["replay"])
                cells = np.load(folder/"choices.npy")
                x = cells.reshape(-1, 3, *cells.shape[1:])
                pred = score_archive(source, read(dev/"network.json"), extra, x, 8, k, inputs,
                                     root/(panel+".npz"))
                scores = {key: v.mean(0, keepdims=True) for key, v in pred.items()}
                old = prev
            for key, v in scores.items():
                if key.endswith("/known"):
                    np.testing.assert_allclose(v, z["scores/"+key], atol=1e-7, rtol=0)
                    np.testing.assert_array_equal(v.argmax(2), z["scores/"+key].argmax(2))
                if key.endswith("/fixed84"):
                    hist = key.replace("fixed84", "historical")
                    np.testing.assert_allclose(pred[key], old[hist], atol=1e-7, rtol=0)
            np.savez_compressed(out/("fixed_"+panel+".npz"), plan=plan, values=values,
                                blind_plan=blind_plan, blind_values=blind_values, **scores)
            print(panel, "verified", flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
