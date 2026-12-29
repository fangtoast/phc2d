"""Extended multi-wave Bragg, trispectrum, and soft-Minkowski law discovery workflows.

Implements EXP-INV-895 and EXP-PHY-009 offline discovery:
- Unified differentiable feature extraction covering M2, high-order shells/triads,
  4-wave trispectrum invariants, and differentiable soft Minkowski descriptors.
- Frozen AnalyticLawSpec fitting for M2_HO, M2_HO_TRI, M2_TOPODIFF, M2_HO_TOPODIFF,
  and asymmetric decoupled band-edge ridge laws.
- Schrieffer-Wolff 2D TE curl-curl polarization-projected 3-wave Bragg descriptors.

Heavy dependencies remain lazy-imported inside suite entrypoints so CLI discovery stays fast.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import math
from typing import Any, Mapping, Sequence

import numpy as np

from phc2d.inverse.generative.spectral_laws import (
    AnalyticLawSpec,
    DEFAULT_QUAD_GROUPS,
    DEFAULT_SHELLS,
    DEFAULT_TRIAD_GROUPS,
    HIGH_ORDER_SHELLS,
    HIGH_ORDER_TRIAD_GROUPS,
    SOFT_TOPOLOGY_FEATURES,
    _resolve_feature_names,
    compute_soft_minkowski_features_numpy,
    compute_spectral_features_numpy,
    compute_trispectrum_features_numpy,
)
from phc2d.workflows.inverse.physlaw_discovery import (
    MODEL_TIERS,
    assign_group_kfold,
    fit_analytic_law_spec,
    group_bootstrap_ci,
    mask_sha256,
    r2_score_safe,
    ridge_fit_predict,
)


def extract_extended_differentiable_features(
    masks: np.ndarray,
    *,
    include_high_order: bool = True,
    include_trispectrum: bool = True,
    include_soft_topology: bool = True,
    damping: float = 1e-5,
    trispectrum_damping: float = 1e-6,
    soft_topo_sharpness: float = 12.0,
) -> dict[str, np.ndarray]:
    """Extract unified differentiable feature matrix covering M2, M2-HO, Trispectrum, and Soft Topology."""
    shells = DEFAULT_SHELLS + HIGH_ORDER_SHELLS if include_high_order else DEFAULT_SHELLS
    triads = (
        {**DEFAULT_TRIAD_GROUPS, **HIGH_ORDER_TRIAD_GROUPS}
        if include_high_order
        else dict(DEFAULT_TRIAD_GROUPS)
    )
    feats = compute_spectral_features_numpy(masks, shells=shells, triad_groups=triads, damping=damping)
    if include_trispectrum:
        feats.update(compute_trispectrum_features_numpy(masks, damping=trispectrum_damping))
    if include_soft_topology:
        feats.update(compute_soft_minkowski_features_numpy(masks, sharpness=soft_topo_sharpness))
    return feats


def resolve_extended_tier_columns(variant: str) -> tuple[str, ...]:
    """Return canonical differentiable feature names for M2 / M2_HO / M2_HO_TRI / M2_TOPODIFF / M2_HO_TOPODIFF."""
    if variant == "M2":
        return _resolve_feature_names(DEFAULT_SHELLS, DEFAULT_TRIAD_GROUPS)
    ho_shells = DEFAULT_SHELLS + HIGH_ORDER_SHELLS
    ho_triads = {**DEFAULT_TRIAD_GROUPS, **HIGH_ORDER_TRIAD_GROUPS}
    m2_ho = _resolve_feature_names(ho_shells, ho_triads)
    tri_cols = tuple(
        [f"qreal_{k}" for k in DEFAULT_QUAD_GROUPS] + [f"qphase_{k}" for k in DEFAULT_QUAD_GROUPS]
    )
    if variant == "M2_HO":
        return m2_ho
    if variant == "M2_HO_TRI":
        return m2_ho + tri_cols
    if variant == "M2_TOPODIFF":
        return _resolve_feature_names(DEFAULT_SHELLS, DEFAULT_TRIAD_GROUPS) + SOFT_TOPOLOGY_FEATURES
    if variant == "M2_HO_TOPODIFF":
        return m2_ho + tri_cols + SOFT_TOPOLOGY_FEATURES
    raise ValueError(f"unknown differentiable law variant: {variant!r}")


def fit_extended_analytic_law_spec(
    lower_band: int,
    feature_matrix: Mapping[str, np.ndarray],
    y_width: np.ndarray,
    y_center: np.ndarray,
    *,
    variant: str = "M2_HO_TRI",
    alpha: float = 1e-3,
    trust_quantile: float = 0.95,
    damping: float = 1e-5,
    trispectrum_damping: float = 1e-6,
    soft_topo_sharpness: float = 12.0,
    metadata: Mapping[str, Any] | None = None,
) -> AnalyticLawSpec:
    """Fit a frozen differentiable AnalyticLawSpec for any upgraded M2-* variant."""
    cols = resolve_extended_tier_columns(variant)
    use_ho = variant in {"M2_HO", "M2_HO_TRI", "M2_HO_TOPODIFF"}
    use_tri = variant in {"M2_HO_TRI", "M2_HO_TOPODIFF"}
    use_topo = variant in {"M2_TOPODIFF", "M2_HO_TOPODIFF"}
    shells = DEFAULT_SHELLS + HIGH_ORDER_SHELLS if use_ho else DEFAULT_SHELLS
    triads = {**DEFAULT_TRIAD_GROUPS, **HIGH_ORDER_TRIAD_GROUPS} if use_ho else dict(DEFAULT_TRIAD_GROUPS)
    base = fit_analytic_law_spec(
        lower_band,
        feature_matrix,
        y_width,
        y_center,
        feature_names=cols,
        alpha=alpha,
        trust_quantile=trust_quantile,
        damping=damping,
        shells=shells,
        triad_groups=triads,
        metadata={"variant": variant, **dict(metadata or {})},
    )
    return AnalyticLawSpec(
        lower_band=base.lower_band,
        feature_names=base.feature_names,
        width_intercept=base.width_intercept,
        width_coef=base.width_coef,
        center_intercept=base.center_intercept,
        center_coef=base.center_coef,
        feature_mean=base.feature_mean,
        feature_std=base.feature_std,
        trust_radius=base.trust_radius,
        damping=base.damping,
        shells=base.shells,
        triad_groups=base.triad_groups,
        include_trispectrum=use_tri,
        quad_groups=dict(DEFAULT_QUAD_GROUPS),
        trispectrum_damping=float(trispectrum_damping),
        include_soft_topology=use_topo,
        soft_topo_sharpness=float(soft_topo_sharpness),
        metadata=base.metadata,
    )


def fit_asymmetric_decoupled_law_spec(
    lower_band: int,
    feature_matrix: Mapping[str, np.ndarray],
    y_lower: np.ndarray,
    y_upper: np.ndarray,
    groups: Sequence[str],
    *,
    variant: str = "M2",
    alpha_grid: Sequence[float] = (1e-4, 1e-3, 1e-2, 1e-1, 1.0, 10.0, 50.0),
    n_splits: int = 5,
    trust_quantile: float = 0.95,
    damping: float = 1e-5,
    seed: int = 20261224,
    metadata: Mapping[str, Any] | None = None,
) -> tuple[AnalyticLawSpec, dict[str, Any]]:
    """Select independent ridge penalties (alpha_L, alpha_U) for dielectric/air band edges and fold into AnalyticLawSpec."""
    cols = resolve_extended_tier_columns(variant)
    present = tuple(c for c in cols if c in feature_matrix)
    x = np.column_stack([feature_matrix[c] for c in present]).astype(np.float64)
    yl = np.asarray(y_lower, dtype=np.float64)
    yu = np.asarray(y_upper, dtype=np.float64)
    yw = yu - yl
    folds = assign_group_kfold(groups, n_splits=n_splits, seed=seed)

    oof_l: dict[float, np.ndarray] = {}
    oof_u: dict[float, np.ndarray] = {}
    for a in alpha_grid:
        pl = np.empty_like(yl)
        pu = np.empty_like(yu)
        for f in range(n_splits):
            tr, te = folds != f, folds == f
            pl[te], _, _ = ridge_fit_predict(x[tr], yl[tr], x[te], alpha=float(a))
            pu[te], _, _ = ridge_fit_predict(x[tr], yu[tr], x[te], alpha=float(a))
        oof_l[float(a)] = pl
        oof_u[float(a)] = pu

    best_al = min(alpha_grid, key=lambda a: float(np.abs(yl - oof_l[float(a)]).mean()))
    best_au = min(alpha_grid, key=lambda a: float(np.abs(yu - oof_u[float(a)]).mean()))
    best_pair = min(
        ((float(al), float(au)) for al in alpha_grid for au in alpha_grid),
        key=lambda p: float(np.abs(yw - (oof_u[p[1]] - oof_l[p[0]])).mean()),
    )
    al_star, au_star = best_pair
    base_alpha = 1e-3 if 1e-3 in oof_l else float(alpha_grid[0])
    err_eq = np.abs(yw - (oof_u[base_alpha] - oof_l[base_alpha]))
    err_asym = np.abs(yw - (oof_u[au_star] - oof_l[al_star]))

    _, wl, il = ridge_fit_predict(x, yl, x[:1], alpha=al_star)
    _, wu, iu = ridge_fit_predict(x, yu, x[:1], alpha=au_star)
    w_coef = wu - wl
    w_int = float(iu - il)
    c_coef = 0.5 * (wu + wl)
    c_int = float(0.5 * (iu + il))
    mu = x.mean(axis=0)
    sigma = np.maximum(x.std(axis=0), 1e-6)
    radius = float(np.quantile(np.linalg.norm((x - mu) / sigma, axis=1), trust_quantile))

    use_ho = variant in {"M2_HO", "M2_HO_TRI", "M2_HO_TOPODIFF"}
    use_tri = variant in {"M2_HO_TRI", "M2_HO_TOPODIFF"}
    use_topo = variant in {"M2_TOPODIFF", "M2_HO_TOPODIFF"}
    shells = DEFAULT_SHELLS + HIGH_ORDER_SHELLS if use_ho else DEFAULT_SHELLS
    triads = {**DEFAULT_TRIAD_GROUPS, **HIGH_ORDER_TRIAD_GROUPS} if use_ho else dict(DEFAULT_TRIAD_GROUPS)
    spec = AnalyticLawSpec(
        lower_band=int(lower_band),
        feature_names=present,
        width_intercept=w_int,
        width_coef=tuple(float(v) for v in w_coef),
        center_intercept=c_int,
        center_coef=tuple(float(v) for v in c_coef),
        feature_mean=tuple(float(v) for v in mu),
        feature_std=tuple(float(v) for v in sigma),
        trust_radius=radius if radius > 0 else 1.0,
        damping=float(damping),
        shells=shells,
        triad_groups=triads,
        include_trispectrum=use_tri,
        include_soft_topology=use_topo,
        metadata={
            "variant": f"{variant}_ASYM_EDGE",
            "alpha_lower_joint": al_star,
            "alpha_upper_joint": au_star,
            "alpha_lower_marginal": float(best_al),
            "alpha_upper_marginal": float(best_au),
            **dict(metadata or {}),
        },
    )
    report = {
        "alpha_lower_joint": al_star,
        "alpha_upper_joint": au_star,
        "alpha_lower_marginal": float(best_al),
        "alpha_upper_marginal": float(best_au),
        "equal_alpha_width_mae": float(err_eq.mean()),
        "asym_alpha_width_mae": float(err_asym.mean()),
        "asym_width_r2": r2_score_safe(yw, oof_u[au_star] - oof_l[al_star]),
        "equal_width_r2": r2_score_safe(yw, oof_u[base_alpha] - oof_l[base_alpha]),
    }
    return spec, report


def compute_te_polarization_bragg_triads_numpy(
    masks: np.ndarray,
    *,
    damping: float = 1e-5,
) -> dict[str, np.ndarray]:
    """Compute Schrieffer-Wolff TE polarization-projected 3-wave Bragg interference descriptors."""
    arr = np.asarray(masks, dtype=np.float64)
    squeeze = arr.ndim == 2
    if squeeze:
        arr = arr[None, :, :]
    _, h, w = arr.shape
    spec = np.fft.fft2(arr, axes=(-2, -1)) / float(h * w)

    bragg_loops = {
        "te_m_t1": ((0.5, 0.5), (-1, -1), (0, -1), (0, 0)),
        "te_g_t2": ((0.0, 0.0), (-1, 0), (0, 1), (1, 0)),
        "te_x_t2": ((0.5, 0.0), (-1, 0), (0, 1), (1, 0)),
        "te_m_h1": ((0.5, 0.5), (-2, -1), (0, -1), (1, 0)),
    }

    def _cos_pq(p: tuple[float, float], q: tuple[float, float]) -> float:
        np_len = math.hypot(p[0], p[1])
        nq_len = math.hypot(q[0], q[1])
        if np_len < 1e-12 or nq_len < 1e-12:
            return 0.0
        return (p[0] * q[0] + p[1] * q[1]) / (np_len * nq_len)

    out: dict[str, np.ndarray] = {}
    for name, (k0, ga, gc, gb) in bragg_loops.items():
        vals_real = []
        vals_phase = []
        for flip in (False, True):
            for rot in range(4):
                def _tr_f(v: tuple[float, float]) -> tuple[float, float]:
                    x, y = (-v[0], v[1]) if flip else v
                    for _ in range(rot):
                        x, y = -y, x
                    return (x, y)

                tk = _tr_f(k0)
                pa = (tk[0] + _tr_f(ga)[0], tk[1] + _tr_f(ga)[1])
                pc = (tk[0] + _tr_f(gc)[0], tk[1] + _tr_f(gc)[1])
                pb = (tk[0] + _tr_f(gb)[0], tk[1] + _tr_f(gb)[1])
                pol_weight = _cos_pq(pb, pa) * _cos_pq(pb, pc) * _cos_pq(pc, pa)

                g1 = (int(round(pc[0] - pa[0])), int(round(pc[1] - pa[1])))
                g2 = (int(round(pb[0] - pc[0])), int(round(pb[1] - pc[1])))
                g3 = (g1[0] + g2[0], g1[1] + g2[1])
                f1 = spec[:, g1[0] % h, g1[1] % w]
                f2 = spec[:, g2[0] % h, g2[1] % w]
                f3 = spec[:, g3[0] % h, g3[1] % w]
                triple = f1 * f2 * np.conj(f3)
                tabs = np.abs(f1) * np.abs(f2) * np.abs(f3)
                vals_real.append(pol_weight * triple.real)
                vals_phase.append(pol_weight * triple.real / (tabs + damping))
        out[f"{name}_real"] = np.stack(vals_real, axis=1).mean(axis=1)
        out[f"{name}_phase"] = np.stack(vals_phase, axis=1).mean(axis=1)
    if squeeze:
        return {k: np.asarray(v[0], dtype=np.float64) for k, v in out.items()}
    return out


def run_extended_offline_law_suite(
    *,
    v51_source_dir: Any,
    v51_manifest_sha256: str,
    inv_034_csv: Any | None = None,
    laws_output_dir: Any,
    report_output_dir: Any,
    ridge_cv_alpha: float = 1e-4,
    law_fit_alpha: float = 1e-3,
    n_splits: int = 5,
    seed: int = 20261224,
) -> dict[str, Any]:
    """Fit M2_HO, M2_HO_TRI, M2_TOPODIFF, M2_HO_TOPODIFF, and M2_ASYM_EDGE laws and audit EXP-PHY-009 hypotheses."""
    import csv
    import json
    from pathlib import Path
    import time

    from phc2d.inverse.generative.geometry_diagnostics import extract_full_physlaw_features
    from phc2d.inverse.generative.verified_diffusion import load_geometry

    t0 = time.monotonic()
    src_path = Path(v51_source_dir)
    laws_dir = Path(laws_output_dir)
    rep_dir = Path(report_output_dir)
    laws_dir.mkdir(parents=True, exist_ok=True)
    rep_dir.mkdir(parents=True, exist_ok=True)

    masks_all, records = load_geometry(src_path, source_manifest_sha256=v51_manifest_sha256)

    xfer_by_band: dict[int, tuple[np.ndarray, np.ndarray, list[str]]] = {}
    if inv_034_csv is not None and Path(inv_034_csv).exists():
        npz_cache: dict[str, np.ndarray] = {}
        grouped_034: dict[int, list[tuple[np.ndarray, float, str]]] = {}
        with Path(inv_034_csv).open("r", encoding="utf8") as handle:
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
                w = float(row["upper"]) - float(row["lower"])
                grp = f"{row['seed']}_{row['candidate']}"
                grouped_034.setdefault(lb, []).append((npz_cache[sf][srow], w, grp))
        for lb, items in grouped_034.items():
            seen_sha: set[str] = set()
            uniq_m, uniq_w, uniq_g = [], [], []
            for m, w, g in items:
                sh = mask_sha256(m)
                if sh not in seen_sha:
                    seen_sha.add(sh)
                    uniq_m.append(m)
                    uniq_w.append(w)
                    uniq_g.append(g)
            if len(uniq_m) >= 16:
                xfer_by_band[lb] = (np.stack(uniq_m, axis=0), np.asarray(uniq_w, dtype=np.float64), uniq_g)

    variants = ("M2", "M2_HO", "M2_HO_TRI", "M2_TOPODIFF", "M2_HO_TOPODIFF")
    band_reports: dict[str, Any] = {}

    for lb in range(1, 10):
        dev_idx = [
            i for i, r in enumerate(records)
            if r["split"] == "development" and int(r["lower_band"]) == lb
        ]
        b_masks = masks_all[np.asarray(dev_idx, dtype=np.int64)]
        y_lower = np.asarray([float(records[i]["lower"]) for i in dev_idx], dtype=np.float64)
        y_upper = np.asarray([float(records[i]["upper"]) for i in dev_idx], dtype=np.float64)
        y_width = y_upper - y_lower
        y_center = 0.5 * (y_upper + y_lower)
        groups = [str(records[i]["group"]) for i in dev_idx]

        ext_feats = extract_extended_differentiable_features(b_masks)
        te_bragg = compute_te_polarization_bragg_triads_numpy(b_masks)
        discrete_rows = [extract_full_physlaw_features(m) for m in b_masks]
        for k in MODEL_TIERS["M5"]:
            if k not in ext_feats:
                ext_feats[k] = np.asarray([r[k] for r in discrete_rows], dtype=np.float64)

        tier_cols: dict[str, tuple[str, ...]] = {
            v: resolve_extended_tier_columns(v) for v in variants
        }
        tier_cols["M5_DISCRETE"] = MODEL_TIERS["M5"]
        tier_cols["M2_TE_BRAGG"] = resolve_extended_tier_columns("M2") + tuple(te_bragg.keys())
        merged_feats = {**ext_feats, **te_bragg}

        folds = assign_group_kfold(groups, n_splits=n_splits, seed=20261223)
        oof_err: dict[str, np.ndarray] = {}
        cv_summary: dict[str, Any] = {}
        for name, cols in tier_cols.items():
            x = np.column_stack([merged_feats[c] for c in cols]).astype(np.float64)
            pw = np.empty_like(y_width)
            pc = np.empty_like(y_center)
            for f in range(n_splits):
                tr, te = folds != f, folds == f
                pw[te], _, _ = ridge_fit_predict(x[tr], y_width[tr], x[te], alpha=ridge_cv_alpha)
                pc[te], _, _ = ridge_fit_predict(x[tr], y_center[tr], x[te], alpha=ridge_cv_alpha)
            err = np.abs(y_width - pw)
            oof_err[name] = err
            cv_summary[name] = {
                "num_features": len(cols),
                "width_mae": float(err.mean()),
                "width_r2": r2_score_safe(y_width, pw),
                "center_mae": float(np.abs(y_center - pc).mean()),
                "center_r2": r2_score_safe(y_center, pc),
            }

        gains_vs_m2: dict[str, Any] = {}
        for name in ("M2_HO", "M2_HO_TRI", "M2_TOPODIFF", "M2_HO_TOPODIFF", "M5_DISCRETE", "M2_TE_BRAGG"):
            ci = group_bootstrap_ci(oof_err["M2"], oof_err[name], groups, seed=seed)
            gains_vs_m2[name] = {
                "rel_mae_reduction_pct": round(100.0 * ci["rel_reduction"], 3),
                "ci95_pct": [round(100.0 * ci["ci95"][0], 3), round(100.0 * ci["ci95"][1], 3)],
            }

        topo_correlations = {
            st: {
                dt: round(float(np.corrcoef(ext_feats[st], ext_feats[dt])[0, 1]), 4)
                for dt in ("winding_rank_mat", "winding_rank_air", "winding_rank_diff", "mat_components", "void_components")
            }
            for st in SOFT_TOPOLOGY_FEATURES
        }

        fitted_specs: dict[str, AnalyticLawSpec] = {}
        for v in variants:
            spec = fit_extended_analytic_law_spec(
                lb, ext_feats, y_width, y_center, variant=v, alpha=law_fit_alpha,
                metadata={"experiment_id": "EXP-INV-895", "cv_width_r2": cv_summary[v]["width_r2"]},
            )
            spec.save_json(laws_dir / v.lower() / f"band_{lb:02d}.json")
            fitted_specs[v] = spec

        asym_spec, asym_rep = fit_asymmetric_decoupled_law_spec(
            lb, ext_feats, y_lower, y_upper, groups, variant="M2", seed=seed,
            metadata={"experiment_id": "EXP-INV-895"},
        )
        asym_spec.save_json(laws_dir / "m2_asym_edge" / f"band_{lb:02d}.json")
        fitted_specs["M2_ASYM_EDGE"] = asym_spec

        xfer_summary: dict[str, Any] = {}
        if lb in xfer_by_band:
            xm, xw, xg = xfer_by_band[lb]
            err_x: dict[str, np.ndarray] = {}
            for v_name, sp in fitted_specs.items():
                w_hat, _, _ = sp.predict_numpy(xm)
                err_x[v_name] = np.abs(xw - w_hat)
                xfer_summary[v_name] = {
                    "n": int(len(xw)),
                    "width_mae": float(err_x[v_name].mean()),
                    "width_r2": r2_score_safe(xw, w_hat),
                }
            for v_name in ("M2_HO", "M2_HO_TRI", "M2_TOPODIFF", "M2_HO_TOPODIFF", "M2_ASYM_EDGE"):
                ci_x = group_bootstrap_ci(err_x["M2"], err_x[v_name], xg, seed=seed)
                xfer_summary[v_name]["gain_vs_m2_pct"] = round(100.0 * ci_x["rel_reduction"], 3)
                xfer_summary[v_name]["ci95_pct"] = [
                    round(100.0 * ci_x["ci95"][0], 3),
                    round(100.0 * ci_x["ci95"][1], 3),
                ]

        m2_r2 = cv_summary["M2"]["width_r2"]
        m5_r2 = cv_summary["M5_DISCRETE"]["width_r2"]
        gap_m5_m2 = m5_r2 - m2_r2
        closed_topodiff = (
            float((cv_summary["M2_TOPODIFF"]["width_r2"] - m2_r2) / gap_m5_m2)
            if gap_m5_m2 > 1e-4
            else None
        )
        closed_ho_topodiff = (
            float((cv_summary["M2_HO_TOPODIFF"]["width_r2"] - m2_r2) / gap_m5_m2)
            if gap_m5_m2 > 1e-4
            else None
        )

        band_reports[f"B{lb}-B{lb + 1}"] = {
            "dev_n": len(dev_idx),
            "cv_tiers": cv_summary,
            "gains_vs_m2": gains_vs_m2,
            "asymmetric_decoupled_edges": asym_rep,
            "m2_to_m5_gap_closed_by_topodiff": closed_topodiff,
            "m2_to_m5_gap_closed_by_ho_topodiff": closed_ho_topodiff,
            "soft_vs_discrete_topology_corr": topo_correlations,
            "xfer_inv034": xfer_summary,
        }

    full_report = {
        "experiment_ids": ["EXP-INV-895", "EXP-PHY-009"],
        "elapsed_s": round(time.monotonic() - t0, 2),
        "band_pairs": band_reports,
    }
    (rep_dir / "offline_upgraded_laws_and_topology.json").write_text(
        json.dumps(full_report, indent=2) + "\n", encoding="utf8"
    )
    return full_report
