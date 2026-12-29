"""Discovery and verification workflows for EXP-PHY-010 high-order multi-valley Bloch-PWE laws.

Provides:
- ``fit_multivalley_pwe_law_spec``: fits frozen ``MultiValleyPWELawSpec`` laws (pure
  isotropic PWE, pure Ho-Chan-Soukoulis anisotropic tensor PWE, or hybrid
  anisotropic tensor PWE + four-wave ``M2_HO_TRI`` truncation residual).
- ``run_multivalley_pwe_discovery_suite``: executes 5-fold lineage-grouped CV across
  B1-B10, reciprocal-cutoff scaling (``max_g2``), zero-shot cross-generator transfer
  (``EXP-INV-034``), and deterministic candidate export for binary boundary-edit MPB tests.

Heavy dependencies (``torch``) remain lazy-imported inside workflow functions.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
import time
from typing import Any, Mapping, Sequence

import numpy as np

from phc2d.inverse.generative.multivalley_laws import MultiValleyPWELawSpec
from phc2d.physics.anisotropic_bloch_pwe import (
    AnisotropicBlochOperator,
    DEFAULT_ENVELOPE_TEMPERATURES,
    make_circular_g_basis,
    resolve_multivalley_feature_names,
)
from phc2d.workflows.inverse.physlaw_discovery import (
    assign_group_kfold,
    group_bootstrap_ci,
    mask_sha256,
    r2_score_safe,
    ridge_fit_predict,
)
from phc2d.workflows.inverse.physlaw_extended_discovery import (
    extract_extended_differentiable_features,
    fit_extended_analytic_law_spec,
    resolve_extended_tier_columns,
)


def fit_multivalley_pwe_law_spec(
    lower_band: int,
    feature_matrix: Mapping[str, np.ndarray],
    y_width: np.ndarray,
    y_center: np.ndarray,
    *,
    grid_shape: tuple[int, int] = (64, 64),
    k_grid_side: int = 9,
    max_g2: int = 25,
    anisotropic: bool = True,
    sigma_px: float = 0.55,
    include_spectral_residual: bool = True,
    alpha: float = 1e-1,
    trust_quantile: float = 0.95,
    envelope_temperatures: Sequence[float] = DEFAULT_ENVELOPE_TEMPERATURES,
    metadata: Mapping[str, Any] | None = None,
) -> MultiValleyPWELawSpec:
    """Fit a frozen ``MultiValleyPWELawSpec`` via standardized ridge regression."""
    mv_cols = resolve_multivalley_feature_names(
        k_grid_side, envelope_temperatures=envelope_temperatures
    )
    cols = (
        mv_cols + resolve_extended_tier_columns("M2_HO_TRI")
        if include_spectral_residual
        else mv_cols
    )
    x = np.column_stack([feature_matrix[c] for c in cols]).astype(np.float64)
    yw = np.asarray(y_width, dtype=np.float64)
    yc = np.asarray(y_center, dtype=np.float64)
    if len(x) != len(yw) or len(x) != len(yc):
        raise ValueError("feature_matrix row count must match y_width and y_center")

    mu = x.mean(axis=0)
    sigma = np.maximum(x.std(axis=0), 1e-6)
    z = (x - mu) / sigma
    _, w_std, w_int = ridge_fit_predict(z, yw, z[:1], alpha=float(alpha))
    _, c_std, c_int = ridge_fit_predict(z, yc, z[:1], alpha=float(alpha))

    # Fold standardization into raw-feature coefficients while keeping (mu, sigma) for D_b.
    w_raw = w_std / sigma
    c_raw = c_std / sigma
    w_raw_int = float(w_int - np.dot(mu, w_raw))
    c_raw_int = float(c_int - np.dot(mu, c_raw))
    radius = float(np.quantile(np.linalg.norm(z, axis=1), float(trust_quantile)))

    return MultiValleyPWELawSpec(
        lower_band=int(lower_band),
        feature_names=cols,
        width_intercept=w_raw_int,
        width_coef=tuple(float(v) for v in w_raw),
        center_intercept=c_raw_int,
        center_coef=tuple(float(v) for v in c_raw),
        feature_mean=tuple(float(v) for v in mu),
        feature_std=tuple(float(v) for v in sigma),
        trust_radius=max(radius, 1.0),
        grid_shape=(int(grid_shape[0]), int(grid_shape[1])),
        k_grid_side=int(k_grid_side),
        max_g2=int(max_g2),
        anisotropic=bool(anisotropic),
        sigma_px=float(sigma_px),
        envelope_temperatures=tuple(float(t) for t in envelope_temperatures),
        include_spectral_residual=bool(include_spectral_residual),
        metadata=dict(metadata or {}),
    )


def propose_binary_boundary_flip_edit(
    mask: np.ndarray,
    law: Any,
    *,
    target_freq: float,
    target_width: float = 0.08,
    flip_budget: int = 48,
    lambda_center: float = 25.0,
    lambda_width: float = 1.0,
    device: str = "cpu",
) -> tuple[np.ndarray, dict[str, float]]:
    """Flip up to ``flip_budget`` periodic 4-neighbor boundary pixels ranked by analytic AD gradient."""
    import torch

    arr = np.asarray(mask, dtype=np.uint8)
    if arr.ndim != 2 or not np.isin(arr, (0, 1)).all():
        raise ValueError("expected 2D binary mask in {0, 1}")
    nb_same = (
        (np.roll(arr, 1, axis=0) == arr)
        & (np.roll(arr, -1, axis=0) == arr)
        & (np.roll(arr, 1, axis=1) == arr)
        & (np.roll(arr, -1, axis=1) == arr)
    )
    boundary = ~nb_same
    b_coords = np.argwhere(boundary)
    if len(b_coords) == 0:
        return arr.copy(), {"flipped_pixels": 0, "pred_delta_margin": 0.0}

    dev = torch.device(device)
    work_dtype = torch.float32 if dev.type == "cuda" else torch.float64
    u_var = torch.tensor(arr[None, :, :], dtype=work_dtype, device=dev, requires_grad=True)
    w_hat, c_hat, _ = law.predict_torch(u_var)
    loss = float(lambda_center) * (c_hat - float(target_freq)).square() + float(
        lambda_width
    ) * torch.relu(float(target_width) - w_hat).square()
    grad = torch.autograd.grad(loss.sum(), u_var)[0][0].detach().cpu().numpy()

    # Flipping u in {0, 1} changes u by delta_u = (1 - 2*u); first-order loss change is grad * delta_u.
    delta_u = 1.0 - 2.0 * arr.astype(np.float64)
    first_order_gain = -(grad * delta_u)
    b_gains = np.array([first_order_gain[r, c] for r, c in b_coords], dtype=np.float64)
    positive = np.nonzero(b_gains > 0.0)[0]
    if len(positive) == 0:
        return arr.copy(), {"flipped_pixels": 0, "pred_delta_margin": 0.0}

    chosen_local = positive[np.argsort(-b_gains[positive])[: max(1, int(flip_budget))]]
    edited = arr.copy()
    for idx in chosen_local:
        r, c = int(b_coords[idx, 0]), int(b_coords[idx, 1])
        edited[r, c] = np.uint8(1 - edited[r, c])

    with torch.no_grad():
        w0 = float(w_hat[0].detach().cpu().item())
        c0 = float(c_hat[0].detach().cpu().item())
        u_edit = torch.tensor(edited[None, :, :], dtype=work_dtype, device=dev)
        w1_t, c1_t, _ = law.predict_torch(u_edit)
        w1 = float(w1_t[0].detach().cpu().item())
        c1 = float(c1_t[0].detach().cpu().item())
    m0 = 0.5 * w0 - abs(c0 - float(target_freq))
    m1 = 0.5 * w1 - abs(c1 - float(target_freq))
    return edited, {
        "flipped_pixels": int(len(chosen_local)),
        "pred_width_before": float(w0),
        "pred_width_after": float(w1),
        "pred_delta_width": float(w1 - w0),
        "pred_delta_margin": float(m1 - m0),
    }


def _cv_ridge_standardized(
    x: np.ndarray,
    yw: np.ndarray,
    yc: np.ndarray,
    folds: np.ndarray,
    *,
    alpha: float,
) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    pw = np.empty_like(yw)
    pc = np.empty_like(yc)
    n_splits = int(folds.max()) + 1
    for f in range(n_splits):
        tr, te = folds != f, folds == f
        mu = x[tr].mean(axis=0)
        sd = np.maximum(x[tr].std(axis=0), 1e-6)
        z_tr = (x[tr] - mu) / sd
        z_te = (x[te] - mu) / sd
        pw[te], _, _ = ridge_fit_predict(z_tr, yw[tr], z_te, alpha=float(alpha))
        pc[te], _, _ = ridge_fit_predict(z_tr, yc[tr], z_te, alpha=float(alpha))
    err_w = np.abs(yw - pw)
    return err_w, pw, {
        "num_features": int(x.shape[1]),
        "width_mae": float(err_w.mean()),
        "width_r2": r2_score_safe(yw, pw),
        "center_mae": float(np.abs(yc - pc).mean()),
        "center_r2": r2_score_safe(yc, pc),
    }


def run_multivalley_pwe_discovery_suite(
    *,
    v51_source_dir: str | Path,
    v51_manifest_sha256: str,
    inv_034_csv: str | Path | None = None,
    laws_output_dir: str | Path,
    report_output_dir: str | Path,
    band_pairs: Sequence[int] = (1, 2, 3, 4, 5, 6, 7, 8, 9),
    primary_max_g2: int = 25,
    scaling_cutoffs_g2: Sequence[int] = (13, 18, 25, 36, 49),
    scaling_band_pairs: Sequence[int] = (3, 4, 7, 8, 9),
    k_grid_side: int = 9,
    sigma_px: float = 0.55,
    ridge_alpha: float = 1e-1,
    n_splits: int = 5,
    batch_size: int = 64,
    device: str = "cpu",
    seed: int = 20261225,
) -> dict[str, Any]:
    """Run EXP-PHY-010 9-band CV, anisotropic vs isotropic ablation, cutoff scaling, and law freezing."""
    from phc2d.inverse.generative.verified_diffusion import load_geometry

    t0 = time.monotonic()
    src_path = Path(v51_source_dir)
    laws_dir = Path(laws_output_dir)
    rep_dir = Path(report_output_dir)
    laws_dir.mkdir(parents=True, exist_ok=True)
    rep_dir.mkdir(parents=True, exist_ok=True)

    masks_all, records = load_geometry(src_path, source_manifest_sha256=v51_manifest_sha256)

    xfer_by_band: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray, list[str]]] = {}
    if inv_034_csv is not None and Path(inv_034_csv).exists():
        p034 = Path(inv_034_csv)
        if p034.suffix == ".npz":
            with np.load(p034, allow_pickle=True) as zf:
                for lb in range(1, 10):
                    mk = f"b{lb}_masks"
                    if mk in zf.files and len(zf[mk]) >= 16:
                        xfer_by_band[lb] = (
                            zf[mk].astype(np.uint8),
                            zf[f"b{lb}_widths"].astype(np.float64),
                            zf[f"b{lb}_centers"].astype(np.float64),
                            [str(g) for g in zf[f"b{lb}_groups"].tolist()],
                        )
        else:
            npz_cache: dict[str, np.ndarray] = {}
            grouped_034: dict[int, list[tuple[np.ndarray, float, float, str]]] = {}
            with p034.open("r", encoding="utf8") as handle:
                for row in csv.DictReader(handle):
                    if row.get("solver_status") != "confirmed" or row.get("gap") != "open":
                        continue
                    sf = row["sample_file"]
                    if not Path(sf).exists():
                        continue
                    if sf not in npz_cache:
                        with np.load(sf, allow_pickle=False) as payload:
                            npz_cache[sf] = payload["binary_mask"]
                    lb = int(row["lower_band"])
                    srow = int(row["sample_row"])
                    lo, hi = float(row["lower"]), float(row["upper"])
                    grp = f"{row['seed']}_{row['candidate']}"
                    grouped_034.setdefault(lb, []).append((npz_cache[sf][srow], hi - lo, 0.5 * (hi + lo), grp))
            for lb, items in grouped_034.items():
                seen_sha: set[str] = set()
                um, uw, uc, ug = [], [], [], []
                for m, w_val, c_val, g in items:
                    sh = mask_sha256(m)
                    if sh not in seen_sha:
                        seen_sha.add(sh)
                        um.append(m)
                        uw.append(w_val)
                        uc.append(c_val)
                        ug.append(g)
                if len(um) >= 16:
                    xfer_by_band[lb] = (
                        np.stack(um, axis=0),
                        np.asarray(uw, dtype=np.float64),
                        np.asarray(uc, dtype=np.float64),
                        ug,
                    )

    m2_cols = resolve_extended_tier_columns("M2")
    ho_cols = resolve_extended_tier_columns("M2_HO_TRI")
    mv_cols = resolve_multivalley_feature_names(k_grid_side)

    op_iso = AnisotropicBlochOperator(
        (64, 64), k_grid_side=k_grid_side, max_g2=primary_max_g2, num_bands=12, anisotropic=False
    )
    op_ani = AnisotropicBlochOperator(
        (64, 64), k_grid_side=k_grid_side, max_g2=primary_max_g2, num_bands=12,
        anisotropic=True, sigma_px=sigma_px
    )

    band_reports: dict[str, Any] = {}
    for lb in band_pairs:
        lb_i = int(lb)
        dev_idx = [
            i for i, r in enumerate(records)
            if r["split"] == "development" and int(r["lower_band"]) == lb_i
        ]
        b_masks = masks_all[np.asarray(dev_idx, dtype=np.int64)]
        yl = np.asarray([float(records[i]["lower"]) for i in dev_idx], dtype=np.float64)
        yu = np.asarray([float(records[i]["upper"]) for i in dev_idx], dtype=np.float64)
        yw = yu - yl
        yc = 0.5 * (yu + yl)
        groups = [str(records[i]["group"]) for i in dev_idx]
        folds = assign_group_kfold(groups, n_splits=n_splits, seed=20261223)

        ext_feats = extract_extended_differentiable_features(b_masks, include_soft_topology=False)
        mv_iso = op_iso.extract_features_numpy(b_masks, lower_band=lb_i, batch_size=batch_size, device=device)
        mv_ani = op_ani.extract_features_numpy(b_masks, lower_band=lb_i, batch_size=batch_size, device=device)

        raw_iso_edge_mae = 0.5 * float(
            np.abs(mv_iso["mv_lo_t0"] - yl).mean() + np.abs(mv_iso["mv_hi_t0"] - yu).mean()
        )
        raw_ani_edge_mae = 0.5 * float(
            np.abs(mv_ani["mv_lo_t0"] - yl).mean() + np.abs(mv_ani["mv_hi_t0"] - yu).mean()
        )

        x_m2 = np.column_stack([ext_feats[c] for c in m2_cols])
        x_ho = np.column_stack([ext_feats[c] for c in ho_cols])
        x_iso = np.column_stack([mv_iso[c] for c in mv_cols])
        x_ani = np.column_stack([mv_ani[c] for c in mv_cols])
        x_hyb = np.hstack([x_ani, x_ho])

        errs: dict[str, np.ndarray] = {}
        cv_tiers: dict[str, Any] = {}
        for name, xm, alp in (
            ("M2", x_m2, 1e-2),
            ("M2_HO_TRI", x_ho, 1e-2),
            ("MV_ISO_PWE", x_iso, ridge_alpha),
            ("MV_ANI_TPWE", x_ani, ridge_alpha),
            ("MV_HYBRID_TPWE", x_hyb, ridge_alpha),
        ):
            errs[name], _, cv_tiers[name] = _cv_ridge_standardized(xm, yw, yc, folds, alpha=alp)

        gains_vs_ho: dict[str, Any] = {}
        for name in ("MV_ISO_PWE", "MV_ANI_TPWE", "MV_HYBRID_TPWE"):
            ci = group_bootstrap_ci(errs["M2_HO_TRI"], errs[name], groups, seed=seed)
            gains_vs_ho[name] = {
                "rel_mae_reduction_pct": round(100.0 * ci["rel_reduction"], 3),
                "ci95_pct": [round(100.0 * ci["ci95"][0], 3), round(100.0 * ci["ci95"][1], 3)],
            }
        ci_ani_vs_iso = group_bootstrap_ci(errs["MV_ISO_PWE"], errs["MV_ANI_TPWE"], groups, seed=seed)

        merged_ani = {**ext_feats, **mv_ani}
        merged_iso = {**ext_feats, **mv_iso}
        spec_ani = fit_multivalley_pwe_law_spec(
            lb_i, merged_ani, yw, yc, k_grid_side=k_grid_side, max_g2=primary_max_g2,
            anisotropic=True, sigma_px=sigma_px, include_spectral_residual=False, alpha=ridge_alpha,
            metadata={"experiment_id": "EXP-PHY-010", "variant": "MV_ANI_TPWE"},
        )
        spec_hyb = fit_multivalley_pwe_law_spec(
            lb_i, merged_ani, yw, yc, k_grid_side=k_grid_side, max_g2=primary_max_g2,
            anisotropic=True, sigma_px=sigma_px, include_spectral_residual=True, alpha=ridge_alpha,
            metadata={"experiment_id": "EXP-PHY-010", "variant": "MV_HYBRID_TPWE"},
        )
        spec_iso = fit_multivalley_pwe_law_spec(
            lb_i, merged_iso, yw, yc, k_grid_side=k_grid_side, max_g2=primary_max_g2,
            anisotropic=False, sigma_px=sigma_px, include_spectral_residual=False, alpha=ridge_alpha,
            metadata={"experiment_id": "EXP-PHY-010", "variant": "MV_ISO_PWE"},
        )
        spec_ani.save_json(laws_dir / "mv_ani_tpwe" / f"band_{lb_i:02d}.json")
        spec_hyb.save_json(laws_dir / "mv_hybrid_tpwe" / f"band_{lb_i:02d}.json")
        spec_iso.save_json(laws_dir / "mv_iso_pwe" / f"band_{lb_i:02d}.json")

        xfer_summary: dict[str, Any] = {}
        if lb_i in xfer_by_band:
            xm_034, xw_034, _, xg_034 = xfer_by_band[lb_i]
            ho_spec = fit_extended_analytic_law_spec(lb_i, ext_feats, yw, yc, variant="M2_HO_TRI")
            err_x: dict[str, np.ndarray] = {}
            for xname, xspec in (
                ("M2_HO_TRI", ho_spec),
                ("MV_ISO_PWE", spec_iso),
                ("MV_ANI_TPWE", spec_ani),
                ("MV_HYBRID_TPWE", spec_hyb),
            ):
                wh, _, _ = (
                    xspec.predict_numpy(xm_034)
                    if xname == "M2_HO_TRI"
                    else xspec.predict_numpy(xm_034, batch_size=batch_size, device=device)
                )
                err_x[xname] = np.abs(xw_034 - wh)
                xfer_summary[xname] = {
                    "n": int(len(xw_034)),
                    "width_mae": float(err_x[xname].mean()),
                    "width_r2": r2_score_safe(xw_034, wh),
                }
            for xname in ("MV_ISO_PWE", "MV_ANI_TPWE", "MV_HYBRID_TPWE"):
                cix = group_bootstrap_ci(err_x["M2_HO_TRI"], err_x[xname], xg_034, seed=seed)
                xfer_summary[xname]["gain_vs_ho_tri_pct"] = round(100.0 * cix["rel_reduction"], 3)
                xfer_summary[xname]["ci95_pct"] = [
                    round(100.0 * cix["ci95"][0], 3),
                    round(100.0 * cix["ci95"][1], 3),
                ]

        band_reports[f"B{lb_i}-B{lb_i + 1}"] = {
            "dev_n": int(len(dev_idx)),
            "basis_size": op_ani.basis_size,
            "raw_uncalibrated_edge_mae": {
                "isotropic_laurent": round(raw_iso_edge_mae, 5),
                "anisotropic_ho_chan_soukoulis": round(raw_ani_edge_mae, 5),
                "rel_reduction_pct": round(100.0 * (1.0 - raw_ani_edge_mae / max(raw_iso_edge_mae, 1e-12)), 2),
            },
            "cv_tiers": cv_tiers,
            "gains_vs_m2_ho_tri": gains_vs_ho,
            "anisotropic_vs_isotropic_gain": {
                "rel_mae_reduction_pct": round(100.0 * ci_ani_vs_iso["rel_reduction"], 3),
                "ci95_pct": [
                    round(100.0 * ci_ani_vs_iso["ci95"][0], 3),
                    round(100.0 * ci_ani_vs_iso["ci95"][1], 3),
                ],
            },
            "xfer_inv034": xfer_summary,
        }

    # Plane-wave circular cutoff scaling law across high-order bands
    scaling_report: dict[str, Any] = {}
    for g2 in scaling_cutoffs_g2:
        g2_i = int(g2)
        m_basis = int(len(make_circular_g_basis(g2_i)))
        op_s_iso = AnisotropicBlochOperator((64, 64), k_grid_side=k_grid_side, max_g2=g2_i, num_bands=12, anisotropic=False)
        op_s_ani = AnisotropicBlochOperator((64, 64), k_grid_side=k_grid_side, max_g2=g2_i, num_bands=12, anisotropic=True, sigma_px=sigma_px)
        per_band: dict[str, Any] = {}
        for lb in scaling_band_pairs:
            lb_i = int(lb)
            dev_idx = [i for i, r in enumerate(records) if r["split"] == "development" and int(r["lower_band"]) == lb_i]
            b_masks = masks_all[np.asarray(dev_idx, dtype=np.int64)]
            yl = np.asarray([float(records[i]["lower"]) for i in dev_idx], dtype=np.float64)
            yu = np.asarray([float(records[i]["upper"]) for i in dev_idx], dtype=np.float64)
            yw, yc = yu - yl, 0.5 * (yu + yl)
            folds = assign_group_kfold([str(records[i]["group"]) for i in dev_idx], n_splits=n_splits, seed=20261223)
            fi = op_s_iso.extract_features_numpy(b_masks, lower_band=lb_i, batch_size=batch_size, device=device)
            fa = op_s_ani.extract_features_numpy(b_masks, lower_band=lb_i, batch_size=batch_size, device=device)
            ext_f = extract_extended_differentiable_features(b_masks, include_soft_topology=False)
            xi = np.column_stack([fi[c] for c in mv_cols])
            xa = np.column_stack([fa[c] for c in mv_cols])
            xh = np.hstack([xa, np.column_stack([ext_f[c] for c in ho_cols])])
            _, _, cvi = _cv_ridge_standardized(xi, yw, yc, folds, alpha=ridge_alpha)
            _, _, cva = _cv_ridge_standardized(xa, yw, yc, folds, alpha=ridge_alpha)
            _, _, cvh = _cv_ridge_standardized(xh, yw, yc, folds, alpha=ridge_alpha)
            per_band[f"B{lb_i}-B{lb_i + 1}"] = {
                "iso_width_r2": round(cvi["width_r2"], 4),
                "ani_width_r2": round(cva["width_r2"], 4),
                "hybrid_width_r2": round(cvh["width_r2"], 4),
                "hybrid_width_mae": round(cvh["width_mae"], 5),
            }
            if g2_i >= 36 and lb_i in (7, 8, 9):
                # Save higher-cutoff frozen law for B7-B10 high-order online guidance option
                hi_spec = fit_multivalley_pwe_law_spec(
                    lb_i, {**ext_f, **fa}, yw, yc, k_grid_side=k_grid_side, max_g2=g2_i,
                    anisotropic=True, sigma_px=sigma_px, include_spectral_residual=True, alpha=ridge_alpha,
                    metadata={"experiment_id": "EXP-PHY-010", "variant": f"MV_HYBRID_TPWE_G2_{g2_i}"},
                )
                hi_spec.save_json(laws_dir / f"mv_hybrid_tpwe_g2_{g2_i}" / f"band_{lb_i:02d}.json")
        scaling_report[f"g2_{g2_i}_M{m_basis}"] = {"max_g2": g2_i, "basis_size": m_basis, "bands": per_band}

    payload = {
        "experiment_id": "EXP-PHY-010",
        "primary_max_g2": int(primary_max_g2),
        "primary_basis_size": op_ani.basis_size,
        "k_grid_side": int(k_grid_side),
        "sigma_px": float(sigma_px),
        "elapsed_s": round(time.monotonic() - t0, 2),
        "band_pairs": band_reports,
        "cutoff_scaling": scaling_report,
    }
    (rep_dir / "multivalley_tpwe_discovery.json").write_text(
        json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )
    return payload


__all__ = [
    "fit_multivalley_pwe_law_spec",
    "propose_binary_boundary_flip_edit",
    "run_multivalley_pwe_discovery_suite",
]
