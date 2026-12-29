"""Reusable campaign services for EXP-INV-895 cross-backbone PhysLaw-Diff & delivery evaluation.

Provides:
- Unified zero-retraining guided sampling across DDPM (U-Net, Patch DiT),
  Flow Matching ODE (U-Net, Patch DiT), and single-step cVAE reference checkpoints.
- Two-tier periodic morphological cleanup (Tier A: 1-pixel isolated island/pinhole
  removal; Tier B: periodic 3x3 thin-neck smoothing) with exact diff tracking for
  mandatory MPB re-evaluation.
- Zero-MPB analytic ``Best-of-N`` candidate reranking under legality + trust-region guards.
- Global ``mask_sha256`` deduplication & lossless unpacking for multi-shard M9 MPB arrays.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from math import comb
from typing import Any, Mapping, Sequence

import numpy as np

from phc2d.data.periodic_geometry import (
    periodic_component_sizes, periodic_d4_equivalent, periodic_winding_rank, symmetry_signature,
)
from phc2d.inverse.generative.geometry_diagnostics import patch_batch_diagnostics
from phc2d.inverse.generative.spectral_laws import AnalyticLawSpec
from phc2d.workflows.inverse.physlaw_discovery import compute_batch_quality_metrics, mask_sha256


def select_topology_candidates(
    scores: Sequence[float], canonical_ids: Sequence[int],
    topology_keys: Sequence[tuple[int, ...]], *, limit: int, policy: str = "round",
) -> list[int]:
    """Select indices from a geometry-filtered batch before physical replay.

    Keep the first occurrence of each periodic D4 orbit. Larger scores win,
    with input order breaking ties. 'round' takes one per class per pass,
    'cover' gives only the first pass priority, and 'rank' ignores classes.
    """
    values = np.asarray(scores, dtype=float)
    if values.shape != (len(canonical_ids),) or len(topology_keys) != len(canonical_ids):
        raise ValueError("Expected aligned scores, orbit IDs and topology keys")
    if not np.isfinite(values).all() or limit < 0 or policy not in ("rank", "round", "cover"):
        raise ValueError("Expected finite scores, nonnegative limit and a known policy")
    first: dict[int, int] = {}
    for index, orbit in enumerate(canonical_ids):
        first.setdefault(orbit, index)
    ranked = sorted(first.values(), key=lambda index: -values[index])
    if policy != "rank":
        counts: Counter = Counter()
        passes = {}
        for index in ranked:
            key = topology_keys[index]
            passes[index] = counts[key] if policy == "round" else int(counts[key] > 0)
            counts[key] += 1
        ranked.sort(key=passes.__getitem__)
    return ranked[:limit]


def next_topology_batch(
    scores: Sequence[float], canonical_ids: Sequence[int],
    topology_keys: Sequence[tuple[int, ...]], *, verified: Mapping[int, bool],
    target_classes: int, limit: int,
) -> list[int]:
    """Plan one parallel replay batch from completed orbit outcomes only.

    Keys in verified are canonical orbit IDs, not candidate positions.
    Reserve one slot per missing class up to the requested coverage, then
    fill by score. The caller owns the total replay budget and stopping rule.
    """
    if target_classes < 0 or limit < 0:
        raise ValueError("Expected nonnegative class target and batch limit")
    ranked = select_topology_candidates(
        scores, canonical_ids, topology_keys, limit=len(scores), policy="rank",
    )
    if not set(verified).issubset(canonical_ids) or any(
        not isinstance(flag, (bool, np.bool_)) for flag in verified.values()
    ):
        raise ValueError("Expected boolean results for known orbits")
    covered = {topology_keys[i] for i in ranked if verified.get(canonical_ids[i], False)}
    remaining = [i for i in ranked if canonical_ids[i] not in verified]
    chosen = []
    for i in remaining:
        if len(covered) >= target_classes or len(chosen) == limit:
            break
        if topology_keys[i] not in covered:
            chosen.append(i)
            covered.add(topology_keys[i])
    reserved = set(chosen)
    return (chosen + [i for i in remaining if i not in reserved])[:limit]


def topology_delivery(
    masks: np.ndarray, valid: Sequence[bool], *, draws: Sequence[int], equal_count: int,
) -> dict[str, Any]:
    """Exact finite-pool delivery for one query and prior, without replacement.

    Invalid draws consume budget. Symmetry duplicates retain their sampling
    frequency but count once in the equal-size subset of unique valid cells.
    """
    x, flags = np.asarray(masks), np.asarray(valid)
    if x.ndim != 3 or x.shape[1] != x.shape[2] or not np.isin(x, (0, 1)).all():
        raise ValueError("Expected a batch of square binary masks")
    n = len(x)
    if flags.shape != (n,) or flags.dtype != bool or not n:
        raise ValueError("Expected one boolean outcome per candidate")
    if equal_count < 1 or any(k < 1 or k > n for k in draws):
        raise ValueError("Invalid subset size")
    seen = defaultdict(list)
    raw, unique = Counter(), Counter()
    for cell in x[flags]:
        bucket = seen[symmetry_signature(cell)]
        for other, key in bucket:
            if periodic_d4_equivalent(other, cell):
                break
        else:
            key = tuple(v for phase in (cell == 1, cell == 0)
                        for v in (periodic_winding_rank(phase), len(periodic_component_sizes(phase))))
            bucket.append((cell, key))
            unique[key] += 1
        raw[key] += 1
    failures = n - sum(raw.values())
    probabilities = {}
    for k in draws:
        empty = comb(failures, k)
        one = sum(comb(failures + count, k) - empty for count in raw.values())
        total = comb(n, k)
        probabilities[k] = (total - empty - one) / total
    size = sum(unique.values())
    expected = None
    if size >= equal_count:
        expected = sum(1 - comb(size - c, equal_count) / comb(size, equal_count)
                       for c in unique.values())
    return dict(unique_valid=size, classes=len(unique), expected_classes=expected,
                probability_two_or_more=probabilities)


def is_no_isolated_pixel_periodic(mask: np.ndarray) -> bool:
    """Return True iff neither dielectric (1) nor air (0) has a 1-pixel periodic component."""
    arr = np.asarray(mask, dtype=np.uint8)
    m_sizes = periodic_component_sizes(arr == 1)
    a_sizes = periodic_component_sizes(arr == 0)
    return bool(all(s > 1 for s in m_sizes) and all(s > 1 for s in a_sizes))


def is_connected_dielectric_periodic(mask: np.ndarray) -> bool:
    """Return True iff the dielectric phase forms exactly one 4-neighbor torus component."""
    arr = np.asarray(mask, dtype=np.uint8)
    return len(periodic_component_sizes(arr == 1)) == 1


def clean_isolated_pixels_periodic(
    mask: np.ndarray,
    *,
    max_passes: int = 3,
) -> tuple[np.ndarray, int]:
    """Deterministically flip 1-pixel isolated dielectric islands and air pinholes on T^2.

    A pixel is flipped iff all four periodic von-Neumann neighbors belong to the
    opposite phase. Iterates up to ``max_passes`` until idempotent.
    """
    arr = np.asarray(mask, dtype=np.uint8)
    if arr.ndim != 2 or not np.isin(arr, (0, 1)).all():
        raise ValueError("expected 2D binary mask in {0, 1}")
    work = arr.copy()
    for _ in range(max(1, int(max_passes))):
        nb_sum = (
            np.roll(work, 1, axis=0)
            + np.roll(work, -1, axis=0)
            + np.roll(work, 1, axis=1)
            + np.roll(work, -1, axis=1)
        )
        iso_mat = (work == 1) & (nb_sum == 0)
        iso_air = (work == 0) & (nb_sum == 4)
        flips = iso_mat | iso_air
        if not np.any(flips):
            break
        work = np.where(flips, 1 - work, work).astype(np.uint8)
    changed = int(np.count_nonzero(work != arr))
    return work, changed


def _periodic_box_morph(mask: np.ndarray, *, dilate: bool, radius: int = 1) -> np.ndarray:
    offsets = [
        (dx, dy)
        for dx in range(-radius, radius + 1)
        for dy in range(-radius, radius + 1)
    ]
    shifted = np.stack([np.roll(mask, shift=(dx, dy), axis=(0, 1)) for dx, dy in offsets], axis=0)
    return (shifted.max(axis=0) if dilate else shifted.min(axis=0)).astype(np.uint8)


def clean_thin_necks_periodic(mask: np.ndarray) -> tuple[np.ndarray, int]:
    """Tier-B periodic 3x3 morphological opening + closing + isolated-pixel cleanup.

    Eliminates 1-pixel fragile spurs, single-pixel pinholes, and 1-pixel thin bridges
    on the periodic unit cell prior to full-BZ MPB re-verification.
    """
    arr = np.asarray(mask, dtype=np.uint8)
    if arr.ndim != 2 or not np.isin(arr, (0, 1)).all():
        raise ValueError("expected 2D binary mask in {0, 1}")
    opened = _periodic_box_morph(
        _periodic_box_morph(arr, dilate=False, radius=1), dilate=True, radius=1
    )
    closed = _periodic_box_morph(
        _periodic_box_morph(opened, dilate=True, radius=1), dilate=False, radius=1
    )
    cleaned, _ = clean_isolated_pixels_periodic(closed)
    return cleaned, int(np.count_nonzero(cleaned != arr))


def rank_analytic_best_of_n(
    masks: np.ndarray,
    law: AnalyticLawSpec,
    *,
    target_freq: float,
    top_k: int = 8,
    require_no_isolated: bool = True,
    require_connected: bool = True,
    trust_multiplier: float = 1.10,
) -> dict[str, Any]:
    """Rank ``N`` generated masks using zero-MPB analytic margin and periodic legality."""
    arr = np.asarray(masks, dtype=np.uint8)
    if arr.ndim != 3 or len(arr) == 0:
        raise ValueError("expected non-empty (N, H, W) binary mask batch")
    if top_k < 1:
        raise ValueError("top_k must be >= 1")
    width_hat, center_hat, trust_dist = law.predict_numpy(arr)
    pred_margin = 0.5 * width_hat - np.abs(center_hat - float(target_freq))

    no_iso = np.array([is_no_isolated_pixel_periodic(m) for m in arr], dtype=bool)
    conn = np.array([is_connected_dielectric_periodic(m) for m in arr], dtype=bool)
    in_trust = trust_dist <= float(trust_multiplier) * float(law.trust_radius)

    strict_ok = np.ones(len(arr), dtype=bool)
    if require_no_isolated:
        strict_ok &= no_iso
    if require_connected:
        strict_ok &= conn
    strict_trust_ok = strict_ok & in_trust

    # Composite ranking score: strict legal + in-trust first, then legal, then highest predicted margin.
    tier_bonus = 2.0 * strict_trust_ok.astype(np.float64) + 1.0 * strict_ok.astype(np.float64)
    trust_over = np.maximum(0.0, trust_dist - float(law.trust_radius))
    composite = tier_bonus + pred_margin - 0.01 * trust_over
    order = np.argsort(-composite, kind="mergesort")
    k = min(int(top_k), len(arr))
    selected = order[:k]
    return {
        "pool_size": int(len(arr)),
        "top_k": int(k),
        "strict_legal_count": int(strict_ok.sum()),
        "strict_legal_and_trust_count": int(strict_trust_ok.sum()),
        "selected_indices": [int(i) for i in selected],
        "ranked_indices": [int(i) for i in order],
        "predicted_margin": [float(v) for v in pred_margin],
        "predicted_width": [float(v) for v in width_hat],
        "predicted_center": [float(v) for v in center_hat],
        "trust_distance": [float(v) for v in trust_dist],
    }


def pack_deduplicated_mpb_manifest(
    batches: Mapping[str, Mapping[str, Any]],
    *,
    known_cache: Mapping[tuple[str, int], Mapping[str, Any]] | None = None,
) -> tuple[dict[str, np.ndarray], list[dict[str, Any]]]:
    """Pack multiple mask batches into one deduplicated M9 MPB manifest.

    Parameters
    ----------
    batches:
        Mapping ``tag -> {"masks": (N, H, W), "lower_band": int, "target_freq": float}``.
    known_cache:
        Optional ``(mask_sha256, lower_band) -> {"lower_edge": float, "upper_edge": float}``
        archive from prior MPB solves at identical resolution & k-grid so unchanged masks
        (e.g., already clean masks in morphological cleanup tests) incur zero redundant solves.

    Returns
    -------
    manifest_arrays:
        Dict ready for ``np.savez_compressed(path, **manifest_arrays)`` compatible with
        ``m9_tier_worker.py`` (``masks, lower_band, target_freq, tags, indices``).
    occurrence_ledger:
        1-to-1 occurrence records preserving every original draw without deduplication bias.
    """
    cache = known_cache or {}
    unique_key_to_uid: dict[tuple[str, int], int] = {}
    u_masks: list[np.ndarray] = []
    u_lbs: list[int] = []
    u_tfs: list[float] = []
    u_tags: list[str] = []
    ledger: list[dict[str, Any]] = []

    for tag in sorted(batches):
        spec = batches[tag]
        masks = np.asarray(spec["masks"], dtype=np.uint8)
        lb = int(spec["lower_band"])
        tf = float(spec["target_freq"])
        for sample_idx in range(len(masks)):
            m = masks[sample_idx]
            digest = mask_sha256(m)
            key = (digest, lb)
            if key in cache:
                ledger.append({
                    "tag": str(tag),
                    "sample_idx": int(sample_idx),
                    "lower_band": lb,
                    "target_freq": tf,
                    "mask_sha256": digest,
                    "unique_solve_id": None,
                    "cached_edges": (
                        float(cache[key]["lower_edge"]),
                        float(cache[key]["upper_edge"]),
                    ),
                })
                continue
            if key not in unique_key_to_uid:
                uid = len(u_masks)
                unique_key_to_uid[key] = uid
                u_masks.append(m)
                u_lbs.append(lb)
                u_tfs.append(tf)
                u_tags.append(str(tag))
            ledger.append({
                "tag": str(tag),
                "sample_idx": int(sample_idx),
                "lower_band": lb,
                "target_freq": tf,
                "mask_sha256": digest,
                "unique_solve_id": int(unique_key_to_uid[key]),
                "cached_edges": None,
            })

    if u_masks:
        manifest = {
            "masks": np.stack(u_masks, axis=0).astype(np.uint8),
            "lower_band": np.asarray(u_lbs, dtype=np.int32),
            "target_freq": np.asarray(u_tfs, dtype=np.float32),
            "tags": np.asarray(u_tags, dtype=object),
            "indices": np.arange(len(u_masks), dtype=np.int32),
        }
    else:
        manifest = {
            "masks": np.zeros((0, 64, 64), dtype=np.uint8),
            "lower_band": np.zeros((0,), dtype=np.int32),
            "target_freq": np.zeros((0,), dtype=np.float32),
            "tags": np.zeros((0,), dtype=object),
            "indices": np.zeros((0,), dtype=np.int32),
        }
    return manifest, ledger


def unpack_and_summarize_mpb_batches(
    batches: Mapping[str, Mapping[str, Any]],
    ledger: Sequence[Mapping[str, Any]],
    solved_rows: Sequence[Mapping[str, Any]],
    *,
    development_masks: np.ndarray | None = None,
    compute_patch8_seams: bool = False,
) -> dict[str, Any]:
    """Reconstruct unfiltered per-draw MPB + geometric legality metrics from deduplicated solves."""
    uid_to_edges: dict[int, tuple[float, float]] = {}
    for row in solved_rows:
        uid_to_edges[int(row["index"])] = (float(row["lower_edge"]), float(row["upper_edge"]))

    rows_by_tag: dict[str, list[dict[str, Any]]] = {str(t): [] for t in batches}
    for entry in ledger:
        tag = str(entry["tag"])
        sidx = int(entry["sample_idx"])
        tf = float(entry["target_freq"])
        lb = int(entry["lower_band"])
        if entry["cached_edges"] is not None:
            lo, hi = float(entry["cached_edges"][0]), float(entry["cached_edges"][1])
        else:
            uid = int(entry["unique_solve_id"])
            if uid not in uid_to_edges:
                raise ValueError(f"missing MPB result for unique_solve_id={uid} (tag={tag})")
            lo, hi = uid_to_edges[uid]
        mask = np.asarray(batches[tag]["masks"][sidx], dtype=np.uint8)
        width = hi - lo
        center = 0.5 * (lo + hi)
        margin = min(tf - lo, hi - tf)
        is_open = bool(width > 0.0)
        is_hit = bool(lo < tf < hi)
        no_iso = is_no_isolated_pixel_periodic(mask)
        conn = is_connected_dielectric_periodic(mask)
        rows_by_tag[tag].append({
            "sample_idx": sidx,
            "lower_band": lb,
            "target_freq": tf,
            "lower_edge": lo,
            "upper_edge": hi,
            "width": width,
            "center": center,
            "margin": margin,
            "rel_gap": float(width / center) if (is_open and center > 0.0) else 0.0,
            "center_err": abs(center - tf),
            "is_open": is_open,
            "is_hit": is_hit,
            "no_isolated_pixel": no_iso,
            "connected_material": conn,
            "is_screened_hit": bool(is_hit and no_iso),
            "is_connected_hit": bool(is_hit and no_iso and conn),
        })

    summaries: dict[str, Any] = {}
    for tag, rows in rows_by_tag.items():
        masks = np.asarray(batches[tag]["masks"], dtype=np.uint8)
        n = len(rows)
        open_rows = [r for r in rows if r["is_open"]]
        qual = compute_batch_quality_metrics(masks, development_masks=development_masks)
        summary: dict[str, Any] = {
            "n": n,
            "open_count": len(open_rows),
            "open_rate": float(len(open_rows) / max(n, 1)),
            "hit_count": sum(1 for r in rows if r["is_hit"]),
            "hit_rate": float(sum(1 for r in rows if r["is_hit"]) / max(n, 1)),
            "screened_hit_count": sum(1 for r in rows if r["is_screened_hit"]),
            "screened_hit_rate": float(sum(1 for r in rows if r["is_screened_hit"]) / max(n, 1)),
            "connected_hit_count": sum(1 for r in rows if r["is_connected_hit"]),
            "connected_hit_rate": float(sum(1 for r in rows if r["is_connected_hit"]) / max(n, 1)),
            "open_rel_gap_mean": (
                float(np.mean([r["rel_gap"] for r in open_rows])) if open_rows else 0.0
            ),
            "center_err_mean": float(np.mean([r["center_err"] for r in rows])) if rows else 0.0,
            "margin_mean": float(np.mean([r["margin"] for r in rows])) if rows else 0.0,
            "no_isolated_pixel_rate": qual["no_isolated_pixel_rate"],
            "connected_material_rate": qual["connected_material_rate"],
            "mean_edge_density": qual["mean_edge_density"],
            "d4_unique_rate": qual["d4_unique_rate"],
            "novel_vs_dev_rate": qual["novel_vs_dev_rate"],
            "mean_pairwise_jaccard_dist": qual["mean_pairwise_jaccard_dist"],
        }
        if compute_patch8_seams and masks.shape[-1] % 8 == 0:
            pdiag = patch_batch_diagnostics(masks, 8)["shape_weighted"]
            b_jump = float(pdiag["boundary_jump_rate"])
            i_jump = float(pdiag["interior_jump_rate"])
            summary["patch8_boundary_jump_rate"] = b_jump
            summary["patch8_interior_jump_rate"] = i_jump
            summary["patch8_seam_ratio"] = float(b_jump / max(i_jump, 1e-12))
        summaries[tag] = summary
    return {"summaries": summaries, "rows_by_tag": rows_by_tag}


def sample_guided_checkpoint_batch(
    *,
    model: Any,
    model_config: Mapping[str, Any],
    lower_band: int,
    target_freq: float,
    use_freq_condition: bool,
    count: int = 64,
    batch_size: int = 32,
    sample_seed: int = 20269001,
    device: str = "cpu",
    clean_guidance_callback: Any | None = None,
) -> np.ndarray:
    """Unified paired-noise sampler across DDPM (U-Net/DiT), Flow Matching (U-Net/DiT), and cVAE."""
    import torch

    from phc2d.inverse.generative.diffusion import DiffusionSampler, NoiseScheduler
    from phc2d.inverse.generative.flow_matching import euler_sample

    training_cfg = model_config["training"]
    num_pairs = int(training_cfg["num_pairs"])
    objective = str(training_cfg.get("objective", "ddpm"))
    model_name = str(model_config.get("model_name", "periodic_conditional_ddpm_grid"))
    is_vae = model_name == "conditional_vae_grid"
    is_flow = objective == "flow_matching"

    if is_vae and clean_guidance_callback is not None:
        raise ValueError("single-step cVAE decoder does not support iterative clean-state trajectory guidance")

    cond_full = torch.zeros((batch_size, num_pairs + 4), device=device, dtype=torch.float32)
    cond_full[:, int(lower_band) - 1] = 1.0
    if use_freq_condition:
        cond_full[:, num_pairs] = float(target_freq)
        cond_full[:, num_pairs + 1] = 1.0

    chunks: list[np.ndarray] = []
    with torch.no_grad():
        if is_flow:
            flow_steps = int(model_config.get("flow_steps", 50))
            time_scale = float(model_config["diffusion"]["num_train_timesteps"])
            for off in range(0, int(count), int(batch_size)):
                bs = min(int(batch_size), int(count) - off)
                values = euler_sample(
                    lambda x, t, c: model(x, t * time_scale, c),
                    shape=(bs, *tuple(int(v) for v in model_config["model"]["input_shape"])),
                    condition=cond_full[:bs],
                    steps=flow_steps,
                    seed=int(sample_seed) + off,
                    device=device,
                    clean_guidance_callback=clean_guidance_callback,
                )
                chunks.append(values[:, 0].detach().cpu().numpy())
        elif is_vae:
            module = getattr(model, "module", model)
            for off in range(0, int(count), int(batch_size)):
                bs = min(int(batch_size), int(count) - off)
                gen = torch.Generator(device=str(device)).manual_seed(int(sample_seed) + off)
                latent = torch.randn((bs, int(module.latent_dim)), generator=gen, device=device)
                values = module.decode(latent, cond_full[:bs])
                chunks.append(values[:, 0].detach().cpu().numpy())
        else:
            scheduler = NoiseScheduler(torch=torch, device=device, **model_config["diffusion"])
            sampler = DiffusionSampler(scheduler)
            for off in range(0, int(count), int(batch_size)):
                bs = min(int(batch_size), int(count) - off)
                values = sampler.sample(
                    model=model,
                    condition=cond_full[:bs],
                    num_samples=bs,
                    seed=int(sample_seed) + off,
                    device=device,
                    clip_x0=True,
                    variance_type="posterior",
                    guidance_callback=clean_guidance_callback,
                )
                chunks.append(values[:, 0].detach().cpu().numpy())

    raw = np.concatenate(chunks, axis=0)
    threshold = 0.5 if is_vae else 0.0
    return (raw > threshold).astype(np.uint8)
