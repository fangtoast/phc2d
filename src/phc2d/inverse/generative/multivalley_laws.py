"""Frozen multi-valley calibrated Bloch-PWE physical law specs for high-order band guidance.

Implements ``MultiValleyPWELawSpec`` sharing the exact plug-and-play predictor protocol
(``lower_band``, ``feature_names``, ``trust_radius``, ``predict_numpy``, ``predict_torch``,
``save_json``, ``load_json``) of :class:`~phc2d.inverse.generative.spectral_laws.AnalyticLawSpec`,
so ``make_physlaw_guidance``, ``sample_guided_checkpoint_batch``, and ``rank_analytic_best_of_n``
work seamlessly across both low-order Fourier-phase laws and high-order multi-valley laws.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from phc2d.inverse.generative.spectral_laws import (
    AnalyticLawSpec,
    DEFAULT_QUAD_GROUPS,
    DEFAULT_SHELLS,
    DEFAULT_TRIAD_GROUPS,
    HIGH_ORDER_SHELLS,
    HIGH_ORDER_TRIAD_GROUPS,
    compute_spectral_features_numpy,
    compute_spectral_features_torch,
    compute_trispectrum_features_numpy,
    compute_trispectrum_features_torch,
)
from phc2d.physics.anisotropic_bloch_pwe import (
    AnisotropicBlochOperator,
    DEFAULT_ENVELOPE_TEMPERATURES,
    DEFAULT_STAR_TEMPERATURE,
    DEFAULT_VGAP_TEMPERATURE,
)


@dataclass(frozen=True)
class MultiValleyPWELawSpec:
    """Frozen calibrated multi-valley anisotropic Bloch-PWE (+ optional multi-wave FFT residual) law."""

    lower_band: int
    feature_names: tuple[str, ...]
    width_intercept: float
    width_coef: tuple[float, ...]
    center_intercept: float
    center_coef: tuple[float, ...]
    feature_mean: tuple[float, ...]
    feature_std: tuple[float, ...]
    trust_radius: float
    grid_shape: tuple[int, int] = (64, 64)
    k_grid_side: int = 9
    max_g2: int = 25
    anisotropic: bool = True
    sigma_px: float = 0.55
    normal_damping: float = 1e-4
    epsilon: tuple[float, float] = (1.0, 8.9)
    envelope_temperatures: tuple[float, ...] = DEFAULT_ENVELOPE_TEMPERATURES
    star_temperature: float = DEFAULT_STAR_TEMPERATURE
    vgap_temperature: float = DEFAULT_VGAP_TEMPERATURE
    include_spectral_residual: bool = True
    damping: float = 1e-5
    trispectrum_damping: float = 1e-6
    metadata: dict[str, Any] = field(default_factory=dict)
    _operator_cache: dict[tuple[int, int], AnisotropicBlochOperator] = field(
        default_factory=dict, init=False, repr=False, compare=False
    )

    def __post_init__(self) -> None:
        n = len(self.feature_names)
        if n == 0:
            raise ValueError("feature_names must not be empty")
        for label, seq in (
            ("width_coef", self.width_coef),
            ("center_coef", self.center_coef),
            ("feature_mean", self.feature_mean),
            ("feature_std", self.feature_std),
        ):
            if len(seq) != n:
                raise ValueError(f"{label} length {len(seq)} != feature_names length {n}")
        if any(s <= 0.0 for s in self.feature_std):
            raise ValueError("feature_std entries must be strictly positive")
        if self.trust_radius <= 0.0:
            raise ValueError("trust_radius must be strictly positive")

    def _operator(self, shape: tuple[int, int]) -> AnisotropicBlochOperator:
        key = (int(shape[0]), int(shape[1]))
        if key not in self._operator_cache:
            num_bands = max(11, int(self.lower_band) + 2)
            self._operator_cache[key] = AnisotropicBlochOperator(
                key,
                k_grid_side=self.k_grid_side,
                max_g2=self.max_g2,
                num_bands=num_bands,
                anisotropic=self.anisotropic,
                sigma_px=self.sigma_px,
                normal_damping=self.normal_damping,
                epsilon=self.epsilon,
                envelope_temperatures=self.envelope_temperatures,
                star_temperature=self.star_temperature,
                vgap_temperature=self.vgap_temperature,
            )
        return self._operator_cache[key]

    def predict_numpy(
        self,
        masks: np.ndarray,
        *,
        active_features: Sequence[str] | None = None,
        batch_size: int = 64,
        device: str = "cpu",
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Return ``(width_hat, center_hat, trust_distance)`` on NumPy masks."""
        arr = np.asarray(masks, dtype=np.float64)
        single = arr.ndim == 2
        grid = arr[None, :, :] if single else arr
        op = self._operator((grid.shape[-2], grid.shape[-1]))
        feats = op.extract_features_numpy(
            grid, lower_band=self.lower_band, batch_size=batch_size, device=device
        )
        if self.include_spectral_residual:
            ho_shells = DEFAULT_SHELLS + HIGH_ORDER_SHELLS
            ho_triads = {**DEFAULT_TRIAD_GROUPS, **HIGH_ORDER_TRIAD_GROUPS}
            feats.update(
                compute_spectral_features_numpy(
                    grid, shells=ho_shells, triad_groups=ho_triads, damping=self.damping
                )
            )
            feats.update(
                compute_trispectrum_features_numpy(
                    grid, quad_groups=DEFAULT_QUAD_GROUPS, damping=self.trispectrum_damping
                )
            )
        x = np.column_stack([feats[k] for k in self.feature_names]).astype(np.float64)
        w_coef = np.asarray(self.width_coef, dtype=np.float64)
        c_coef = np.asarray(self.center_coef, dtype=np.float64)
        if active_features is not None:
            active_set = set(active_features)
            mask = np.array([1.0 if name in active_set else 0.0 for name in self.feature_names])
            w_coef = w_coef * mask
            c_coef = c_coef * mask
        width = float(self.width_intercept) + x @ w_coef
        center = float(self.center_intercept) + x @ c_coef
        z = (x - np.asarray(self.feature_mean, dtype=np.float64)) / np.asarray(
            self.feature_std, dtype=np.float64
        )
        dist = np.linalg.norm(z, axis=1)
        if single:
            return width[0], center[0], dist[0]
        return width, center, dist

    def predict_torch(
        self,
        fraction: Any,
        *,
        active_features: Sequence[str] | None = None,
        phase_permutation: Sequence[int] | None = None,
    ) -> tuple[Any, Any, Any]:
        """Differentiable ``(width_hat, center_hat, trust_distance)`` in PyTorch."""
        import torch

        grid = fraction[:, 0] if (fraction.ndim == 4 and fraction.shape[1] == 1) else fraction
        op = self._operator((int(grid.shape[-2]), int(grid.shape[-1])))
        feats = op.extract_features_torch(grid, lower_band=self.lower_band)
        if self.include_spectral_residual:
            ho_shells = DEFAULT_SHELLS + HIGH_ORDER_SHELLS
            ho_triads = {**DEFAULT_TRIAD_GROUPS, **HIGH_ORDER_TRIAD_GROUPS}
            feats.update(
                compute_spectral_features_torch(
                    grid, shells=ho_shells, triad_groups=ho_triads, damping=self.damping
                )
            )
            feats.update(
                compute_trispectrum_features_torch(
                    grid, quad_groups=DEFAULT_QUAD_GROUPS, damping=self.trispectrum_damping
                )
            )
        x = torch.stack([feats[k] for k in self.feature_names], dim=1)
        dtype, device = x.dtype, x.device
        w_coef = torch.tensor(self.width_coef, dtype=dtype, device=device)
        c_coef = torch.tensor(self.center_coef, dtype=dtype, device=device)
        if phase_permutation is not None:
            phase_idx = [
                i for i, name in enumerate(self.feature_names)
                if name.startswith(("breal_", "bphase_", "qreal_", "qphase_"))
            ]
            if len(phase_permutation) != len(phase_idx):
                raise ValueError("phase_permutation length must match phase feature count")
            perm = torch.tensor(phase_permutation, dtype=torch.long, device=device)
            w_coef[phase_idx] = w_coef[phase_idx].clone()[perm]
            c_coef[phase_idx] = c_coef[phase_idx].clone()[perm]
        if active_features is not None:
            active_set = set(active_features)
            mask = torch.tensor(
                [1.0 if name in active_set else 0.0 for name in self.feature_names],
                dtype=dtype,
                device=device,
            )
            w_coef = w_coef * mask
            c_coef = c_coef * mask
        width = float(self.width_intercept) + x @ w_coef
        center = float(self.center_intercept) + x @ c_coef
        mean = torch.tensor(self.feature_mean, dtype=dtype, device=device)
        std = torch.tensor(self.feature_std, dtype=dtype, device=device)
        z = (x - mean) / std
        dist = torch.sqrt((z * z).sum(dim=1) + 1e-12)
        return width, center, dist

    def to_dict(self) -> dict[str, Any]:
        return {
            "law_family": "multivalley_bloch_pwe",
            "lower_band": int(self.lower_band),
            "feature_names": list(self.feature_names),
            "width_intercept": float(self.width_intercept),
            "width_coef": [float(v) for v in self.width_coef],
            "center_intercept": float(self.center_intercept),
            "center_coef": [float(v) for v in self.center_coef],
            "feature_mean": [float(v) for v in self.feature_mean],
            "feature_std": [float(v) for v in self.feature_std],
            "trust_radius": float(self.trust_radius),
            "grid_shape": list(self.grid_shape),
            "k_grid_side": int(self.k_grid_side),
            "max_g2": int(self.max_g2),
            "anisotropic": bool(self.anisotropic),
            "sigma_px": float(self.sigma_px),
            "normal_damping": float(self.normal_damping),
            "epsilon": [float(self.epsilon[0]), float(self.epsilon[1])],
            "envelope_temperatures": [float(t) for t in self.envelope_temperatures],
            "star_temperature": float(self.star_temperature),
            "vgap_temperature": float(self.vgap_temperature),
            "include_spectral_residual": bool(self.include_spectral_residual),
            "damping": float(self.damping),
            "trispectrum_damping": float(self.trispectrum_damping),
            "metadata": dict(self.metadata),
        }

    @classmethod
    def from_dict(cls, payload: Mapping[str, Any]) -> "MultiValleyPWELawSpec":
        gs = payload.get("grid_shape", [64, 64])
        eps = payload.get("epsilon", [1.0, 8.9])
        temps = payload.get("envelope_temperatures", DEFAULT_ENVELOPE_TEMPERATURES)
        return cls(
            lower_band=int(payload["lower_band"]),
            feature_names=tuple(str(v) for v in payload["feature_names"]),
            width_intercept=float(payload["width_intercept"]),
            width_coef=tuple(float(v) for v in payload["width_coef"]),
            center_intercept=float(payload["center_intercept"]),
            center_coef=tuple(float(v) for v in payload["center_coef"]),
            feature_mean=tuple(float(v) for v in payload["feature_mean"]),
            feature_std=tuple(float(v) for v in payload["feature_std"]),
            trust_radius=float(payload["trust_radius"]),
            grid_shape=(int(gs[0]), int(gs[1])),
            k_grid_side=int(payload.get("k_grid_side", 9)),
            max_g2=int(payload.get("max_g2", 25)),
            anisotropic=bool(payload.get("anisotropic", True)),
            sigma_px=float(payload.get("sigma_px", 0.55)),
            normal_damping=float(payload.get("normal_damping", 1e-4)),
            epsilon=(float(eps[0]), float(eps[1])),
            envelope_temperatures=tuple(float(t) for t in temps),
            star_temperature=float(payload.get("star_temperature", DEFAULT_STAR_TEMPERATURE)),
            vgap_temperature=float(payload.get("vgap_temperature", DEFAULT_VGAP_TEMPERATURE)),
            include_spectral_residual=bool(payload.get("include_spectral_residual", True)),
            damping=float(payload.get("damping", 1e-5)),
            trispectrum_damping=float(payload.get("trispectrum_damping", 1e-6)),
            metadata=dict(payload.get("metadata", {})),
        )

    def save_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2, allow_nan=False) + "\n", encoding="utf8")

    @classmethod
    def load_json(cls, path: Path) -> "MultiValleyPWELawSpec":
        return cls.from_dict(json.loads(path.read_text(encoding="utf8")))


def load_any_physlaw_spec(path: str | Path) -> AnalyticLawSpec | MultiValleyPWELawSpec:
    """Load either :class:`AnalyticLawSpec` or :class:`MultiValleyPWELawSpec` transparently from JSON."""
    p = Path(path)
    payload = json.loads(p.read_text(encoding="utf8"))
    if payload.get("law_family") == "multivalley_bloch_pwe":
        return MultiValleyPWELawSpec.from_dict(payload)
    return AnalyticLawSpec.from_dict(payload)


__all__ = ["MultiValleyPWELawSpec", "load_any_physlaw_spec"]
