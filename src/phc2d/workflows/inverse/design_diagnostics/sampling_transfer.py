"""Replay the fixed acquisition protocol with previously evaluated network ensembles."""
from __future__ import annotations

import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import yaml

from phc2d.models.band.edit_response import build_band_edit
from phc2d.replay.sparse_parent import parent_grid
from .band_sampling import BandSampler
from .edit_pairs import edit_scores, paired_regret
from .sampling_replay import acquire, edges, read
from .spectral_decisions import cohort
from .spectral_replay import digest, support_index


def panel_stats(scores, labels, targets, bootstrap):
    e, err, converged = labels
    margin = np.minimum(targets-e[..., :1], e[..., 1:]-targets)
    valid = np.ones(len(e), bool) if converged is None else converged.all(1)
    actions = {key: values.mean(0).argmax(1) for key, values in scores.items()}
    report = {}
    for key, a in actions.items():
        chosen = np.take_along_axis(margin, a[:, None], 1)[:, 0]
        loss = margin.max(1)-chosen
        row = dict(regret=float(loss[valid].mean()))
        if err is not None:
            success = chosen > np.take_along_axis(err, a, 1)
            original = (margin[:, 0] > err[:, :1]) & valid[:, None]
            miss = (margin[:, 0] < -err[:, :1]) & valid[:, None]
            row.update(initial=int(original.sum()), retained=int((success & original).sum()),
                       repairable=int((miss & (margin > err[..., None]).any(1)).sum()),
                       repaired=int((success & miss).sum()))
        if key.endswith("/adaptive"):
            for arm in ("farthest", "original", "historical"):
                reference = actions[key.rsplit("/", 1)[0]+"/"+arm]
                row["vs_"+arm] = paired_regret(margin, a, reference, valid, **bootstrap)
        report[key] = row
    return dict(valid=int(valid.sum()), excluded=np.flatnonzero(~valid).tolist(),
                methods=report), actions


def score_archive(base, net, cfg, masks, band, k, inputs, archive):
    import torch

    def tensor(v):
        return torch.as_tensor(v, dtype=torch.float32, device="cuda")
    x, grid, targets = tensor(masks).unsqueeze(2), tensor(k), tensor(base["targets"][band])
    lower = torch.full((len(x),), band-1, device="cuda")
    scores = {}
    for fit in cfg["fits"]:
        prefix = "" if fit == "original" else "refit_"
        for method in cfg["methods"]:
            for seed in net["seeds"]:
                model = build_band_edit(bands=net["num_bands"], width=net["width"],
                                        antisymmetric=method == "response").cuda().eval()
                file = Path(base["development"])/f"{prefix}{method}_{seed}.npz"
                with np.load(file) as w:
                    model.load_state_dict({key: tensor(w[key]) for key in model.state_dict()})
                    scale, sigma = tensor(w["scale"]), tensor(w["sigma"])
                for arm, parent in inputs.items():
                    pred = edit_scores(model, method, x, lower, grid, parent, targets, scale, sigma)
                    if not torch.isfinite(pred).all():
                        raise ValueError("non-finite decisions")
                    scores.setdefault(f"{fit}/{method}/{arm}", []).append(pred.cpu().numpy())
    result = {key: np.stack(values) for key, values in scores.items()}
    with np.load(archive) as old:
        for key in result:
            if key.endswith("/known"):
                np.testing.assert_allclose(result[key], old[key], atol=1e-7, rtol=0)
                np.testing.assert_array_equal(result[key].mean(0).argmax(1), old[key].mean(0).argmax(1))
    return result


def run(out):
    import torch

    start = perf_counter()
    torch.set_num_threads(2)
    main = yaml.safe_load((out/"config.resolved.yaml").read_text())
    cfg = yaml.safe_load((out/"transfer.resolved.yaml").read_text())
    if main["budget"]["device"] not in torch.cuda.get_device_name():
        raise ValueError("unexpected GPU")
    for path, expected in read(out/"lock.json").items():
        if digest(Path(path)) != expected:
            raise ValueError(f"changed acquisition input {path}")
    root = Path(cfg["archive"])
    base = yaml.safe_load((root/"config.resolved.yaml").read_text())
    dev = Path(base["development"])
    net = read(dev/"network.json")
    freeze = read(Path(main["reference"])/"freeze.json")
    keep = np.asarray(freeze["keep"])
    sources = [out/"transfer.resolved.yaml", root/"config.resolved.yaml", dev/"network.json",
               dev/"pairs.npz", Path(__file__), *(root/(name+".npz") for name in cfg["panels"])]
    for prefix in ("", "refit_"):
        for method in cfg["methods"]:
            sources += [dev/f"{prefix}{method}_{seed}.npz" for seed in net["seeds"]]
    for folder in (dev, Path(base["replay"])):
        sources += [folder/"choices.npy", folder/"aligned.npz"]
    if digest(dev/"pairs.npz") != freeze["hashes"][(dev/"pairs.npz").as_posix()]:
        raise ValueError("history mismatch")
    (out/"transfer.lock.json").write_text(json.dumps({str(f): digest(f) for f in sources}, indent=2))
    with np.load(dev/"pairs.npz") as data:
        k0, bands, history = data["k"], data["band"][keep], data["omega"][keep, 0]
    metrics = {}
    with torch.no_grad():
        for panel in cfg["panels"]:
            label, suffix = panel.split("_B")
            band = int(suffix)
            masks, k, parent, _, labels = cohort(base, label, band)
            np.testing.assert_allclose(k0, k, atol=1e-7, rtol=0)
            support = support_index(k0, parent_grid(9, boundary=True))
            train = history[bands == band-1]
            sampler = BandSampler(k0, support, train, main["acquisition"])
            inputs, tables = {}, {}
            for arm in cfg["arms"]:
                if arm == "known":
                    inputs[arm] = torch.as_tensor(parent, dtype=torch.float32, device="cuda")
                else:
                    plans, inputs[arm], _ = acquire(sampler, arm, parent, k0, base["neighbors"])
                    tables["queries/"+arm] = plans
                tables["edges/"+arm] = edges(inputs[arm].cpu().numpy())
            scores = score_archive(base, net, cfg, masks, band, k, inputs, root/(panel+".npz"))
            targets = np.array(base["targets"][band])
            stats, actions = panel_stats(scores, labels, targets, main["bootstrap"])
            stats["history"] = len(train)
            stats["edge_mae"] = {arm: np.abs(tables["edges/"+arm]-labels[0][:, 0]).mean(0).tolist()
                                 for arm in cfg["arms"]}
            if labels[1] is not None:
                tables.update(error=labels[1], converged=labels[2])
            np.savez_compressed(out/(panel+".npz"), **tables, **scores, targets=targets,
                                truth=labels[0], parent=parent, k=k)
            (out/(panel+".json")).write_text(json.dumps({k: a.tolist() for k, a in actions.items()}))
            metrics[panel] = stats
            print(panel, stats["valid"], "families", perf_counter()-start, flush=True)
    (out/"transfer.json").write_text(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
