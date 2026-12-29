"""Run paired readout/loss experiments with fixed splits, budgets and control arms."""

from __future__ import annotations

import argparse
import csv
import json
import math
import time
from pathlib import Path

import numpy as np
import yaml

from phc2d.data.full_cell_mixed import file_sha256
from phc2d.forward.evaluation.band_pair_diagnostics import evaluate_band_pairs
from phc2d.forward.training.history import plot_history, write_history
from phc2d.runs.core import (ensure_figures_dir, make_run_dir, write_metrics, write_resolved_config,
                             write_results, write_run_meta)
from phc2d.surrogates.full_cell import FrozenBandAdapter
from phc2d.workflows.forward.band_diagnostics.readout_space import replay, save_examples
from phc2d.workflows.forward.training_studies.band_pair_training import run_arm


def _read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _log(out, message):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {message}"
    print(line, flush=True)
    with (out / "run.log").open("a", encoding="utf-8") as stream:
        print(line, file=stream)


def load_reference(config):
    import h5py

    ref = config["reference"]
    root = Path(ref["run"])
    if not _read(root / "results.json")["reference_verified"]:
        raise ValueError("frozen replay failed")
    for name, field in (("metrics.json", "metrics_sha256"), ("predictions.npz", "predictions_sha256")):
        if file_sha256(root / name) != ref[field]:
            raise ValueError(f"unverified reference {name}")
    meta = _read(root / "run.meta.json")
    ds = config["dataset"]
    if (meta["dataset_sha256"] != ds["expected_dataset_sha256"]
            or meta["idx_val_hash"] != ds["expected_idx_val_hash"]
            or meta["k_points_sha256"] != config["k_points_sha256"]):
        raise ValueError("reference grid, dataset or split changed")
    with np.load(root / "predictions.npz") as data:
        arrays = {key: data[key] for key in ("idx_val", "truth", "k_points")}
    with h5py.File(ds["path"]) as h:
        np.testing.assert_array_equal(arrays["idx_val"], h["idx_val"][:])
        arrays["masks"] = h[ds["grid_field"]][arrays["idx_val"]]
    return arrays, _read(root / "metrics.json")["frozen"]


def check_arm(config, arm, seed, info, earlier):
    """Check budget, common randomness and matched head identity within one seed."""
    tr = config["training"]
    steps = math.ceil(tr["train_size"] / tr["effective_batch_size"]) * tr["max_epochs"]
    if (info["test_executed"] or info["selection_split"] != "validation" or info["arm"] != arm
            or info["seed"] != seed or info["epochs"] != tr["max_epochs"]
            or info["optimizer_steps"] != steps or info["samples_seen"] != tr["train_size"] * tr["max_epochs"]):
        raise ValueError(f"incomplete or mismatched arm {arm}")
    keys = ("initial_backbone_sha256", "train_subset_hash", "idx_val_hash", "idx_test_hash",
            "k_points_sha256", "dataset_sha256", "rng_history_sha256")
    for other, previous in earlier.items():
        for key in keys:
            if previous[key] != info[key]:
                raise ValueError(f"{arm} differs from {other} on {key}")
        if ("spectral_region_controls" in config["campaign"]
                and arm != "A" and other != "A"
                and previous["initial_head_sha256"] != info["initial_head_sha256"]):
            raise ValueError(f"unpaired initial head for {arm}, {other}")
        if "basis_controls" in config["campaign"]:
            if arm != "A" and other != "A":
                for key in ("initial_coefficients_sha256", "initial_basis_sha256"):
                    if previous[key] != info[key]:
                        raise ValueError(f"unpaired {key} for {arm}, {other}")
        elif (config["arms"][arm].get("dense_head_hidden_dim")
              == config["arms"][other].get("dense_head_hidden_dim")
              and config["arms"][arm].get("spectral_basis_mode")
              == config["arms"][other].get("spectral_basis_mode")
              and config["arms"][arm].get("head_kind")
              == config["arms"][other].get("head_kind")
              and config["arms"][arm].get("region_readout")
              == config["arms"][other].get("region_readout")):
            for key in ("initial_head_sha256", "architecture_fingerprint"):
                if previous[key] != info[key]:
                    raise ValueError(f"unpaired {key} for {arm}, {other}")


def assess(config, output, info, reference):
    """Evaluate the selected physical spectrum with an independent reload and batch size."""
    for filename, digest in (("predictions.npz", "predictions_sha256"), ("model.pt", "checkpoint_sha256"),
                             ("rng_history.csv", "rng_history_sha256"), ("config.resolved.yaml", "config_sha256")):
        if file_sha256(output / filename) != info[digest]:
            raise ValueError(f"arm artifact changed: {filename}")
    with np.load(output / "predictions.npz") as data:
        for key in ("idx_val", "truth", "k_points"):
            np.testing.assert_array_equal(data[key], reference[key])
        prediction = data["prediction"]
    adapter = FrozenBandAdapter(output / "model.pt", sha256=info["checkpoint_sha256"],
                                device=config["runtime"]["device"])
    again, timing = replay(adapter, reference["masks"], config["benchmark"])
    np.testing.assert_allclose(again, prediction, atol=2e-6, rtol=0)
    truth, idx = reference["truth"], reference["idx_val"]
    report, rows = evaluate_band_pairs(truth, prediction, **config["evaluation"])
    report["inference"] = timing
    report["reload_max_abs"] = float(abs(again - prediction).max())
    np.savez_compressed(output / "band_pairs.npz", idx_val=idx, **rows)
    save_examples(ensure_figures_dir(output), idx, truth, prediction, rows, {},
                  config["evaluation"]["target_pair"])
    with (output / "history.csv").open(encoding="utf-8") as stream:
        plot_history(output, list(csv.DictReader(stream)))
    write_metrics(output, report)
    return report


def measures(report):
    return dict(fn=report["micro"]["fn"], fp=report["micro"]["fp"],
                mre_pct=report["spectrum"]["mre_b2_last_pct"])


def _difference(lhs, rhs):
    """Recall is undefined for a split without narrow true gaps."""
    return None if lhs is None or rhs is None else lhs - rhs


def _control_kind(arms, rules):
    mappings = {
        "capacity_controls": ("ABCDEF", {"C": "E", "D": "F"}),
        "width_controls": ("ABCDEF", {"B": "E", "D": "F"}),
        "site_controls": ("ABCD", {"single": "B", "random": "D"}),
        "basis_controls": ("ABCD", {"fixed": "B", "residual": "C", "trainable": "D"}),
        "basis_edge_controls": ("ABCD", {"linear_edge": "B", "basis_mse": "C"}),
        "basis_dose_controls": ("ABCDE", {"basis_mse": "B", "full_edge": "E"}),
        "cell_weight_controls": ("ABCD", {"open": "C", "narrow": "D"}),
        "band_weight_controls": ("ABCD", {"open": "C", "narrow": "D"}),
        "region_controls": ("ABCD", {"shared": "B", "mean": "C", "attention": "D"}),
        "region_edge_controls": ("ABCD", {"base": "B", "small": "C", "large": "D"}),
        "spectral_region_controls": ("ABCD", {"spatial": "B", "spectral": "C", "spectral_edge": "D"}),
        "shape_controls": ("ABCD", {"uniform": "B", "double": "C", "quadruple": "D"}),
        "component_controls": ("ABCD", {"relative": "B", "spacing": "C", "shape": "D"}),
        "relative_controls": ("ABCD", {"edge": "B", "point": "C", "relative": "D"}),
        "translation_controls": ("ABCD", {"spatial": "B", "half": "C", "full": "D"}),
    }
    selected = [name for name in mappings if name in rules]
    if len(selected) > 1:
        raise ValueError(" and ".join(selected) + " are mutually exclusive")
    if not selected:
        return None
    key = selected[0]
    names, matched = mappings[key]
    if rules[key] != matched or set(arms) != set(names):
        raise ValueError(f"{key} requires arms {names} with {matched}")
    return key


def _check_relative_controls(config):
    region = dict(region_readout="attention", region_grid=[4, 4], region_heads=4,
                  translation_probability=1.0)
    sites = dict(alpha=0.05, beta=0.05, tolerance=1e-6, selection="predicted", predicted_top_k=4)
    expected = {
        "A": {"loss": "normalized_full_matrix_mse"},
        "B": {**region, "loss": dict(name="sampled_pair_edge_huber_v1", edge_weight=0.025)},
        "C": {**region, "loss": dict(name="joint_extrema_v1", **sites)},
        "D": {**region, "loss": dict(name="relative_extrema_v1", **sites)},
    }
    if config["experiment_id"] == "EXP-FWD-060":
        shape = dict(expected["D"]["loss"], component="shape", component_weight=0.05)
        expected["B"] = {**region, "loss": shape}
        for arm, weight in (("C", 2), ("D", 4)):
            expected[arm] = {**region, "loss": dict(shape, shape_open_weight=weight)}
    elif config["experiment_id"] == "EXP-FWD-059":
        expected["B"] = expected["D"]
        for arm, component in (("C", "spacing"), ("D", "shape")):
            loss = dict(expected["B"]["loss"], component=component, component_weight=0.05)
            expected[arm] = {**region, "loss": loss}
    params = config["model"]["params"]
    if (config["arms"] != expected or "translation_probability" in config["training"]
            or params.get("dropout") != 0 or "region_readout" in params
            or any(type(config["arms"][a]["translation_probability"]) is not float for a in "BCD")):
        raise ValueError("relative extrema require matched readouts, translation and site controls")


def campaign_arms(config):
    """Share the frozen arm order and matched controls across serial and Slurm execution."""
    experiment = config["experiment_id"]
    rules = config["campaign"]
    pilot, repeats, controls = {
        "EXP-FWD-041": ("ABCDEFG", "ABCD", None),
        "EXP-FWD-042": ("ABCD", "ABCD", None),
        "EXP-FWD-043": ("ABCD", "ABCD", None),
        "EXP-FWD-045": ("ABCDEF", "ABCDEF", "capacity_controls"),
        "EXP-FWD-046": ("ABCDEF", "ABCDEF", "width_controls"),
        "EXP-FWD-047": ("ABCD", "ABCD", "site_controls"),
        "EXP-FWD-048": ("ABCD", "ABCD", "basis_controls"),
        "EXP-FWD-049": ("ABCD", "ABCD", "basis_edge_controls"),
        "EXP-FWD-050": ("ABCDE", "ABCDE", "basis_dose_controls"),
        "EXP-FWD-051": ("ABCD", "ABCD", "cell_weight_controls"),
        "EXP-FWD-052": ("ABCD", "ABCD", "band_weight_controls"),
        "EXP-FWD-053": ("ABCD", "ABCD", "region_controls"),
        "EXP-FWD-054": ("ABCD", "ABCD", "region_edge_controls"),
        "EXP-FWD-055": ("ABCD", "ABCD", "spectral_region_controls"),
        "EXP-FWD-056": ("ABCD", "ABCD", "translation_controls"),
        "EXP-FWD-060": ("ABCD", "ABCD", "shape_controls"),
        "EXP-FWD-059": ("ABCD", "ABCD", "component_controls"),
        "EXP-FWD-058": ("ABCD", "ABCD", "relative_controls"),
        "EXP-FWD-057": ("ABCD", "ABCD", "region_edge_controls"),
    }.get(experiment, ("", "", None))
    if not pilot or set(config.get("arms") or {}) != set(pilot):
        raise ValueError(f"invalid arm set for {experiment}")
    if experiment in ("EXP-FWD-058", "EXP-FWD-059", "EXP-FWD-060"):
        _check_relative_controls(config)
    if experiment == "EXP-FWD-053":
        mse = "normalized_full_matrix_mse"
        arms = config["arms"]
        regional = {"loss", "region_readout", "region_grid", "region_heads"}
        if (config["model"]["params"].get("dropout") != 0
                or arms["A"] != {"loss": mse}
                or arms["B"] != {"loss": mse, "head_kind": "k_conditioned"}
                or any(set(arms[a]) != regional or arms[a]["loss"] != mse for a in "CD")
                or arms["C"]["region_readout"] != "mean"
                or arms["D"]["region_readout"] != "attention"
                or any(arms["C"][key] != arms["D"][key]
                       for key in ("region_grid", "region_heads"))):
            raise ValueError("region-query arms differ from frozen controls")
    if experiment in {"EXP-FWD-054", "EXP-FWD-057"}:
        arms = config["arms"]
        mse = "normalized_full_matrix_mse"
        keys = {"loss", "region_readout", "region_grid", "region_heads"}
        if experiment == "EXP-FWD-057":
            keys.add("translation_probability")
            if ("translation_probability" in config["training"]
                    or any(type(arms[a].get("translation_probability")) is not float
                           or arms[a]["translation_probability"] != 1.0
                           or arms[a].get("region_grid") != [4, 4]
                           or arms[a].get("region_heads") != 4 for a in "BCD")):
                raise ValueError("translation-edge arms require matched full translation")
        if (config["model"]["params"].get("dropout") != 0
                or arms["A"] != {"loss": mse}
                or any(set(arms[a]) != keys or arms[a]["region_readout"] != "attention"
                       for a in "BCD")
                or arms["B"]["loss"] != mse
                or any(arms[a][key] != arms["B"][key] for a in "CD"
                       for key in ("region_grid", "region_heads"))):
            raise ValueError("region-edge arms differ from frozen controls")
        weights = []
        for a in "CD":
            loss = arms[a]["loss"]
            if (not isinstance(loss, dict) or set(loss) != {"name", "edge_weight"}
                    or loss["name"] != "sampled_pair_edge_huber_v1"
                    or type(loss["edge_weight"]) not in (int, float)
                    or not math.isfinite(loss["edge_weight"])):
                raise ValueError("region-edge arms require finite edge weights")
            weights.append(loss["edge_weight"])
        if not 0 < weights[0] < weights[1]:
            raise ValueError("region-edge weights must be positive and increasing")
        if experiment == "EXP-FWD-057" and weights != [0.025, 0.05]:
            raise ValueError("translation-edge weights must match EXP-FWD-054")
    if experiment == "EXP-FWD-055":
        arms = config["arms"]
        mse = "normalized_full_matrix_mse"
        keys = {"loss", "region_readout", "region_grid", "region_heads"}
        edge = {"name": "sampled_pair_edge_huber_v1", "edge_weight": 0.05}
        if (config["model"]["params"].get("dropout") != 0
                or arms["A"] != {"loss": mse}
                or any(set(arms[a]) != keys for a in "BCD")
                or arms["B"]["region_readout"] != "attention"
                or any(arms[a]["region_readout"] != "spectral_attention" for a in "CD")
                or arms["B"]["loss"] != mse or arms["C"]["loss"] != mse
                or arms["D"]["loss"] != edge
                or any(arms[a][key] != arms["B"][key] for a in "CD"
                       for key in ("region_grid", "region_heads"))):
            raise ValueError("spectral-region arms differ from frozen controls")
    if experiment == "EXP-FWD-056":
        base = {"loss": "normalized_full_matrix_mse"}
        spatial = dict(base, region_readout="attention", region_grid=[4, 4], region_heads=4)
        expected = dict(A=base, B=spatial, C=dict(spatial, translation_probability=0.5),
                        D=dict(spatial, translation_probability=1.0))
        if (config["arms"] != expected or config["model"]["params"].get("dropout") != 0
                or type(config["arms"]["D"]["translation_probability"]) is not float
                or "translation_probability" in config["training"]):
            raise ValueError("translation arms differ from frozen controls")
    if experiment != "EXP-FWD-041" and (
        rules["pilot_seed"] != 0 or rules["confirmation_seeds"] != [1, 2]
    ):
        raise ValueError(f"{experiment} requires seed 0 followed by seeds 1 and 2")
    if _control_kind(config["arms"], rules) != controls:
        raise ValueError(f"{experiment} expects {controls} as its control mapping")
    return pilot, repeats


def candidate_arms(rules):
    """Exclude arms reserved for attribution from promotion."""
    if "site_controls" in rules:
        return ("C",)
    if "basis_edge_controls" in rules:
        return ("D",)
    if any(key in rules for key in ("basis_dose_controls", "cell_weight_controls",
                                     "band_weight_controls", "region_controls", "region_edge_controls",
                                     "spectral_region_controls", "translation_controls", "relative_controls", "component_controls", "shape_controls")):
        return ("C", "D")
    return ("B", "D") if "width_controls" in rules else ("B", "C", "D")


def contrast(arms, frozen, rules):
    """Separate relative improvement from absolute engineering goals."""
    controls = _control_kind(arms, rules)
    names = ("ABCDEF" if controls in ("capacity_controls", "width_controls")
             else "ABCDE" if controls == "basis_dose_controls" else "ABCD")
    stats = {arm: measures(arms[arm]) for arm in names}
    if controls:
        for arm in names:
            stats[arm]["narrow_recall"] = arms[arm]["width_bins"]["(0,0.005]"]["recall"]
            if controls in ("site_controls", "basis_controls", "basis_edge_controls",
                            "basis_dose_controls", "cell_weight_controls", "band_weight_controls",
                            "region_controls", "region_edge_controls", "spectral_region_controls",
                            "translation_controls", "relative_controls", "component_controls", "shape_controls"):
                for key in ("fn_at_true", "fn_after_search"):
                    stats[arm][key] = arms[arm]["micro"][key]
    effects = {}
    for key in stats["A"]:
        a, b, c, d = (stats[k][key] for k in "ABCD")
        if controls == "basis_dose_controls":
            e = stats["E"][key]
            effects[key] = {
                "C-A": _difference(c, a), "D-A": _difference(d, a),
                "C-B": _difference(c, b), "D-B": _difference(d, b),
                "E-B": _difference(e, b), "D-C": _difference(d, c),
                "E-D": _difference(e, d),
            }
            continue
        if controls in ("cell_weight_controls", "band_weight_controls", "region_controls",
                        "region_edge_controls", "spectral_region_controls", "translation_controls", "relative_controls", "component_controls", "shape_controls"):
            effects[key] = {
                "B-A": _difference(b, a), "C-A": _difference(c, a),
                "D-A": _difference(d, a), "C-B": _difference(c, b),
                "D-B": _difference(d, b), "D-C": _difference(d, c),
            }
            continue
        if controls == "basis_controls":
            effects[key] = {
                "B-A": _difference(b, a), "C-A": _difference(c, a),
                "D-A": _difference(d, a), "C-B": _difference(c, b), "D-B": _difference(d, b),
            }
            continue
        if controls == "site_controls":
            effects[key] = {
                "B-A": _difference(b, a), "C-A": _difference(c, a),
                "C-B": _difference(c, b), "C-D": _difference(c, d), "D-A": _difference(d, a),
            }
            continue
        ba, dc = _difference(b, a), _difference(d, c)
        effects[key] = {"B-A": ba, "C-A": _difference(c, a), "D-C": dc,
                        "interaction": _difference(dc, ba)}
        if controls == "basis_edge_controls":
            effects[key]["D-A"] = _difference(d, a)
        if controls == "capacity_controls":
            e, f = stats["E"][key], stats["F"][key]
            fe = _difference(f, e)
            effects[key].update({"C-E": _difference(c, e), "D-F": _difference(d, f),
                                 "F-E": fe, "capacity_interaction": _difference(dc, fe)})
        elif controls == "width_controls":
            e, f = stats["E"][key], stats["F"][key]
            be, df = _difference(b, e), _difference(d, f)
            effects[key].update({
                "D-A": _difference(d, a), "B-E": be, "D-F": df,
                "E-A": _difference(e, a), "F-C": _difference(f, c),
                "width_interaction": _difference(df, be),
            })
    base = measures(arms["A"])
    comparisons = {}
    for name, report in arms.items():
        current = measures(report)
        gates = {
            "fewer_fn": current["fn"] < base["fn"],
            "fewer_fp": current["fp"] < base["fp"],
            "mre": current["mre_pct"] <= base["mre_pct"] * (1 + rules["max_mre_relative_regression"]),
        }
        for pair in rules["protected_pairs"]:
            gates[pair] = all(report["per_pair"][pair][k] <= arms["A"]["per_pair"][pair][k]
                              + rules["max_pair_extra_errors"] for k in ("fn", "fp"))
        goals = rules["goals"]
        actual = dict(recall=report["micro"]["recall"], precision=report["micro"]["precision"],
                      narrow_recall=report["width_bins"]["(0,0.005]"]["recall"])
        comparisons[name] = dict(
            checks=gates, eligible=name in candidate_arms(rules) and all(gates.values()),
            goals_met={"mre_pct": current["mre_pct"] <= goals["mre_pct"],
                       **{k: v is not None and v >= goals[k] for k, v in actual.items()}},
            change_vs_040={k: current[k] - measures(frozen)[k] for k in base},
        )
    return dict(effects=effects, arms=comparisons,
                eligible=[a for a in comparisons if comparisons[a]["eligible"]])


def history_row(info, metrics):
    return dict(seed=info["seed"], arm=info["arm"], best_epoch=info["best_epoch"],
                **measures(metrics), recall=metrics["micro"]["recall"],
                precision=metrics["micro"]["precision"],
                narrow_recall=metrics["width_bins"]["(0,0.005]"]["recall"],
                training_seconds=info["training_seconds"])


def campaign_result(rules, reports, completed_arms):
    """Require a complete pilot and every predeclared repeat before promotion."""
    pilot = reports[str(rules["pilot_seed"])]["eligible"]
    required = [rules["pilot_seed"], *(rules["confirmation_seeds"] if pilot else [])]
    if list(reports) != [str(seed) for seed in required]:
        raise ValueError("incomplete or unexpected seed set")
    survivors = set(pilot)
    for report in reports.values():
        if not set(report["eligible"]).issubset(candidate_arms(rules)):
            raise ValueError("control arm listed as a promotion candidate")
        survivors.intersection_update(report["eligible"])
    return dict(usage="validation_only", pilot_eligible=pilot,
                repeated_improvement=sorted(survivors) if len(reports) >= 3 else [],
                completed_arms=completed_arms, completed_seeds=list(reports),
                physical_validation=False, test_executed=False)


def _run_seed(config, out, seed, names, reference, frozen, history, deadline):
    summaries, details = {}, {}
    for arm in names:
        dest = out / f"seed_{seed}" / arm
        _log(out, f"seed={seed} arm={arm} start")
        if (dest / "results.json").is_file():
            info = _read(dest / "results.json")
        else:
            info = run_arm(config, arm, seed, dest, deadline=deadline)
        check_arm(config, arm, seed, info, details)
        details[arm] = info
        metrics = assess(config, dest, info, reference)
        summaries[arm] = metrics
        history.append(history_row(info, metrics))
        write_history(out / "history.csv", history)
        _log(out, f"seed={seed} arm={arm} evaluated {measures(metrics)}")
    return contrast(summaries, frozen, config["campaign"])


def _budget(out, phase, hours):
    """Keep a fixed wall deadline across interrupted attempts."""
    path = out / f"{phase}.deadline"
    if not path.exists():
        path.write_text(str(time.time() + 3600 * hours), encoding="ascii")
    return time.perf_counter() + float(path.read_text(encoding="ascii")) - time.time()


def run_campaign(config_path: Path, resume: Path | None = None):
    import fcntl
    import torch

    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    rules = config["campaign"]
    pilot_arms, repeat_arms = campaign_arms(config)
    device = config["runtime"]["device"]
    if torch.cuda.get_device_name(device) != rules["gpu_name"]:
        raise ValueError("unexpected GPU, check WSL CUDA device order")
    torch.backends.cuda.matmul.allow_tf32 = torch.backends.cudnn.allow_tf32 = False
    snapshot = yaml.safe_dump(config, sort_keys=True, allow_unicode=True)
    out = resume if resume else make_run_dir(config["experiment_id"])
    print(out, flush=True)
    with (out / "run.log").open("a" if resume else "x", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if resume:
            if (out / "config.resolved.yaml").read_text(encoding="utf-8") != snapshot:
                raise ValueError("refusing a different campaign on resume")
            if (out / "results.json").exists():
                raise FileExistsError(f"already complete: {out}")
        else:
            write_resolved_config(out, snapshot)
            ensure_figures_dir(out)
            write_run_meta(out, dict(experiment_id=config["experiment_id"], config_sha256=file_sha256(config_path),
                                     gpu=rules["gpu_name"], torch=str(torch.__version__),
                                     split="validation", test_executed=False))
        try:
            reference, frozen = load_reference(config)
            history, reports = [], {}
            seed = rules["pilot_seed"]
            pilot = _run_seed(config, out, seed, pilot_arms, reference, frozen, history,
                              _budget(out, "pilot", rules["pilot_hours"]))
            reports[str(seed)] = pilot
            write_metrics(out, reports)
            if pilot["eligible"]:
                deadline = _budget(out, "confirmation", rules["confirmation_hours"])
                for other in rules["confirmation_seeds"]:
                    report = _run_seed(config, out, other, repeat_arms, reference, frozen, history, deadline)
                    reports[str(other)] = report
                    write_metrics(out, reports)
            result = campaign_result(rules, reports, len(history))
            write_results(out, result)
            _log(out, f"completed {result}")
            return result
        except BaseException as exc:
            _log(out, f"stopped {exc!r}")
            raise


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--config", type=Path, required=True)
    cli.add_argument("--resume", type=Path)
    args = cli.parse_args()
    run_campaign(args.config, args.resume)
