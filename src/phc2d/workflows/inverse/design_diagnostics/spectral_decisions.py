"""Replay fixed geometry policies under alternative parent spectra."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import yaml

from phc2d.models.band.edit_response import build_band_edit
from phc2d.replay.sparse_parent import calibrate_parent, parent_grid
from .edit_pairs import action_summary, aligned_pair, edit_scores, paired_regret
from .spectral_replay import digest, estimator, support_index


def read(path):
    return json.loads(path.read_text())


def measured(root, masks, support, band):
    spectra = []
    for i, mask in enumerate(masks):
        folder = root / f"s{len(support)}_{i//16}/mpb/out/cell_{i%16}"
        identity = read(folder / "identity.json")
        if identity["mask_sha256"] != hashlib.sha256(mask.tobytes()).hexdigest():
            raise ValueError("measurement belongs to another parent")
        np.testing.assert_array_equal(identity["k_points"], support)
        count = read(folder / "worker_summary.json")["completed_count"]
        values = np.vstack([np.load(folder / f"shards/k_{j:04}.npy") for j in range(count)])
        spectra.append(values[:, band-1:band+1])
    return np.stack(spectra)


def cohort(cfg, label, band):
    dev = Path(cfg["development"])
    root = Path(cfg["replay"]) if label == "102" else dev
    support = parent_grid(cfg["side"], boundary=cfg["boundary"])
    if label == "dev":
        with np.load(dev / "pairs.npz") as data:
            n = int(data["n"])
            pairs = data["x"][n:, :, 0]
            np.testing.assert_array_equal(pairs[::2, 0], pairs[1::2, 0])
            np.testing.assert_array_equal(data["band"][n:], band-1)
            masks = np.stack([pairs[::2, 0], pairs[::2, 1], pairs[1::2, 1]], 1)
            k, parent = data["k"], data["omega"][n::2, 0]
            labels = tuple(data[name] for name in ("edges", "error", "converged"))
    else:
        choices = np.load(root / "choices.npy")
        masks = choices.reshape(-1, 3, *choices.shape[1:])
        with np.load(root / "aligned.npz") as data:
            k = data["k"]
            if band == read(dev / "network.json")["band"]:
                parent = data["omega"][:, 0]
                labels = tuple(data[name] for name in ("edges", "error", "converged"))
            else:
                table = read(root / "transfer_metrics.json")[str(band)]
                if table["targets"] != cfg["targets"][band]:
                    raise ValueError("transfer target mismatch")
                edges = np.asarray(table["edges"])
                spectra = []
                for i, mask in enumerate(masks[:, 0]):
                    cell = root / f"parents{i//16}/mpb/out/cell_{i%16}"
                    if read(cell / "identity.json")["mask_sha256"] != hashlib.sha256(mask.tobytes()).hexdigest():
                        raise ValueError("wrong transfer parent")
                    spectra.append(aligned_pair((cell / "refined_spectrum.npz").read_bytes(), k, band)[0])
                parent = np.stack(spectra)
                np.testing.assert_allclose(edges[:, 0, 0], parent[..., 0].max(1))
                np.testing.assert_allclose(edges[:, 0, 1], parent[..., 1].min(1))
                labels = (edges, None, None)
    idx = support_index(k, support)
    obs = measured(root, masks[:, 0], support, band) if label == "102" else parent[:, idx]
    return masks, k, parent, obs, labels


def center(spectrum):
    return (spectrum[..., 0].amax(-1) + spectrum[..., 1].amin(-1)) / 2


def reconstruct(cfg, out, k, obs, truth):
    import torch

    model = estimator(cfg, k).to(obs.device).eval()
    estimates = []
    for seed in cfg["seeds"]:
        weights = torch.load(out / f"spectrum_{seed}.pt", weights_only=True, map_location=obs.device)
        for key in ("index", "exact", "features", "weights"):
            torch.testing.assert_close(weights[key], getattr(model, key))
        model.load_state_dict(weights)
        estimates.append(model(obs))
    learned = torch.stack(estimates).mean(0)
    idx = support_index(k, parent_grid(cfg["side"], boundary=cfg["boundary"]))
    learned[:, idx] = obs
    return dict(idw=model(obs, interpolate_only=True), learned=learned,
                recentered=calibrate_parent(learned, center(obs)), known=truth)


def predict(cfg, out, data, band):
    import torch

    dev = Path(cfg["development"])
    net = read(dev / "network.json")
    masks, k, parent, sparse, _ = data
    def t(v):
        return torch.as_tensor(v, dtype=torch.float32, device="cuda")
    x = t(masks).unsqueeze(2)
    truth, obs = t(parent), t(sparse)
    bases = reconstruct(cfg, out, k, obs, truth)
    lower = torch.full((len(x),), band-1, device="cuda")
    freq, queries = t(cfg["targets"][band]), t(k)
    scores, errors = {}, {}
    for fit in cfg["fits"]:
        prefix = {"original": "", "refit": "refit_"}[fit]
        for seed in net["seeds"]:
            for arm in cfg["models"]:
                model = build_band_edit(bands=net["num_bands"], width=net["width"],
                                        antisymmetric=arm == "response").cuda().eval()
                with np.load(dev / f"{prefix}{arm}_{seed}.npz") as w:
                    model.load_state_dict({key: t(w[key]) for key in model.state_dict()})
                    scale, sigma = t(w["scale"]), t(w["sigma"])
                    if arm == "forward":
                        proxy = model(x[:, 0], torch.zeros_like(x[:, 0]), lower, queries)
                        bases["proxy"] = proxy * sigma + t(w["means"])[lower]
                        bases["center84"] = calibrate_parent(bases["proxy"], center(obs))
                        for name, v in bases.items():
                            diff = center(v) - center(truth)
                            err = v - truth
                            errors.setdefault(f"{fit}/{name}", []).append(torch.stack([
                                err.abs().mean((1, 2)), diff.abs(),
                                (err - diff[:, None, None]).abs().mean((1, 2))], 1).cpu().numpy())
                for name, v in bases.items():
                    s = edit_scores(model, arm, x, lower, queries, v, freq, scale, sigma)
                    if not torch.isfinite(s).all():
                        raise ValueError("invalid decision scores")
                    scores.setdefault(f"{fit}/{arm}/{name}", []).append(s.cpu().numpy())
    return {k: np.stack(v) for k, v in scores.items()}, {
        k: dict(zip(("mae", "center", "shape"), np.mean(v, axis=(0, 1)).tolist()))
        for k, v in errors.items()}


def decision_report(scores, labels, targets, bootstrap):
    edges, error, converged = labels
    valid = np.ones(len(edges), bool) if converged is None else converged.all(1)
    margin = np.minimum(targets - edges[..., :1], edges[..., 1:] - targets)
    actions = {key: s.mean(0).argmax(1) for key, s in scores.items()}
    selected = {key: np.take_along_axis(margin, a[:, None, :], axis=1)[:, 0]
                for key, a in actions.items()}
    report = {}
    for key, a in actions.items():
        base = key.rsplit("/", 1)[0] + "/"
        regret = margin.max(1) - selected[key]
        known_loss = margin.max(1) - selected[base + "known"]
        wrong = valid[:, None] & (regret > 0)
        result = dict(regret=float(regret[valid].mean()),
                      by_target=regret[valid].mean(0).tolist(),
                      wrong=int(wrong.sum()),
                      corrected_by_known=int((wrong & (known_loss == 0)).sum()),
                      remaining=int((wrong & (known_loss > 0)).sum()),
                      newly_wrong=int((valid[:, None] & (regret == 0) & (known_loss > 0)).sum()))
        for name in ("proxy", "center84", "idw", "known"):
            result["vs_" + name] = paired_regret(margin, a, actions[base + name], valid, **bootstrap)
        if error is not None:
            result["physical"] = [action_summary(*labels, f, a[:, j]) for j, f in enumerate(targets)]
        report[key] = result
    return report, actions


def check_archive(cfg, band, actions):
    root = Path(cfg["replay"])
    main = band == read(Path(cfg["development"]) / "network.json")["band"]
    saved = read(root / ("full_lock.json" if main else "transfer_lock.json"))["decisions"]
    count = 0
    for key, a in actions.items():
        fit, arm, name = key.split("/")
        if name in ("proxy", "center84") or (main and name == "known"):
            old = "sparse84" if name == "center84" else name
            ref = ("" if main else f"B{band}/") + f"{fit}/{old}/{arm}"
            np.testing.assert_array_equal(a, saved[ref])
            count += a.size
    return count


def audit_order(out, cfg, panel, actions):
    """Separate grid disagreements from policy mistakes after observing child spectra."""
    with np.load(Path(cfg["replay"]) / "aligned.npz") as data:
        truth = data["omega"].astype(float)
        grid = np.stack((truth[..., 0].max(-1), truth[..., 1].min(-1)), -1)
        edges, error, valid = data["edges"], data["error"], data["converged"].all(1)
    np.save(out / "common_edges.npy", grid)
    key = cfg["primary"].split("/")
    targets = np.asarray(cfg["targets"][int(key[0][1:])])
    prefix = "/".join(key[1:3])
    learned, known = (np.asarray(actions[panel][f"{prefix}/{name}"]) for name in ("learned", "known"))
    margins = np.minimum(targets - edges[..., :1], edges[..., 1:] - targets)
    best = margins.argmax(1)
    fixed = np.minimum(targets - grid[..., :1], grid[..., 1:] - targets).argmax(1)
    cases = []
    for i, j in np.argwhere(valid[:, None] & (known != best) & (learned != best)):
        a, b = known[i, j], best[i, j]
        cases.append(dict(family=int(i), frequency=float(targets[j]), learned=int(learned[i, j]),
                          full_parent=int(a), best=int(b), grid_best=int(fixed[i, j]),
                          loss=float(margins[i, b, j] - margins[i, a, j]),
                          uncertainty_sum=float(error[i, b] + error[i, a])))
    result = dict(grid_disagreements=int(np.sum((fixed != best) & valid[:, None])),
                  residual=len(cases), families=len({v["family"] for v in cases}),
                  edit_reversals=sum(min(v["full_parent"], v["best"]) > 0 for v in cases),
                  resolved=sum(v["loss"] > v["uncertainty_sum"] for v in cases), cases=cases)
    (out / "residual.json").write_text(json.dumps(result, indent=2))


def evaluate(out):
    import torch

    torch.set_num_threads(3)
    cfg = yaml.safe_load((out / "config.resolved.yaml").read_text())
    meta = read(out / "run.meta.json")
    paths = {out / "config.resolved.yaml": meta["config_sha256"],
             Path(cfg["development"]) / "pairs.npz": meta["input_sha256"]}
    paths.update({out / name: h for name, h in meta["checkpoints"].items()})
    for path, sha in paths.items():
        if digest(path) != sha:
            raise ValueError(f"input digest mismatch: {path}")
    primary_band = read(Path(cfg["development"]) / "network.json")["band"]
    metrics, decisions = {}, {}
    panels = [("dev", primary_band), ("086", primary_band)]
    for label, band in panels + [("102", b) for b in cfg["targets"]]:
        data = cohort(cfg, label, band)
        with torch.no_grad():
            scores, errors = predict(cfg, out, data, band)
        targets = cfg["targets"][band]
        labels = data[-1]
        report, actions = decision_report(scores, labels, targets, cfg["bootstrap"])
        count = check_archive(cfg, band, actions) if label == "102" else 0
        name = f"{label}_B{band}"
        metrics[name] = dict(targets=targets, archive_matches=count,
                             spectra=errors, policies=report)
        decisions[name] = {k: a.tolist() for k, a in actions.items()}
        arrays = {"edges": labels[0]}
        if labels[1] is not None:
            arrays.update(error=labels[1], converged=labels[2])
        np.savez_compressed(out / f"{name}.npz", **arrays, **scores)
        print(name, count, report["original/response/learned"]["vs_center84"], flush=True)
    audit_order(out, cfg, f"102_B{primary_band}", decisions)
    (out / "results.json").write_text(json.dumps(decisions))
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]))
