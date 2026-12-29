"""Dual-track, validation-only assessment of hybrid Bloch models."""

from pathlib import Path
import json
import numpy as np
import yaml

from phc2d.forward.checkpoints import read_full_cell_weights
from phc2d.forward.evaluation.domain_comparison import paired_bootstrap
from phc2d.models.registry import build_model
from phc2d.workflows.physics.k5_validation import gaps
from phc2d.workflows.physics.pwe_calibration import score


def physical_gate(rows, predictions):
    """The common misses have zero baseline recall. Count new errors separately."""
    relevant = [r for r in rows if r["label"] == "miss"]
    if len(relevant) != 33 or len({r["cell"] for r in relevant}) != 33:
        raise ValueError("Incomplete common miss cohort")
    selected = {tag: [r["cell"] for r in relevant if r["category"] == tag] for tag in "ABC"}
    opened = {tag: [i for i in ids if predictions[i] > 0] for tag, ids in selected.items()}
    n = len(selected["A"])
    return dict(
        cohort=selected,
        predicted_open=opened,
        recall=len(opened["A"]) / n if n else None,
        passed=bool(n and 5 * len(opened["A"]) >= 2 * n and not opened["B"]),
    )


def compare(w, t, baseline, seed):
    def errors(freqs):
        p, y = gaps(freqs) > 0, gaps(t) > 0
        return np.stack(((~p & y).sum(1), (p & ~y).sum(1)), axis=-1)

    def mre(freqs):
        return 100 * np.mean(abs((freqs[:, :, 1:] - t[:, :, 1:]) / t[:, :, 1:]), axis=(1, 2))

    delta = errors(w) - errors(baseline)
    rng = np.random.default_rng(seed)
    diffs = np.concatenate(
        [delta[rng.integers(len(t), size=(100, len(t)))].sum(1) for _ in range(100)]
    )
    return dict(
        counts_delta_fn_fp=delta.sum(0).tolist(),
        ci95_fn_fp=np.quantile(diffs, [0.025, 0.975], axis=0).T.tolist(),
        mre=paired_bootstrap(mre(w), mre(baseline), key=f"hybrid-{seed}"),
    )


def fixed_gate(result, ref):
    protected = np.array([4, 7, 8, 9]) - 1
    return bool(
        result["mre_pct"] <= 1.05 * ref["mre_pct"]
        and all(
            sum(result[name]) < sum(ref[name])
            and ((np.array(result[name]) - ref[name])[protected] <= 3).all()
            for name in ("fn", "fp")
        )
    )


def _points(source, old, cell):
    waves = []
    for resolution in (64, 96, 128):
        file = f"{cell}_{resolution}.npz"
        with np.load(source / file if (source / file).exists() else old / file) as data:
            waves.append(data["k"])
            waves.append(-data["k"])
    return np.unique(np.round(np.vstack(waves), 10), axis=0)


def _replay(model, x, rows, source, old, cutoff):
    from phc2d.physics.anisotropic_bloch_pwe import AnisotropicBlochOperator

    op = AnisotropicBlochOperator(
        tuple(x.shape[-2:]), max_g2=cutoff, num_bands=model.mean.shape[-1]
    )
    predictions = {}
    corrections = []
    for i, row in enumerate(rows):
        u = x[i : i + 1]
        theta = model.corrected_tensor(u)
        points = _points(source, old, row["cell"])
        freq = model.dispersion(u, k_points=points)
        width = gaps(freq.cpu().numpy())[0, row["band"] - 1]
        if not np.isfinite(width):
            raise ValueError("Nonfinite refined gap")
        predictions[row["cell"]] = float(width)
        if row["label"] == "miss":
            bare, _ = op.interface_tensor(u)
            components = theta if isinstance(theta, tuple) else (theta,)
            deltas = [(item - bare)[0].cpu().numpy() for item in components]
            corrections.append(deltas[0] if len(deltas) == 1 else np.stack(deltas))
    return predictions, np.stack(corrections)


def _translation(model, x, shifts):
    import torch

    def predict(u):
        return torch.cat([model(b) * model.std + model.mean for b in u.split(16)]).cpu().numpy()

    ref = predict(x)
    rows = []
    for shift in shifts:
        w = predict(x.roll(tuple(shift), (-2, -1)))
        rows.append(
            dict(
                shift=shift,
                max_freq=float(abs(w - ref).max()),
                max_gap=float(abs(gaps(w) - gaps(ref)).max()),
                flips=int(((gaps(w) > 0) != (gaps(ref) > 0)).sum()),
            )
        )
    return rows


def assess(output, source, baseline, *, device="cuda"):
    """Replay a reloaded checkpoint at the union of MPB refinement coordinates."""
    import torch
    import h5py

    output, source, baseline = map(Path, (output, source, baseline))
    cfg = yaml.safe_load((output / "config.resolved.yaml").read_text())
    refinement = yaml.safe_load((source / "config.resolved.yaml").read_text())
    if refinement["dataset"] != cfg["dataset"]:
        raise ValueError("K5 source differs")
    rows = json.loads((source / "results.json").read_text())
    roster = json.loads((source / "roster.json").read_text())
    if (
        sorted((r["cell"], r["band"], r["label"]) for r in rows) != sorted(map(tuple, roster))
        or len(rows) != 129
    ):
        raise ValueError("Missing F0 controls")
    rows.sort(key=lambda r: r["cell"])
    probe = json.loads((baseline / "translation_probe/manifest.json").read_text())
    with np.load(output / "predictions.npz") as data:
        w, t, k, idx = [data[key] for key in ("prediction", "truth", "k_points", "idx_val")]
    result = score(w, t)
    for name in "AB":
        with np.load(baseline / name / "predictions.npz") as prev:
            np.testing.assert_array_equal(idx, prev["idx_val"])
            np.testing.assert_allclose(t, prev["truth"], atol=1e-7)
            np.testing.assert_allclose(k, prev["k_points"], atol=1e-7)
            result["vs_" + name] = compare(w, t, prev["prediction"], cfg["experiment"]["seed"])
            if name == "A":
                result["fixed_pass"] = fixed_gate(result, score(prev["prediction"], t))
    model = build_model(
        cfg["model"]["name"],
        input_shape=(cfg["representation"]["resolution"],) * 2,
        output_shape=t.shape[1:],
        k_points=k,
        **cfg["model"]["params"],
    )
    model.load_state_dict(
        read_full_cell_weights(output / "model.pt", device="cpu", torch=torch)["state_dict"]
    )
    model = model.eval().to(device)

    with h5py.File(cfg["dataset"]["path"]) as data, torch.no_grad():
        grid = data[cfg["dataset"]["grid_field"]]
        ids = [r["cell"] for r in rows]
        if not set(ids + probe["idx_val"]).issubset(idx):
            raise ValueError("Validation only")
        x = torch.as_tensor(grid[ids], dtype=torch.float32, device=device)
        p, delta = _replay(
            model,
            x,
            rows,
            source,
            Path(refinement.get("resume", source)),
            cfg["model"]["params"]["max_g2"],
        )
        result["translation"] = _translation(
            model,
            torch.as_tensor(grid[probe["idx_val"]], dtype=torch.float32, device=device),
            probe["shifts"],
        )
        if cfg["experiment"]["experiment_id"] == "EXP-FWD-064":
            import torch
            boundary = torch.tensor([[0.5, 0.25], [-0.5, 0.25]], dtype=torch.float64, device=device)
            maximum = 0.0
            for batch in np.array_split(probe["idx_val"], 8):
                cells = torch.as_tensor(grid[batch], dtype=torch.float32, device=device)
                spectrum = model(cells, k_points=boundary)
                maximum = max(maximum, float((spectrum[:, 0] - spectrum[:, 1]).abs().max()))
            result["bz_periodicity_max_err"] = maximum
            previous = Path("runs/20261226/EXP-FWD-061_202612262043/Edge/predictions.npz")
            with np.load(previous) as prev:
                np.testing.assert_array_equal(idx, prev["idx_val"])
                np.testing.assert_allclose(t, prev["truth"], atol=1e-7)
                np.testing.assert_allclose(k, prev["k_points"], atol=1e-7)
                result["vs_061_Edge"] = compare(w, t, prev["prediction"], cfg["experiment"]["seed"])
    np.savez(
        output / "tensor_corrections.npz",
        delta=delta,
        cells=[r["cell"] for r in rows if r["label"] == "miss"],
    )
    result["refined_predictions"] = p
    result["physics"] = physical_gate(rows, p)
    result["passed"] = (
        result["fixed_pass"]
        and result["physics"]["passed"]
        and all(
            row["flips"] == 0 and max(row["max_freq"], row["max_gap"]) < 1e-6
            for row in result["translation"]
        )
    )
    if cfg["experiment"]["experiment_id"] == "EXP-FWD-064":
        result["controls"] = {
            label: {
                category: {
                    "predicted_open": sum(p[r["cell"]] > 0 for r in rows
                                          if r["label"] == label and r["category"] == category),
                    "total": sum(r["label"] == label and r["category"] == category for r in rows),
                }
                for category in "ABC"
            }
            for label in ("miss", "narrow", "wide", "false")
        }
        previous_physics = json.loads(
            Path("runs/20261226/EXP-FWD-061_202612262043/Edge/dual_track.json").read_text()
        )["refined_predictions"]
        result["control_reference_061"] = {}
        for label in ("narrow", "wide"):
            selected = [row for row in rows if row["label"] == label and row["category"] == "A"]
            previous_open = sum(previous_physics[str(row["cell"])] > 0 for row in selected)
            result["control_reference_061"][label] = previous_open
            result["passed"] &= result["controls"][label]["A"]["predicted_open"] >= previous_open
        result["passed"] &= (
            all(hi < 0 for lo, hi in result["vs_A"]["ci95_fn_fp"])
            and result["vs_A"]["mre"]["ci95_high_pp"] < 0
        )
        if cfg["model"]["params"].get("kinetic_window") is not None:
            result["passed"] &= result["bz_periodicity_max_err"] < 1e-6
    (output / "dual_track.json").write_text(json.dumps(result, indent=2))
    return result


def run_pilot(path):
    """Seed-zero paired study. Assess each completed arm before continuing."""
    import time
    from phc2d.workflows.physics.k5_validation import start_run
    from .band_pair_training import run_arm

    cfg = yaml.safe_load(Path(path).read_text())
    f0 = Path(cfg["f0"])
    rows = json.loads((f0 / "results.json").read_text())
    if len(rows) != 129 or not any(r["label"] == "miss" and r["category"] == "A" for r in rows):
        raise ValueError("Incomplete or unevaluable physical track")
    baseline = Path(cfg["baseline"])
    with np.load(cfg["bare"]) as bare, np.load(baseline / "A" / "predictions.npz") as reference:
        np.testing.assert_array_equal(reference["idx_val"], bare["idx"])
        np.testing.assert_allclose(reference["k_points"], bare["k"], atol=1e-7)
        results = {"bare": score(bare["w"], reference["truth"])}
    root = start_run(cfg)
    start = time.perf_counter()
    deadline = start + cfg["gpu_hours"] * 3600 - 180
    for name in cfg["arms"]:
        out = root / name
        out.mkdir()
        with (root / "run.log").open("a") as log:
            print(name, "start", time.time(), file=log)
        info = run_arm(cfg, name, cfg["seed"], out, deadline=deadline)
        report = assess(out, f0, baseline)
        results[name] = dict(
            best_epoch=info["best_epoch"], elapsed=time.perf_counter() - start, **report
        )
        (root / "results.json").write_text(json.dumps(results, indent=2))
        summary = {key: results[key]["passed"] for key in cfg["arms"] if key in results}
        (root / "metrics.json").write_text(
            json.dumps(dict(arms=summary, elapsed=time.perf_counter() - start))
        )
        with (root / "run.log").open("a") as log:
            print(name, summary, file=log)


if __name__ == "__main__":
    import sys

    run_pilot(sys.argv[1])
