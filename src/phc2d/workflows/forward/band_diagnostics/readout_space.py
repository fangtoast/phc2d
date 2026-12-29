"""Replay an identified dense readout and measure representation errors on a fixed grid."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.forward.datasets import read_full_cell_contract
from phc2d.forward.evaluation.band_pair_diagnostics import evaluate_band_pairs
from phc2d.forward.evaluation.readout_projection import affine_space, reconstruct, training_pca
from phc2d.plot.api import plot_band_overlay
from phc2d.runs.core import (
    ensure_figures_dir, make_run_dir, write_metrics, write_resolved_config, write_results,
    write_run_meta,
)
from phc2d.surrogates.full_cell import FrozenBandAdapter


def replay(adapter, masks, benchmark):
    """Time complete predictions with host inputs and outputs after warmup."""
    size = benchmark["batch_size"]
    for _ in range(benchmark["warmup"]):
        adapter.predict(masks[:size])
        adapter.predict(masks[:1])
    ms = []
    for i in range(benchmark["repeats"]):
        start = perf_counter()
        adapter.predict(masks[[i % len(masks)]])
        ms.append((perf_counter() - start) * 1000)
    start = perf_counter()
    spectra = np.concatenate([adapter.predict(masks[i:i+size]) for i in range(0, len(masks), size)])
    elapsed = perf_counter() - start
    return spectra, dict(batch_size=size, batch_samples_per_s=len(masks)/elapsed,
                         batch_seconds=elapsed, one_ms_p50=float(np.median(ms)),
                         one_ms_p95=float(np.percentile(ms, 95)), single_samples_ms=ms)


def verify_reference(config, idx, truth, prediction, metrics, arrays):
    """Validate order, archived frequencies and strictly signed decisions before comparing heads."""
    ref = config["reference"]
    for name in ("predictions", "edges"):
        if file_sha256(Path(ref[name])) != ref[name + "_sha256"]:
            raise ValueError(f"reference {name} hash mismatch")
    with np.load(ref["predictions"]) as f:
        old = f["base_k5_val"]
    with np.load(ref["edges"]) as f:
        edges = f["global_local_k5_validation_original"]
    np.testing.assert_array_equal(idx, edges[:, 0])
    n = config["evaluation"]["target_pair"]
    j = n - 1
    current = np.column_stack([arrays[k][:, j] for k in
                               ("pred_lower", "pred_upper", "true_lower", "true_upper")])
    np.testing.assert_allclose(prediction, old, atol=ref["atol"], rtol=0)
    np.testing.assert_allclose(current, edges[:, 1:5], atol=ref["atol"], rtol=0)
    pair = metrics["per_pair"][f"B{n}-B{n+1}"]
    for scope, actual in (("target", pair), ("micro", metrics["micro"]), ("coverage", metrics["coverage"])):
        for field, expected in ref[scope].items():
            if actual[field] != expected:
                raise ValueError(f"{scope}/{field}: expected {expected}, got {actual[field]}")
    examples = {}
    for row, kind in ref["examples"].items():
        i = np.flatnonzero(idx == row).item()
        g, gh = (float(arrays[k][i, j]) for k in ("true_gap", "pred_gap"))
        if (g > 0, gh > 0) != {"fn": (True, False), "fp": (False, True)}[kind]:
            raise ValueError(f"wrong error type at {row}")
        examples[str(row)] = dict(kind=kind, true_gap=g, pred_gap=gh)
    return dict(examples=examples, cells=len(truth),
                archived_spectrum_max_abs=float(np.max(np.abs(prediction - old))),
                archived_edges_max_abs=float(np.max(np.abs(current - edges[:, 1:5]))))


def readout_spaces(head, train, mean, std, ranks):
    """Fit comparison spaces independent of validation labels."""
    tensors = (head.projection.weight, head.projection.bias, head.norm.weight, head.norm.bias)
    offset, q = affine_space(*(x.detach().cpu().numpy() for x in tensors))
    yield "linear_space", offset, q
    z = ((train - mean) / std).reshape(len(train), -1)
    center, basis = training_pca(z)
    for r in dict.fromkeys([q.shape[1], *ranks]):
        if not 0 < r <= min(z.shape):
            raise ValueError(f"PCA rank {r} outside training dimensions")
        yield f"pca_{r}", center, basis[:, :r]


def measure_spaces(config, adapter, train, truth, prediction, original, out):
    mean, std = (x.detach().cpu().numpy().astype(np.float64) for x in (adapter.mean, adapter.std))
    metrics = {}
    true = original["true_gap"] > 0
    pred = original["pred_gap"] > 0
    for name, center, q in readout_spaces(adapter.model.head, train, mean, std, config["pca_ranks"]):
        if name == "linear_space":
            back = reconstruct(prediction, mean, std, center, q)
            np.testing.assert_allclose(back, prediction, atol=config["reference"]["atol"], rtol=0)
        estimate = reconstruct(truth, mean, std, center, q)
        report, rows = evaluate_band_pairs(truth, estimate, **config["evaluation"])
        positive = rows["pred_gap"] > 0
        report.update(rank=q.shape[1], original_fn_retained=int((true & ~pred & ~positive).sum()),
                      original_fp_retained=int((~true & pred & positive).sum()))
        metrics[name] = report
        np.savez_compressed(out / f"{name}.npz", center=center, basis=q, reconstructed_gap=rows["pred_gap"])
    return metrics


def save_examples(figures, ids, truth, prediction, rows, examples, target_pair):
    """Use k indices as sample IDs, not a high-symmetry path."""
    j = target_pair - 1
    selected = [(np.flatnonzero(ids == row).item(), j, kind) for row, kind in examples.items()]
    for label in ("fn_at_true", "fn_after_search"):
        candidates = np.argwhere(rows[label])
        if len(candidates):
            i, band = max(candidates, key=lambda t: rows["true_gap"][tuple(t)])
            selected.append((i, band, label))
    for i, b, kind in selected:
        title = (f"K5 #{ids[i]}   B{b+1}-B{b+2}   {kind}\n"
                 f"MPB gap {rows['true_gap'][i,b]:+.5f}    predicted {rows['pred_gap'][i,b]:+.5f}")
        plot_band_overlay(truth[i, :, b:b+2], figures / f"{kind}_{ids[i]}_B{b+1}.png",
                          prediction=prediction[i, :, b:b+2], title=title)


def load_inputs(config):
    import h5py

    contract = read_full_cell_contract(config)
    ids = contract["idx_val"]
    combined = np.concatenate([contract[k] for k in ("idx_train", "idx_val", "idx_test")])
    if len(np.unique(combined)) != len(combined) or contract["full_dataset_final_fit"]:
        raise ValueError("overlapping or repeated split indices")
    if contract["k_points_sha256"] != config["k_points_sha256"]:
        raise ValueError("wavevector order mismatch")
    with h5py.File(contract["path"]) as h:
        train = h["Wh"][contract["selected_train"]]
        truth = h["Wh"][ids]
        masks = h[contract["grid_field"]][ids]
        for field in ("geometry_hash", "content_hash_r64"):
            hashes = h[field][:]
            if len(np.unique(hashes[combined])) != len(combined):
                raise ValueError(f"repeated {field} on frozen splits")
    return contract, train, truth, masks


def run(config_path: Path):
    import torch

    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    device = config["device"]
    if torch.cuda.get_device_name(device) != config["gpu_name"]:
        raise ValueError("check WSL CUDA device order before replay")
    torch.backends.cuda.matmul.allow_tf32 = torch.backends.cudnn.allow_tf32 = False
    out = make_run_dir(config["experiment_id"])
    with (out / "run.log").open("x", encoding="utf-8") as log:
        print(f"start {config_path}", file=log)
    write_resolved_config(out, yaml.safe_dump(config, sort_keys=False))
    print(out, flush=True)
    c, train, truth, masks = load_inputs(config)
    ids = c["idx_val"]
    adapter = FrozenBandAdapter(config["checkpoint"], sha256=config["checkpoint_sha256"], device=device)
    if adapter.model_name != config["model_name"] or adapter.k_points_sha256 != c["k_points_sha256"]:
        raise ValueError("checkpoint contract mismatch")
    for param, key in ((adapter.mean, "target_mean"), (adapter.std, "target_std")):
        np.testing.assert_allclose(param.cpu().numpy(), c[key], rtol=1e-6, atol=1e-8)
    write_run_meta(out, dict(
        config_sha256=file_sha256(config_path), model=adapter.model_name, checkpoint=adapter.checkpoint_sha256,
        gpu=torch.cuda.get_device_name(device), torch=str(torch.__version__), split="validation",
        **{k: v for k, v in c.items() if k.endswith(("_sha256", "_hash"))},
    ))
    prediction, timing = replay(adapter, masks, config["benchmark"])
    metrics, rows = evaluate_band_pairs(truth, prediction, **config["evaluation"])
    reference = verify_reference(config, ids, truth, prediction, metrics, rows)
    projections = measure_spaces(config, adapter, train, truth, prediction, rows, out)
    np.savez_compressed(out / "predictions.npz", prediction=prediction, truth=truth,
                        idx_val=ids, k_points=c["k_points"])
    np.savez_compressed(out / "band_pairs.npz", idx_val=ids, **rows)
    save_examples(ensure_figures_dir(out), ids, truth, prediction, rows,
                  config["reference"]["examples"], config["evaluation"]["target_pair"])
    with (out / "history.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["source", "uses_validation_truth_to_fit", "mre_pct", "fn", "fp"])
        for key, item in {"frozen": metrics, **projections}.items():
            writer.writerow([key, key != "frozen", item["spectrum"]["mre_b2_last_pct"],
                             item["micro"]["fn"], item["micro"]["fp"]])
    write_metrics(out, dict(frozen=metrics, projection_oracles=projections, inference=timing))
    result = dict(reference_verified=True, use="validation_diagnostic", **reference)
    write_results(out, result)
    with (out / "run.log").open("a", encoding="utf-8") as log:
        print(json.dumps(result), file=log)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    print(run(parser.parse_args().config))
