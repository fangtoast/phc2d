"""Differentiable Ho-Chan-Soukoulis anisotropic tensor Bloch-PWE and multi-valley descriptors.

Addresses two root physical causes of finite-cutoff PWE and single-law failure on high-order
freeform 2D TE photonic bands (B4-B5 and B7-B10):
1. Li's Fourier factorization jump across high-contrast dielectric interfaces: replaces
   isotropic Laurent inverse permittivity ``fft2(1/eps)`` with the covariant 2x2 subpixel
   inverse-permittivity tensor ``Theta = eta_par * I + (eta_perp - eta_par) * (g g^T / (|g|^2 + delta))``
   over a D4-symmetric circular reciprocal disk ``|G|^2 <= max_g2``.
2. Multi-valley Brillouin-zone extremum switching (N_eff ~ 6-9 interior valleys): folds
   exact time-reversal pairs ``k ~ -k`` and extracts smooth multi-temperature LogSumExp
   envelopes and D4-star dispersion invariants via degeneracy-safe Hellmann-Feynman autograd.

Heavy dependencies (``torch``) remain lazy-imported so lightweight CLI checks stay fast.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import math
from typing import Any, Sequence

import numpy as np

from phc2d.data.full_cell_grid import build_full_bz_grid

DEFAULT_ENVELOPE_TEMPERATURES: tuple[float, ...] = (0.002, 0.006, 0.018)
DEFAULT_STAR_TEMPERATURE: float = 0.0025
DEFAULT_VGAP_TEMPERATURE: float = 0.003


def make_circular_g_basis(max_g2: int) -> np.ndarray:
    """Return D4-symmetric integer reciprocal lattice vectors ``(Gx, Gy)`` with ``|G|^2 <= max_g2``."""
    if int(max_g2) < 1:
        raise ValueError("max_g2 must be >= 1")
    rmax = int(math.floor(math.sqrt(float(max_g2))))
    pts = [
        (gx, gy)
        for gx in range(-rmax, rmax + 1)
        for gy in range(-rmax, rmax + 1)
        if gx * gx + gy * gy <= int(max_g2)
    ]
    return np.asarray(pts, dtype=np.int64)


def fold_time_reversal_kpoints(
    k_points: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, tuple[int, ...], tuple[str, ...]]:
    """Fold ``k`` and ``-k`` under exact time-reversal symmetry ``f(-k) == f(k)`` and label D4 stars.

    Returns
    -------
    unique_k:
        Time-reversal-unique wavevectors of shape ``(K_tr, 2)``.
    weights:
        Normalized Brillouin-zone quadrature weights summing to 1.0.
    star_ids:
        Canonical ``D4`` star index ``0 .. S-1`` for each folded wavevector.
    star_labels:
        Deterministic names ``star_00 .. star_{S-1}`` sorted by ``(|kx|<=|ky|)``.
    """
    pts = np.asarray(k_points, dtype=np.float64)
    if pts.ndim != 2 or pts.shape[1] != 2 or len(pts) == 0 or not np.isfinite(pts).all():
        raise ValueError("k_points must be a non-empty finite array of shape (K, 2)")

    uniq: list[tuple[float, float]] = []
    weights: list[float] = []
    raw_star_keys: list[tuple[int, int]] = []
    seen_tr: dict[tuple[int, int], int] = {}

    for kx, ky in pts:
        ix = int(round(float(kx) * 1_000_000))
        iy = int(round(float(ky) * 1_000_000))
        canon_tr = min((ix, iy), (-ix, -iy))
        if canon_tr in seen_tr:
            weights[seen_tr[canon_tr]] += 1.0
            continue
        seen_tr[canon_tr] = len(uniq)
        uniq.append((float(kx), float(ky)))
        weights.append(1.0)
        ax, ay = abs(ix), abs(iy)
        raw_star_keys.append((min(ax, ay), max(ax, ay)))

    sorted_stars = sorted(set(raw_star_keys))
    star_to_id = {key: idx for idx, key in enumerate(sorted_stars)}
    star_ids = tuple(star_to_id[key] for key in raw_star_keys)
    star_labels = tuple(f"s{idx:02d}" for idx in range(len(sorted_stars)))

    w_arr = np.asarray(weights, dtype=np.float64)
    w_arr /= float(w_arr.sum())
    return np.asarray(uniq, dtype=np.float64), w_arr, star_ids, star_labels


def resolve_multivalley_feature_names(
    k_grid_side: int = 9,
    *,
    envelope_temperatures: Sequence[float] = DEFAULT_ENVELOPE_TEMPERATURES,
) -> tuple[str, ...]:
    """Return canonical D4-invariant multi-valley feature names for a centered square BZ grid."""
    k_full, _ = build_full_bz_grid(int(k_grid_side))
    _, _, star_ids, star_labels = fold_time_reversal_kpoints(k_full)
    names: list[str] = []
    for idx, _ in enumerate(envelope_temperatures):
        names.extend((f"mv_lo_t{idx}", f"mv_hi_t{idx}", f"mv_w_t{idx}"))
    counts = np.bincount(np.asarray(star_ids, dtype=np.int64), minlength=len(star_labels))
    for sid, label in enumerate(star_labels):
        names.extend((f"mv_{label}_lo_max", f"mv_{label}_hi_min"))
        if int(counts[sid]) > 1:
            names.extend((f"mv_{label}_lo_mean", f"mv_{label}_hi_mean"))
    names.extend(("mv_vgap_min", "mv_vgap_mean"))
    return tuple(names)


def _degeneracy_safe_eigvalsh(matrix: Any, library=None) -> Any:
    """Hermitian eigenvalues with degeneracy-safe Hellmann-Feynman first-order autograd.

    Standard ``eigh`` backward divides by ``1 / (lambda_i - lambda_j)`` for eigenvector
    derivatives, which can emit ``NaN`` at exact symmetry degeneracies (e.g. Gamma/M on
    C4-symmetric cells) even when the loss depends only on eigenvalues. Using
    ``dL/dH = V diag(dL/dlambda) V^H`` eliminates zero denominators while matching exact
    analytical eigenvalue derivatives everywhere eigenvalues are simple.
    """
    import torch

    class _SafeEigvalshFn(torch.autograd.Function):
        @staticmethod
        def forward(ctx: Any, mat: Any) -> Any:
            # cuSOLVER uses parallel syevjBatched only for M <= 32 and falls back to a slow
            # sequential host-stream loop for M > 32; dispatching M > 32 eigh to multi-core CPU
            # LAPACK while keeping FFT assembly and backward GEMM on GPU is 15-40x faster.
            if library:
                from .batched_hermitian import batched_eigh
                evals, evecs = batched_eigh(mat, library)
            elif mat.is_cuda and mat.shape[-1] > 32:
                evals_c, evecs_c = torch.linalg.eigh(mat.cpu())
                evals = evals_c.to(device=mat.device)
                evecs = evecs_c.to(device=mat.device)
            else:
                evals, evecs = torch.linalg.eigh(mat)
            ctx.save_for_backward(evecs)
            return evals

        @staticmethod
        def backward(ctx: Any, grad_evals: Any) -> Any:
            (evecs,) = ctx.saved_tensors
            scaled = evecs * grad_evals.to(evecs.dtype).unsqueeze(-2)
            grad_mat = scaled @ evecs.conj().transpose(-1, -2)
            return 0.5 * (grad_mat + grad_mat.conj().transpose(-1, -2))

    return _SafeEigvalshFn.apply(matrix)


class AnisotropicBlochOperator:
    """Differentiable circular-basis TE Bloch operator with subpixel anisotropic tensor smoothing."""

    def __init__(
        self,
        shape: tuple[int, int],
        *,
        k_grid_side: int = 9,
        max_g2: int = 25,
        num_bands: int = 11,
        anisotropic: bool = True,
        sigma_px: float = 0.55,
        normal_damping: float = 1e-4,
        epsilon: tuple[float, float] = (1.0, 8.9),
        envelope_temperatures: Sequence[float] = DEFAULT_ENVELOPE_TEMPERATURES,
        star_temperature: float = DEFAULT_STAR_TEMPERATURE,
        vgap_temperature: float = DEFAULT_VGAP_TEMPERATURE,
    ) -> None:
        self.shape = (int(shape[0]), int(shape[1]))
        if len(shape) != 2 or self.shape[0] != self.shape[1]:
            raise ValueError("AnisotropicBlochOperator requires a square 2D grid shape (N, N)")
        g_np = make_circular_g_basis(int(max_g2))
        max_comp = int(np.abs(g_np).max())
        if min(self.shape) <= 4 * max_comp:
            raise ValueError(
                f"grid shape {self.shape} must exceed 4 * max|G| = {4 * max_comp} to prevent difference aliasing"
            )
        if int(num_bands) < 2 or int(num_bands) > len(g_np):
            raise ValueError(f"num_bands={num_bands} incompatible with basis size M={len(g_np)}")
        if not (0.0 < float(epsilon[0]) < float(epsilon[1])):
            raise ValueError("epsilon=(eps_air, eps_material) must satisfy 0 < eps_air < eps_material")
        if float(sigma_px) < 0.0 or float(normal_damping) <= 0.0:
            raise ValueError("sigma_px must be >= 0 and normal_damping must be > 0")
        if any(float(t) <= 0.0 for t in envelope_temperatures) or star_temperature <= 0.0 or vgap_temperature <= 0.0:
            raise ValueError("multi-valley LogSumExp temperatures must be strictly positive")

        self.k_grid_side = int(k_grid_side)
        self.max_g2 = int(max_g2)
        self.num_bands = int(num_bands)
        self.anisotropic = bool(anisotropic)
        self.sigma_px = float(sigma_px)
        self.normal_damping = float(normal_damping)
        self.epsilon = (float(epsilon[0]), float(epsilon[1]))
        self.envelope_temperatures = tuple(float(t) for t in envelope_temperatures)
        self.star_temperature = float(star_temperature)
        self.vgap_temperature = float(vgap_temperature)

        k_full, _ = build_full_bz_grid(self.k_grid_side)
        k_tr, k_weights, star_ids, star_labels = fold_time_reversal_kpoints(k_full)
        self.g_basis_np = g_np
        self.k_tr_np = k_tr
        self.k_weights_np = k_weights
        self.star_ids = star_ids
        self.star_labels = star_labels
        self.feature_names = resolve_multivalley_feature_names(
            self.k_grid_side, envelope_temperatures=self.envelope_temperatures
        )
        self._cache: dict[tuple[str, Any], dict[str, Any]] = {}
        self._validated_windows: set[float] = set()

    @property
    def basis_size(self) -> int:
        return int(len(self.g_basis_np))

    def _tensors(self, device: Any, dtype: Any) -> dict[str, Any]:
        import torch

        key = (str(device), dtype)
        if key in self._cache:
            return self._cache[key]

        h, w = self.shape
        g = torch.as_tensor(self.g_basis_np, dtype=torch.long, device=device)
        diff = g[:, None, :] - g[None, :, :]
        row_idx = diff[..., 1] % h
        col_idx = diff[..., 0] % w

        k_t = torch.as_tensor(self.k_tr_np, dtype=dtype, device=device)
        g_f = g.to(dtype=dtype)
        qx = k_t[:, None, 0] + g_f[None, :, 0]
        qy = k_t[:, None, 1] + g_f[None, :, 1]
        pxx = qx[:, :, None] * qx[:, None, :]
        pyy = qy[:, :, None] * qy[:, None, :]
        pxy = qx[:, :, None] * qy[:, None, :] + qy[:, :, None] * qx[:, None, :]

        fy = torch.fft.fftfreq(h, d=1.0, device=device, dtype=dtype)
        fx = torch.fft.fftfreq(w, d=1.0, device=device, dtype=dtype)
        ky, kx = torch.meshgrid(fy, fx, indexing="ij")
        if self.sigma_px <= 0.0:
            gauss_fft = torch.ones((h, w), device=device, dtype=dtype)
        else:
            gauss_fft = torch.exp(
                -2.0 * (math.pi ** 2) * (self.sigma_px ** 2) * (kx * kx + ky * ky)
            )

        log_w = torch.as_tensor(
            np.log(np.maximum(self.k_weights_np, 1e-12)), dtype=dtype, device=device
        )[None, :]
        star_arr = np.asarray(self.star_ids, dtype=np.int64)
        star_indices = tuple(
            torch.as_tensor(np.nonzero(star_arr == sid)[0], dtype=torch.long, device=device)
            for sid in range(len(self.star_labels))
        )

        bundle = {
            "row_idx": row_idx,
            "col_idx": col_idx,
            "pxx": pxx,
            "pyy": pyy,
            "pxy": pxy,
            "p_iso": pxx + pyy,
            "gauss_fft": gauss_fft,
            "log_w": log_w,
            "star_indices": star_indices,
        }
        self._cache[key] = bundle
        return bundle

    def dispersion_torch(self, fraction: Any, *, backend: str = "auto") -> Any:
        """Return differentiable band frequencies ``(B, K_tr, num_bands)`` for ``fraction in [0, 1]``."""
        import torch

        grid = fraction[:, 0] if (fraction.ndim == 4 and fraction.shape[1] == 1) else fraction
        if grid.ndim != 3 or tuple(grid.shape[-2:]) != self.shape:
            raise ValueError(f"expected fraction batch with spatial shape {self.shape}, got {tuple(fraction.shape)}")
        work_dtype = torch.float64 if grid.dtype == torch.float64 else torch.float32
        u = grid.to(dtype=work_dtype)
        b = self._tensors(u.device, work_dtype)
        eps_air, eps_mat = self.epsilon
        row_idx, col_idx = b["row_idx"], b["col_idx"]

        if not self.anisotropic:
            eta = (eps_air + (eps_mat - eps_air) * u).reciprocal()
            c_eta = torch.fft.fft2(eta, norm="forward")
            mat = c_eta[:, row_idx, col_idx][:, None] * b["p_iso"][None]
        else:
            theta, _ = self.interface_tensor(u)
            return self.tensor_dispersion(theta, backend=backend)
        return self._frequencies(mat, backend)

    def inverse_rule_dispersion(self, u: Any, *, direct_weight: float = 0.0,
                                backend: str = "auto", binary_extension: bool = False) -> Any:
        """Scalar TE spectrum using the inverse of the truncated epsilon convolution.

        Both scalar rules use the same disk. Their convex mixture interpolates
        between inverse-after-projection and projection-after-inversion.
        The interface tensor is bypassed for this comparison.
        With binary_extension, interpolate reciprocal permittivity linearly
        between the two pure phases. This preserves binary values and gives
        the direct convolution its finite material-swap slope at both ends.
        """
        import torch

        if not 0 <= direct_weight <= 1:
            raise ValueError("direct_weight must lie in [0, 1]")
        if u.ndim != 3 or tuple(u.shape[-2:]) != self.shape:
            raise ValueError("Expected a batch of dielectric fractions on the operator grid")
        u = u.to(torch.float64 if u.dtype == torch.float64 else torch.float32)
        b = self._tensors(u.device, u.dtype)
        air, material = self.epsilon
        epsilon = air + (material - air) * u

        def convolution(field):
            coeff = torch.fft.fft2(field, norm="forward")
            return coeff[:, b["row_idx"], b["col_idx"]]

        inverse = torch.linalg.inv(convolution(epsilon))
        if direct_weight:
            reciprocal = (1 / air + (1 / material - 1 / air) * u
                          if binary_extension else epsilon.reciprocal())
            inverse = (1 - direct_weight) * inverse + direct_weight * convolution(reciprocal)
        eta = (inverse + inverse.mH) * 0.5
        return self._frequencies(eta[:, None] * b["p_iso"][None], backend)

    def interface_tensor(self, u: Any):
        """Return (xx, yy, xy) and squared gradient magnitude on the input grid."""
        import torch
        b = self._tensors(u.device, u.dtype)
        eps_air, eps_mat = self.epsilon
        gauss_fft = b["gauss_fft"]
        u_smooth = torch.fft.ifft2(torch.fft.fft2(u) * gauss_fft).real.clamp(0.0, 1.0)
        eta_raw = (eps_air + (eps_mat - eps_air) * u).reciprocal()
        eta_par = torch.fft.ifft2(torch.fft.fft2(eta_raw) * gauss_fft).real
        eta_perp = (eps_air + (eps_mat - eps_air) * u_smooth).reciprocal()

        gx = 0.5 * (torch.roll(u_smooth, -1, dims=-1) - torch.roll(u_smooth, 1, dims=-1))
        gy = 0.5 * (torch.roll(u_smooth, -1, dims=-2) - torch.roll(u_smooth, 1, dims=-2))
        gnorm2 = gx * gx + gy * gy + self.normal_damping
        delta = eta_perp - eta_par
        txx = eta_par + delta * (gx * gx / gnorm2)
        tyy = eta_par + delta * (gy * gy / gnorm2)
        txy = delta * (gx * gy / gnorm2)

        return torch.stack((txx, tyy, txy), dim=1), gx.square()+gy.square()

    def tensor_dispersion(self, theta, *, k_points=None, backend="auto", fields=False,
                          kinetic_window=None, theta_high=None):
        """Solve on folded default points or an explicit reduced-coordinate array."""
        import torch
        if kinetic_window is not None:
            return self._windowed_dispersion(theta, theta_high, k_points, backend, fields, kinetic_window)
        if theta_high is not None:
            raise ValueError("Two-scale dispersion requires a kinetic window")
        b = self._tensors(theta.device, theta.dtype)
        row_idx, col_idx = b["row_idx"], b["col_idx"]
        coeff = torch.fft.fft2(theta, norm="forward")[:, :, row_idx, col_idx]
        cxx, cyy, cxy = (part[:, None] for part in coeff.unbind(1))
        if k_points is None and not fields:
            pxx, pyy, pxy = b["pxx"], b["pyy"], b["pxy"]
        else:
            k = torch.as_tensor(self.k_tr_np if k_points is None else k_points,
                                dtype=theta.dtype, device=theta.device)
            if k.ndim != 2 or k.shape[1] != 2:
                raise ValueError("Expected shared k points of shape (K,2)")
            g = torch.as_tensor(self.g_basis_np, dtype=k.dtype, device=k.device)
            qx, qy = (k[:,None] + g).unbind(-1)
            pxx = qx[:,:,None]*qx[:,None,:]
            pyy = qy[:,:,None]*qy[:,None,:]
            pxy = qx[:,:,None]*qy[:,None,:] + qy[:,:,None]*qx[:,None,:]
        mat = cxx*pxx + cyy*pyy + cxy*pxy
        if not fields:
            return self._frequencies(mat,backend)
        values, vectors = torch.linalg.eigh(mat)
        w = self._physical_frequencies(mat, values)
        v = vectors[..., :self.num_bands]
        dx = qx[:,:,None]+qx[:,None,:]
        dy = qy[:,:,None]+qy[:,None,:]
        derivatives = (cxx*dx+cxy*dy, cyy*dy+cxy*dx)
        slopes = torch.stack([(v.conj()*(d@v)).sum(-2).real for d in derivatives], dim=-1)
        separation = values.clamp_min(0).sqrt().diff(dim=-1)
        margin = torch.nn.functional.pad(separation,(1,1),value=float("inf"))
        simple = torch.minimum(margin[..., :-1],margin[..., 1:])[..., :self.num_bands] > 1e-4
        velocity = slopes/(2*w.clamp_min(1e-12)[...,None])
        velocity = velocity.masked_fill(~(simple & (w>1e-8))[...,None],float("nan"))
        return w, velocity, v

    def _windowed_dispersion(self, theta, theta_high, k_points, backend, fields, window):
        import torch
        from .kinetic_window import kinetic_weights, validate_enclosure

        if fields and not torch.is_grad_enabled():
            with torch.enable_grad():
                return self._windowed_dispersion(
                    theta, theta_high, k_points, backend, fields, window
                )
        r0, rcut, penalty = window
        if penalty <= 0:
            raise ValueError("Expected positive penalty")
        g = torch.as_tensor(self.g_basis_np, dtype=theta.dtype, device=theta.device)
        if rcut not in self._validated_windows:
            validate_enclosure(g, rcut)
            self._validated_windows.add(rcut)
        k = torch.as_tensor(self.k_tr_np if k_points is None else k_points,
                            dtype=theta.dtype, device=theta.device)
        if k.ndim != 2 or k.shape[1] != 2:
            raise ValueError("Expected shared k points of shape (K,2)")
        if fields and not k.requires_grad:
            k = k.detach().requires_grad_()
        q, w, alpha, beta = kinetic_weights(k, g, r0, rcut)
        indices = self._tensors(theta.device, theta.dtype)

        def assemble(tensor, factor):
            coeff = torch.fft.fft2(tensor, norm="forward")[:, :, indices["row_idx"], indices["col_idx"]]
            xx, yy, xy = (part[:, None] for part in coeff.unbind(1))
            qx, qy = (q * factor[..., None]).unbind(-1)
            return (xx * qx[..., :, None] * qx[..., None, :]
                    + yy * qy[..., :, None] * qy[..., None, :]
                    + xy * (qx[..., :, None] * qy[..., None, :]
                            + qy[..., :, None] * qx[..., None, :]))

        mat = assemble(theta, w if theta_high is None else alpha)
        if theta_high is not None:
            mat = mat + assemble(theta_high, beta)
        mat = mat + torch.diag_embed(penalty * (1 - w.square()))[None]
        if not fields:
            return self._frequencies(mat, backend)
        values, vectors = torch.linalg.eigh(mat)
        freq = self._physical_frequencies(mat, values)
        velocities = []
        for batch in range(theta.shape[0]):
            bands = []
            for band in range(self.num_bands):
                bands.append(torch.autograd.grad(freq[batch, :, band].sum(), k, retain_graph=True,
                                                 create_graph=True)[0])
            velocities.append(torch.stack(bands, dim=-2))
        velocity = torch.stack(velocities)
        frequencies = values.clamp_min(0).sqrt()
        separation = frequencies.diff(dim=-1) / torch.maximum(
            frequencies[..., 1:].abs(), frequencies[..., :-1].abs()
        ).clamp_min(torch.finfo(frequencies.dtype).tiny)
        margin = torch.nn.functional.pad(separation, (1, 1), value=float("inf"))
        simple = torch.minimum(margin[..., :-1], margin[..., 1:])[..., :self.num_bands] > 1e-4
        velocity = velocity.masked_fill(~(simple & (freq > 1e-8))[..., None], float("nan"))
        return freq, velocity, vectors[..., :self.num_bands]

    def _frequencies(self, mat, backend):
        import torch
        if backend == "auto":
            eig2 = _degeneracy_safe_eigvalsh(mat)
        elif backend == "native":
            eig2 = torch.linalg.eigvalsh(mat)
        elif backend == "cpu":
            eig2 = torch.linalg.eigvalsh(mat.cpu()).to(mat.device)
        elif backend == "chunked":
            import os
            library = os.environ.get("PHC2D_BATCHED_CUSOLVER") if mat.is_cuda else None
            blocks = mat.split(8, dim=1)
            if library:
                eig2 = torch.cat([_degeneracy_safe_eigvalsh(b, library) for b in blocks], dim=1)
            else:
                eig2 = torch.cat([torch.linalg.eigvalsh(b) for b in blocks], dim=1)
        else:
            raise ValueError(f"Unknown Hermitian solver backend {backend!r}")
        return self._physical_frequencies(mat, eig2)

    def _physical_frequencies(self, mat, eig2):
        """At Gamma the constant basis vector is an exact null mode, also in FP32."""
        import torch
        w = eig2[..., : self.num_bands].clamp_min(torch.finfo(eig2.dtype).tiny).sqrt()
        zero_mode = (mat.diagonal(dim1=-2, dim2=-1).real == 0).any(dim=-1)
        return torch.cat((w[..., :1].masked_fill(zero_mode[..., None], 0), w[..., 1:]), dim=-1)

    def features_from_dispersion_torch(self, freqs: Any, *, lower_band: int) -> dict[str, Any]:
        """Extract named smooth D4-invariant multi-valley features for band pair ``(lower_band, lower_band+1)``."""
        import torch

        lb = int(lower_band)
        if lb < 1 or lb + 1 > freqs.shape[-1]:
            raise ValueError(f"lower_band={lb} requires at least {lb + 1} solved bands, got {freqs.shape[-1]}")
        b = self._tensors(freqs.device, freqs.dtype)
        fl = freqs[:, :, lb - 1]
        fu = freqs[:, :, lb]
        log_w = b["log_w"]
        out: dict[str, Any] = {}

        for idx, tau in enumerate(self.envelope_temperatures):
            lo_t = tau * torch.logsumexp(fl / tau + log_w, dim=1)
            hi_t = -tau * torch.logsumexp(-fu / tau + log_w, dim=1)
            out[f"mv_lo_t{idx}"] = lo_t
            out[f"mv_hi_t{idx}"] = hi_t
            out[f"mv_w_t{idx}"] = hi_t - lo_t

        tau_s = self.star_temperature
        for sid, label in enumerate(self.star_labels):
            s_idx = b["star_indices"][sid]
            fls = fl.index_select(1, s_idx)
            fus = fu.index_select(1, s_idx)
            n_s = float(len(s_idx))
            log_n = math.log(n_s)
            out[f"mv_{label}_lo_max"] = tau_s * (torch.logsumexp(fls / tau_s, dim=1) - log_n)
            out[f"mv_{label}_hi_min"] = -tau_s * (torch.logsumexp(-fus / tau_s, dim=1) - log_n)
            if len(s_idx) > 1:
                out[f"mv_{label}_lo_mean"] = fls.mean(dim=1)
                out[f"mv_{label}_hi_mean"] = fus.mean(dim=1)

        vgap = fu - fl
        tau_v = self.vgap_temperature
        log_k = math.log(float(vgap.shape[1]))
        out["mv_vgap_min"] = -tau_v * (torch.logsumexp(-vgap / tau_v, dim=1) - log_k)
        out["mv_vgap_mean"] = (vgap * torch.exp(log_w)).sum(dim=1)
        return out

    def extract_features_torch(self, fraction: Any, *, lower_band: int) -> dict[str, Any]:
        """End-to-end differentiable multi-valley feature dictionary in PyTorch."""
        freqs = self.dispersion_torch(fraction)
        return self.features_from_dispersion_torch(freqs, lower_band=lower_band)

    def extract_features_numpy(
        self,
        masks: np.ndarray,
        *,
        lower_band: int,
        batch_size: int = 64,
        device: str = "cpu",
    ) -> dict[str, np.ndarray]:
        """Batch NumPy wrapper matching :meth:`extract_features_torch`."""
        import torch

        arr = np.asarray(masks, dtype=np.float64)
        squeeze = arr.ndim == 2
        if squeeze:
            arr = arr[None, :, :]
        if arr.ndim != 3:
            raise ValueError(f"expected (H, W) or (N, H, W), got {arr.shape}")
        chunks: dict[str, list[np.ndarray]] = {name: [] for name in self.feature_names}
        dev = torch.device(device)
        # Consumer GeForce GPUs (RTX 4090/5090) throttle FP64 eigh by 64x; use FP32 on CUDA and FP64 on CPU.
        work_dtype = torch.float32 if dev.type == "cuda" else torch.float64
        with torch.no_grad():
            for start in range(0, len(arr), max(1, int(batch_size))):
                t_in = torch.as_tensor(arr[start : start + int(batch_size)], dtype=work_dtype, device=dev)
                f_dict = self.extract_features_torch(t_in, lower_band=lower_band)
                for name in self.feature_names:
                    chunks[name].append(f_dict[name].detach().cpu().numpy().astype(np.float64))
        merged = {name: np.concatenate(vals, axis=0) for name, vals in chunks.items()}
        if squeeze:
            return {name: np.asarray(val[0], dtype=np.float64) for name, val in merged.items()}
        return merged


def evaluate_robust_multivalley_envelope_torch(
    operator: AnisotropicBlochOperator,
    erode_fraction: Any,
    dilate_fraction: Any | None = None,
    *,
    lower_band: int,
    temperature: float = 0.004,
    target_frequency: float | None = None,
    backend: str = "auto",
) -> dict[str, Any]:
    """Evaluate degeneracy-safe smooth common band-gap envelope from (erode, dilate) endpoints.

    Exploits nested TE monotonicity ``G_common = U_dilate - L_erode`` so only two
    operator calls per step are needed to bound all three manufacturing states.
    When ``dilate_fraction is None`` or ``dilate_fraction is erode_fraction`` (single-scenario
    nominal control ``AB-1-Nom``), only one eigensolve is executed (``scenarios_evaluated = 1``).
    """
    import torch

    lb = int(lower_band)
    tau = float(temperature)
    if tau <= 0.0 or not math.isfinite(tau):
        raise ValueError("temperature must be finite and strictly positive")
    if lb < 1 or lb + 1 > operator.num_bands:
        raise ValueError(f"lower_band={lb} exceeds operator.num_bands={operator.num_bands}")

    single_scenario = dilate_fraction is None or (dilate_fraction is erode_fraction)
    freqs_erode = operator.dispersion_torch(erode_fraction, backend=backend)
    freqs_dilate = freqs_erode if single_scenario else operator.dispersion_torch(dilate_fraction, backend=backend)
    bundle = operator._tensors(freqs_erode.device, freqs_erode.dtype)
    log_w = bundle["log_w"]

    fl_erode = freqs_erode[:, :, lb - 1]
    fu_erode = freqs_erode[:, :, lb]
    fu_dilate = freqs_dilate[:, :, lb]

    smooth_l_erode = tau * torch.logsumexp(fl_erode / tau + log_w, dim=1)
    smooth_u_erode = -tau * torch.logsumexp(-fu_erode / tau + log_w, dim=1)
    smooth_u_dilate = smooth_u_erode if single_scenario else -tau * torch.logsumexp(-fu_dilate / tau + log_w, dim=1)
    smooth_width = smooth_u_dilate - smooth_l_erode
    denom = (smooth_u_dilate + smooth_l_erode).clamp_min(1e-6)
    smooth_rel_gap = 2.0 * smooth_width / denom
    smooth_center = 0.5 * (smooth_u_dilate + smooth_l_erode)

    hard_l_erode = fl_erode.amax(dim=1)
    hard_u_erode = fu_erode.amin(dim=1)
    hard_u_dilate = hard_u_erode if single_scenario else fu_dilate.amin(dim=1)
    hard_width = hard_u_dilate - hard_l_erode

    out: dict[str, Any] = {
        "scenarios_evaluated": 1 if single_scenario else 2,
        "smooth_lower_erode": smooth_l_erode,
        "smooth_upper_erode": smooth_u_erode,
        "smooth_upper_dilate": smooth_u_dilate,
        "smooth_common_width": smooth_width,
        "smooth_common_rel_gap": smooth_rel_gap,
        "smooth_common_center": smooth_center,
        "hard_lower_erode": hard_l_erode,
        "hard_upper_erode": hard_u_erode,
        "hard_upper_dilate": hard_u_dilate,
        "hard_common_width": hard_width,
    }
    if target_frequency is not None:
        tf = float(target_frequency)
        margins = torch.stack((tf - smooth_l_erode, smooth_u_dilate - tf), dim=1)
        out["smooth_target_margin"] = -tau * torch.logsumexp(-margins / tau, dim=1)
    return out


def compute_johnson_interface_sensitivity_torch(
    operator: AnisotropicBlochOperator,
    fraction: Any,
    *,
    band_one_based: int,
    k_points: Any | None = None,
) -> dict[str, Any]:
    """Reconstruct continuous ``(|E_par|^2, |D_perp|^2)`` and Johnson (2002) boundary shift kernel.

    For 2D TE (out-of-plane ``H_z``), ``D = (1 / (i * omega)) * (d_y H_z, -d_x H_z)``.
    Across an interface with unit normal ``n = grad(u) / |grad(u)|`` pointing into high-eps:
    - Tangential electric field ``E_par`` aligns with ``D_par = t . D ~ n . grad(H_z)``;
    - Normal displacement ``D_perp = n . D ~ -t . grad(H_z)``.
    Outward high-dielectric shift ``delta_h > 0`` always lowers frequency:
    ``d(omega)/d(h) = -(omega/2) * [(eps_hi - eps_lo)|E_par|^2 + (1/eps_lo - 1/eps_hi)|D_perp|^2] / norm``.
    """
    import torch

    b_idx = int(band_one_based) - 1
    if b_idx < 0 or b_idx >= operator.num_bands:
        raise ValueError(f"band_one_based={band_one_based} out of range 1..{operator.num_bands}")
    grid = fraction[:, 0] if (fraction.ndim == 4 and fraction.shape[1] == 1) else fraction
    work_dtype = torch.float64 if grid.dtype == torch.float64 else torch.float32
    u = grid.to(dtype=work_dtype)
    theta, _ = operator.interface_tensor(u)
    freqs, _, evecs = operator.tensor_dispersion(theta, k_points=k_points, fields=True)

    h, w = operator.shape
    bundle = operator._tensors(u.device, work_dtype)
    gauss_fft = bundle["gauss_fft"]
    u_smooth = torch.fft.ifft2(torch.fft.fft2(u) * gauss_fft).real.clamp(0.0, 1.0)
    gx = 0.5 * (torch.roll(u_smooth, -1, dims=-1) - torch.roll(u_smooth, 1, dims=-1))
    gy = 0.5 * (torch.roll(u_smooth, -1, dims=-2) - torch.roll(u_smooth, 1, dims=-2))
    gnorm = torch.sqrt(gx * gx + gy * gy + operator.normal_damping)
    nx, ny = gx / gnorm, gy / gnorm

    k_arr = torch.as_tensor(
        operator.k_tr_np if k_points is None else k_points, dtype=work_dtype, device=u.device
    )
    g_arr = torch.as_tensor(operator.g_basis_np, dtype=torch.long, device=u.device)
    g_f = g_arr.to(dtype=work_dtype)
    qx = k_arr[:, None, 0] + g_f[None, :, 0]  # (K, M)
    qy = k_arr[:, None, 1] + g_f[None, :, 1]  # (K, M)

    vec = evecs[:, :, :, b_idx]  # (B, K, M)
    omega = freqs[:, :, b_idx].clamp_min(1e-6)  # (B, K)

    # Scatter plane-wave coefficients onto (H, W) FFT grid to reconstruct periodic Bloch envelope.
    batch_n, k_n, _ = vec.shape
    c_qx = vec * qx[None, :, :].to(vec.dtype)
    c_qy = vec * qy[None, :, :].to(vec.dtype)
    fft_qx = torch.zeros((batch_n, k_n, h, w), dtype=vec.dtype, device=u.device)
    fft_qy = torch.zeros((batch_n, k_n, h, w), dtype=vec.dtype, device=u.device)
    row_g = g_arr[:, 1] % h
    col_g = g_arr[:, 0] % w
    fft_qx[:, :, row_g, col_g] = c_qx
    fft_qy[:, :, row_g, col_g] = c_qy

    # Spatial derivatives of H_z (up to common Bloch phase e^{i 2pi k.r} which cancels in |.|^2):
    dh_dx = torch.fft.ifft2(fft_qx, norm="backward")
    dh_dy = torch.fft.ifft2(fft_qy, norm="backward")
    # D = (d_y H_z, -d_x H_z) / omega
    dx_field = dh_dy / omega[:, :, None, None]
    dy_field = -dh_dx / omega[:, :, None, None]

    eps_lo, eps_hi = operator.epsilon
    eps_smooth = eps_lo + (eps_hi - eps_lo) * u_smooth
    nx_b, ny_b = nx[:, None, :, :], ny[:, None, :, :]
    tx_b, ty_b = -ny_b, nx_b

    d_perp = nx_b * dx_field + ny_b * dy_field
    d_par = tx_b * dx_field + ty_b * dy_field
    e_par = d_par / eps_smooth[:, None, :, :]

    e_par_sq = e_par.abs().square()
    d_perp_sq = d_perp.abs().square()
    inv_eps_par = (1.0 / eps_lo) * (1.0 - u_smooth) + (1.0 / eps_hi) * u_smooth
    total_energy = (
        eps_smooth[:, None, :, :] * e_par_sq + inv_eps_par[:, None, :, :] * d_perp_sq
    ).mean(dim=(-2, -1)).clamp_min(1e-12)

    delta_eps = eps_hi - eps_lo
    delta_inv_eps = (1.0 / eps_lo) - (1.0 / eps_hi)
    perturbation_numerator = delta_eps * e_par_sq + delta_inv_eps * d_perp_sq
    d_omega_d_h = -0.5 * omega[:, :, None, None] * perturbation_numerator / total_energy[:, :, None, None]

    return {
        "frequencies": omega,
        "e_par_sq": e_par_sq,
        "d_perp_sq": d_perp_sq,
        "d_omega_d_h": d_omega_d_h,
    }


__all__ = [
    "AnisotropicBlochOperator",
    "DEFAULT_ENVELOPE_TEMPERATURES",
    "compute_johnson_interface_sensitivity_torch",
    "evaluate_robust_multivalley_envelope_torch",
    "fold_time_reversal_kpoints",
    "make_circular_g_basis",
    "resolve_multivalley_feature_names",
]
