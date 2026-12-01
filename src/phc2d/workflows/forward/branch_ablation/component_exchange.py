"""Run the paired-checkpoint component exchange on archived full-spectrum pools."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.forward.evaluation.band_errors import mre_pct
from phc2d.forward.evaluation.component_exchange import exchanged_state, factorial_effects, partition_state
from phc2d.forward.evaluation.pool_ranking import evaluate_margin_ranking
from phc2d.surrogates.full_cell import FrozenBandAdapter


def _json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def _digest(values):
    return hashlib.sha256(np.ascontiguousarray(values).tobytes()).hexdigest()


def load_exchange_pools(config, native, k_hash):
    import h5py

    path = Path(native["dataset"]["path"])
    if file_sha256(path) != config["dataset_sha256"] or file_sha256(config["external_pool"]) != config["external_pool_sha256"]:
        raise ValueError("pool identity mismatch")
    with h5py.File(path, "r") as handle:
        ids = handle["idx_val"][:].astype("i8")
        if _digest(ids) != config["validation_indices_sha256"] or _digest(handle["k_points"][:].astype("f4")) != k_hash:
            raise ValueError("native validation or k-point identities disagree")
        order = np.argsort(ids)
        inverse = np.argsort(order)
        inputs = handle[native["dataset"]["grid_field"]][ids[order]][inverse]
        truth = handle["Wh"][ids[order]][inverse]
    no_dense = np.zeros(len(ids), dtype=bool)
    pools = {"k5": (ids, inputs, truth, no_dense, no_dense)}
    with np.load(config["external_pool"]) as archive:
        if _digest(archive["k_points"].astype("f4")) != k_hash or not np.array_equal(archive["eligible"], archive["ids"]):
            raise ValueError("external pool mapping or k points disagree")
        pools["dat199"] = (archive["ids"], archive["mask"], archive["Wh"],
                            archive["dense_confirmed"], archive["dense_reviewed"])
    return pools


def _load_pair(config, device):
    import torch

    root = Path(config["parent"])
    parents, resolved = [], []
    for arm in ("mse", "edge"):
        folder = root / arm
        native = yaml.safe_load((folder / "config.resolved.yaml").read_text(encoding="utf-8"))
        if native["continuation"] or native["experiment"]["seed"] != 0:
            raise ValueError("expected the paired seed-zero from-scratch runs")
        resolved.append(native)
        parents.append(FrozenBandAdapter(folder / "model.pt", sha256=config[f"{arm}_sha256"], device=device))
    objectives = [item["training"].pop("loss") for item in resolved]
    if (resolved[0] != resolved[1] or objectives[0] != "normalized_full_matrix_mse"
            or objectives[1]["name"] != "target_pair_edge_huber_v1"):
        raise ValueError("unexpected difference between training configurations")
    a, b = parents
    if (a.output_shape != b.output_shape or a.input_shape != b.input_shape
            or a.k_points_sha256 != b.k_points_sha256 or a.model_name != b.model_name
            or not torch.equal(a.mean, b.mean) or not torch.equal(a.std, b.std)):
        raise ValueError("checkpoint inference contracts differ")
    return parents, resolved[0]


def predict_pool(adapter, inputs, batch_size):
    return np.concatenate([adapter.predict(inputs[i:i + batch_size]) for i in range(0, len(inputs), batch_size)])


def score_pool(pred, pool, config):
    ids, _, truth, confirmed, reviewed = pool
    band = int(config["lower_band"]) - 1
    frequency = config["frequency"]
    rows = np.arange(len(ids))
    low, up = truth[:, :, band].max(axis=1), truth[:, :, band+1].min(axis=1)
    pl, pu = pred[:, :, band].max(axis=1), pred[:, :, band+1].min(axis=1)
    true_k = truth[:, :, band+1].argmin(axis=1)
    upper_at_true_k = pred[rows, true_k, band+1]
    true_margin = np.minimum(frequency - low, up - frequency)
    predicted_margin = np.minimum(frequency - pl, pu - frequency)
    positives = true_margin > 0
    pos_count = int(positives.sum())
    if not pos_count:
        raise ValueError("positive-side attribution requires at least one known positive")
    ranks = np.empty(len(ids), dtype=int)
    ranks[np.lexsort((ids, -predicted_margin))] = np.arange(1, len(ids) + 1)
    ranking = evaluate_margin_ranking(ids, predicted_margin, positives, confirmed, reviewed, budget=config["ranking_budget"])
    prediction = predicted_margin > 0
    metrics = {
        "n": len(ids), "positive_count": pos_count, "lower_mae": float(np.abs(pl - low).mean()),
        "upper_mae": float(np.abs(pu - up).mean()), "lower_bias": float((pl - low).mean()),
        "upper_bias": float((pu - up).mean()), "margin_mae": float(np.abs(predicted_margin - true_margin).mean()),
        "b2_last_mre_pct": mre_pct(truth[:, :, 1:], pred[:, :, 1:], floor=1e-8),
        "positive_upper_bias": float((pu - up)[positives].mean()),
        "positive_upper_at_true_k_bias": float((upper_at_true_k - up)[positives].mean()),
        "positive_upper_k_selection_shift": float((pu - upper_at_true_k)[positives].mean()),
        "predicted_lower_limiting_count": int(np.sum(frequency - pl <= pu - frequency)),
        "tp": int((positives & prediction).sum()), "fp": int((~positives & prediction).sum()),
        "fn": int((positives & ~prediction).sum()), "tn": int((~positives & ~prediction).sum()),
        "top_hits": ranking["coarse_hits"], "dense_confirmed": ranking["dense_confirmed"],
        "dense_unknown": ranking["dense_unknown"], "positive_mean_rank": float(ranks[positives].mean()),
    }
    details = {"pred_lower": pl, "pred_upper": pu, "pred_margin": predicted_margin, "rank": ranks,
               "pred_upper_at_true_k": upper_at_true_k}
    return metrics, details


def run(config_path, output, device):
    import torch

    start = perf_counter()
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    output.mkdir(parents=True, exist_ok=True)
    if (output / "results.json").exists():
        raise FileExistsError("choose a new directory for a new replay")
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    (output / "config.resolved.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    parents, native = _load_pair(config, device)
    a, b = parents
    pools = load_exchange_pools(config, native, a.k_points_sha256)
    batch = config["batch_size"]
    sources = [{k: v.clone() for k, v in adapter.model.state_dict().items()} for adapter in parents]
    groups = partition_state(*sources, config["groups"])
    names = list(groups)
    maximum = (1 << len(groups)) - 1
    originals = [{domain: predict_pool(net, data[1], batch) for domain, data in pools.items()} for net in parents]
    control_checks = []
    for index, adapter in enumerate(parents):
        state = sources[index]
        adapter.model.load_state_dict(exchanged_state(state, state, groups, names), strict=True)
        for domain, data in pools.items():
            np.testing.assert_array_equal(predict_pool(adapter, data[1], batch), originals[index][domain])
            control_checks.append(f"self:{index}:{domain}")
    rows, per_cell = [], {}
    for domain, (ids, _, truth, _, _) in pools.items():
        band = config["lower_band"] - 1
        per_cell[f"{domain}_ids"] = ids
        per_cell[f"{domain}_true_lower"] = truth[:, :, band].max(axis=1)
        per_cell[f"{domain}_true_upper"] = truth[:, :, band+1].min(axis=1)
    for mask in range(maximum + 1):
        chosen = [name for bit, name in enumerate(names) if mask & (1 << bit)]
        a.model.load_state_dict(exchanged_state(*sources, groups, chosen), strict=True)
        for domain, data in pools.items():
            pred = predict_pool(a, data[1], batch)
            if mask in (0, maximum):
                np.testing.assert_array_equal(pred, originals[int(mask == maximum)][domain])
                control_checks.append(f"restore:{mask}:{domain}")
            metrics, details = score_pool(pred, data, config)
            rows.append({"domain": domain, "mask": mask, "donor_groups": "+".join(chosen), **metrics})
            for field, array in details.items():
                per_cell.setdefault(f"{domain}_{field}", []).append(array)
        if mask % 8 == 0:
            print(f"evaluated mask {mask}/{maximum}", flush=True)
    effects = {}
    for domain in pools:
        chosen = [r for r in rows if r["domain"] == domain]
        effects[domain] = {}
        for metric in ("margin_mae", "lower_mae", "upper_mae", "positive_upper_bias", "b2_last_mre_pct", "top_hits"):
            effects[domain][metric] = factorial_effects({r["mask"]: r[metric] for r in chosen}, names)
    gates = {}
    for domain, metrics in effects.items():
        change = metrics["margin_mae"]["donor_minus_base"]
        head = metrics["margin_mae"]["groups"]["projection"]
        gates[domain] = {"material_improvement": change < -config["min_effect"],
                         "supports_projection": change < -config["min_effect"] and all(
                             head[k] / change >= config["required_directional_fraction"] for k in ("install", "remove_cost"))}
    with (output / "metrics.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    np.savez_compressed(output / "per_cell.npz", **per_cell)
    metadata = {"experiment_id": config["experiment_id"], "k_points_sha256": a.k_points_sha256,
                "torch": str(torch.__version__), "device": str(device), "hardware": str(torch.cuda.get_device_name(device)) if str(device).startswith("cuda") else "CPU",
                "groups": groups, "control_checks": control_checks, "elapsed_s": perf_counter() - start,
                "config_sha256": file_sha256(config_path)}
    _json(output / "run.meta.json", metadata)
    _json(output / "metrics.json", effects)
    _json(output / "results.json", {"gates": gates, "endpoint_rows": [r for r in rows if r["mask"] in (0, maximum)]})
    print(json.dumps(gates), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    run(args.config, args.output, args.device)
