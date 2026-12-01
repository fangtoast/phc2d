"""Compare reciprocal readouts on a frozen validation split and inverse design pool."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np
import torch
import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.models.band.reciprocal_readout import fold_reciprocal_readout_, opposite_wavevector_indices
from phc2d.surrogates.full_cell import FrozenBandAdapter


def inputs(config):
    for name in ("k5", "candidate"):
        if file_sha256(Path(config[name + "_file"])) != config[name + "_sha256"]:
            raise ValueError(f"{name} source identity changed")
    with h5py.File(config["k5_file"]) as f:
        ids = np.sort(f["idx_val"][:])
        k = f["k_points"][:]
        native = (ids, f["material_area_fraction_grid_64"][ids], f["Wh"][ids])
    with np.load(config["candidate_file"]) as f:
        if not np.array_equal(k, f["k_points"]) or not np.array_equal(f["ids"], f["eligible"]):
            raise ValueError("candidate axes differ from the frozen evaluation contract")
        inverse = (f["ids"], f["mask"], f["Wh"])
    if hashlib.sha256(k.astype(np.float32).tobytes()).hexdigest() != config["k_points_sha256"]:
        raise ValueError("wavevector hash mismatch")
    return k, {"k5_validation": native, "dat199": inverse}


def score(pred, true, ids, partners, target):
    b = target["lower_band"] - 1
    cols = [b, b + 1]
    row = np.arange(len(true))
    endpoints, true_edges, position_terms, value_terms = [], [], [], []
    for band, reduce_id in zip(cols, (np.argmax, np.argmin), strict=True):
        kpred = reduce_id(pred[:, :, band], axis=1)
        ktrue = reduce_id(true[:, :, band], axis=1)
        at_pred = true[row, kpred, band]
        at_true = true[row, ktrue, band]
        edge = pred[row, kpred, band]
        endpoints.append(edge)
        true_edges.append(at_true)
        position_terms.append(at_pred - at_true)
        value_terms.append(edge - at_pred)
    edge, truth = np.column_stack(endpoints), np.column_stack(true_edges)
    location, value = np.column_stack(position_terms), np.column_stack(value_terms)
    np.testing.assert_allclose(location + value, edge - truth, atol=1e-7)
    f, budget = target["frequency"], target["shortlist"]
    margin = np.minimum(f - edge[:, 0], edge[:, 1] - f)
    true_margin = np.minimum(f - truth[:, 0], truth[:, 1] - f)
    order = np.lexsort((ids, -margin))
    hit, expected = margin > 0, true_margin > 0
    pair_error = abs(pred - pred[:, partners, :])[:, :, cols]
    return {
        "bands_2plus_mre_pct": float((abs(pred[:, :, 1:] - true[:, :, 1:]) /
                                     np.maximum(abs(true[:, :, 1:]), 1e-8)).mean() * 100),
        "edge_mae": abs(edge - truth).mean(0).tolist(),
        "position_term_mae": abs(location).mean(0).tolist(),
        "frequency_at_predicted_extremum_mae": abs(value).mean(0).tolist(),
        "mean_predicted_pair_discrepancy": pair_error.mean(axis=(0, 1)).tolist(),
        "margin_mae": float(abs(margin - true_margin).mean()),
        "top_hits": int(expected[order[:budget]].sum()),
        "top_ids": ids[order[:budget]].tolist(),
        "tp": int((hit & expected).sum()), "fp": int((hit & ~expected).sum()),
        "fn": int((~hit & expected).sum()), "tn": int((~hit & ~expected).sum()),
    }, np.column_stack((ids, *edge.T, *truth.T, *location.T, *value.T))


def run(config_path, out, device):
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    k, domains = inputs(config)
    p = opposite_wavevector_indices(k, atol=config["k_coordinate_tolerance"])
    target = config["target"]
    b = target["lower_band"] - 1
    label_error = {name: float(abs(true[:, :, b:b + 2] - true[:, p, b:b + 2]).max())
                   for name, (_, _, true) in domains.items()}
    raw, metrics, decision = {}, {}, {}
    for model, identity in config["models"].items():
        adapter = FrozenBandAdapter(identity["path"], sha256=identity["sha256"], device=device)
        if adapter.k_points_sha256 != config["k_points_sha256"] or adapter.model.head_kind != "dense":
            raise ValueError("expected a dense head on the frozen grid")
        projection = adapter.model.head.projection
        linear = projection[-1] if isinstance(projection, torch.nn.Sequential) else projection
        original = {}
        metrics[model] = {name: {} for name in domains}
        for method in ("original", "reciprocal"):
            if method == "reciprocal":
                fold_reciprocal_readout_(linear, adapter.mean, adapter.std, p)
            for domain, (ids, x, true) in domains.items():
                pred = np.concatenate([adapter.predict(x[i:i+32]) for i in range(0, len(x), 32)])
                report, rows = score(pred, true, ids, p, target)
                if method == "original":
                    original[domain] = pred
                else:
                    baseline = original[domain]
                    reference = (baseline + baseline[:, p, :]) * 0.5
                    delta = np.max(abs(pred - reference))
                    if delta > config["readout_equivalence_atol"]:
                        raise ValueError(f"{model}/{domain}: readout equivalence error {delta}")
                    report["physical_average_equivalence_max"] = float(delta)
                raw[f"{model}_{domain}_{method}"] = rows
                metrics[model][domain][method] = report
        decision[model] = all(
            label_error[name] <= config["label_pair_max_error"]
            and values["reciprocal"]["margin_mae"] <= values["original"]["margin_mae"] *
            (1 - config["minimum_relative_margin_mae_gain"])
            and values["reciprocal"]["top_hits"] >= values["original"]["top_hits"]
            for name, values in metrics[model].items()
        )
    out.mkdir(parents=True, exist_ok=True)
    payloads = {
        "metrics": metrics,
        "results": {"passes_both_domains": decision, "max_true_target_band_pair_error": label_error},
        "run.meta": {"device": str(device), "torch_version": str(torch.__version__), "tf32": False,
                     "gpu": torch.cuda.get_device_name(device) if str(device).startswith("cuda") else None,
                     "self_paired_k": int((p == np.arange(len(k))).sum()),
                     "opposite_k_index": p.tolist(), "config_sha256": file_sha256(config_path),
                     "per_row_fields": ["source_id", "predicted_lower", "predicted_upper", "true_lower",
                                        "true_upper", "position_lower", "position_upper", "frequency_lower",
                                        "frequency_upper"]},
    }
    for name, values in payloads.items():
        (out / f"{name}.json").write_text(json.dumps(values, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (out / "config.resolved.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    np.savez_compressed(out / "edge_terms.npz", **raw)
    return payloads["results"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    print(json.dumps(run(args.config, args.output, args.device), indent=2))
