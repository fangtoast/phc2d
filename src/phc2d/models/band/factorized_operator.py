"""Factorized and lane-conditioned operators for Full-Wh upgrades.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from typing import Any

from phc2d.models.band.tucker_spectral import make_tucker_spectral_conv2d
from phc2d.models.torch_support import (
    drop_path_rates,
    image_contract,
    make_band_head,
    make_drop_path,
    normalize_head_kind,
    require_torch,
    shape_tuple,
    target_contract,
)


def _build_factorized_band_operator(
    *,
    model_name: str,
    input_shape: Any,
    output_shape: Any,
    width: int,
    depth: int,
    modes: Any,
    factorization_rank: float,
    norm_groups: int,
    channel_expansion: int,
    local_kernel: int,
    drop_path: float,
    head_kind: str,
    k_points: Any | None,
    head_hidden_dim: int,
    band_embedding_dim: int,
    fourier_frequencies: Any,
    dropout: float,
    lane_conditioned: bool,
    num_lanes: int,
    lane_embedding_dim: int,
    enabled_branches: Any,
    local_operator_kind: str,
    branch_fusion: str,
    dense_head_hidden_dim: int | None = None,
    fusion_factory: Any | None = None,
    spectral_basis_rank: int | None = None,
    spectral_basis_mode: str = "fixed",
    region_readout: str | None = None,
    region_grid: Any = (4, 4),
    region_heads: int = 4,
) -> Any:
    """Compose the native operator with an optional reusable branch fusion.

    The legacy nested classes and parameter names remain unchanged for checkpoint
    compatibility. Fusion ownership is injected instead of extending that runner.
    """
    torch, nn, functional = require_torch(model_name, need_functional=True)
    in_shape, in_channels = image_contract(input_shape, model_name=model_name)
    out_shape, _, _ = target_contract(output_shape)
    model_width = int(width)
    n_blocks = int(depth)
    mode_shape = shape_tuple(modes, name="modes")
    if len(mode_shape) != 2:
        raise ValueError("modes must contain two values")
    modes_y, modes_x = mode_shape
    rank_fraction = float(factorization_rank)
    groups = int(norm_groups)
    expansion_value = int(channel_expansion)
    kernel = int(local_kernel)
    lane_count = int(num_lanes)
    lane_dim = int(lane_embedding_dim)
    branch_order = ("spectral", "local", "channel")
    active_branches = tuple(str(value) for value in enabled_branches)
    local_kind = str(local_operator_kind).strip().lower()
    fusion_kind = str(branch_fusion).strip().lower()
    if not active_branches or len(set(active_branches)) != len(active_branches):
        raise ValueError("enabled_branches must contain unique branch names")
    if any(value not in branch_order for value in active_branches):
        raise ValueError(f"enabled_branches must be a subset of {branch_order}")
    if local_kind not in {"dense", "convnext"}:
        raise ValueError("local_operator_kind must be 'dense' or 'convnext'")
    if fusion_kind not in {"learned_sigmoid", "fixed_mean"}:
        raise ValueError("branch_fusion must be 'learned_sigmoid' or 'fixed_mean'")
    if min(model_width, n_blocks, groups, expansion_value, kernel) <= 0:
        raise ValueError("operator dimensions must be positive")
    if model_width % groups:
        raise ValueError("width must be divisible by norm_groups")
    if kernel % 2 == 0:
        raise ValueError("local_kernel must be odd")
    if not 0.0 < rank_fraction <= 1.0:
        raise ValueError("factorization_rank must be in (0, 1]")
    if lane_conditioned and min(lane_count, lane_dim) <= 0:
        raise ValueError("lane dimensions must be positive")
    DropPath = make_drop_path(nn, torch)

    def make_local_branch() -> Any:
        padding = kernel // 2
        if local_kind == "dense":
            return nn.Conv2d(
                model_width,
                model_width,
                kernel_size=kernel,
                padding=padding,
                padding_mode="circular",
            )
        return nn.Sequential(
            nn.Conv2d(
                model_width,
                model_width,
                kernel_size=kernel,
                padding=padding,
                padding_mode="circular",
                groups=model_width,
            ),
            nn.Conv2d(model_width, model_width * expansion_value, kernel_size=1),
            nn.GELU(),
            nn.Conv2d(model_width * expansion_value, model_width, kernel_size=1),
        )

    TuckerSpectralConv2d = make_tucker_spectral_conv2d(
        torch, nn, model_width=model_width, modes_y=modes_y, modes_x=modes_x, rank_fraction=rank_fraction,
    )

    class FactorizedOperatorBlock(nn.Module):
        def __init__(self, probability: float) -> None:
            super().__init__()
            self.norm = nn.GroupNorm(groups, model_width)
            self.film = nn.Linear(lane_dim, 2 * model_width) if lane_conditioned else None
            self.active_branches = active_branches
            self.runtime_disabled_branches: set[str] = set()
            self.branch_intervention: str | None = None
            self.spectral = TuckerSpectralConv2d() if "spectral" in active_branches else None
            self.local = make_local_branch() if "local" in active_branches else None
            self.channel = nn.Sequential(
                nn.Conv2d(model_width, model_width * expansion_value, kernel_size=1),
                nn.GELU(),
                nn.Conv2d(model_width * expansion_value, model_width, kernel_size=1),
            ) if "channel" in active_branches else None
            self.gates = (
                nn.Parameter(torch.zeros(len(active_branches)))
                if fusion_kind == "learned_sigmoid"
                else None
            )
            self.drop_path = DropPath(probability)
            self.fusion = None if fusion_factory is None else fusion_factory(nn, torch, model_width)

        def forward(self, x: Any, lane_features: Any | None) -> Any:
            normalized = self.norm(x)
            if self.film is not None:
                if lane_features is None:
                    raise ValueError("lane-conditioned operator block requires lane features")
                gamma, beta = self.film(lane_features).chunk(2, dim=-1)
                normalized = normalized * (1.0 + gamma[:, :, None, None]) + beta[:, :, None, None]
            disabled_branches = set(self.runtime_disabled_branches)
            fixed_denominator: int | None = None
            if self.branch_intervention is not None:
                intervention = self.branch_intervention
                if intervention == "full":
                    disabled_branches = set()
                    fixed_denominator = 2
                elif intervention in {"g_off_raw", "g_off_renorm"}:
                    disabled_branches = {"spectral"}
                    fixed_denominator = 2 if intervention.endswith("raw") else 1
                elif intervention in {"l_off_raw", "l_off_renorm"}:
                    disabled_branches = {"local"}
                    fixed_denominator = 2 if intervention.endswith("raw") else 1
                else:  # pragma: no cover - guarded by the public setter
                    raise RuntimeError(f"unsupported branch intervention: {intervention}")
            branches = []
            weights = []
            for gate_index, branch_name in enumerate(self.active_branches):
                if branch_name in disabled_branches:
                    continue
                branch_module = getattr(self, branch_name)
                branches.append(branch_module(normalized))
                if self.gates is not None:
                    weights.append(torch.sigmoid(self.gates[gate_index]))
            if self.fusion is not None and branches:
                names = [name for name in self.active_branches if name not in disabled_branches]
                update = self.fusion(branches, names)
            elif not branches:
                update = torch.zeros_like(x)
            else:
                if self.gates is None:
                    denominator = fixed_denominator or len(branches)
                    update = sum(branches) / denominator
                else:
                    weight_sum = torch.stack(weights).sum()
                    update = sum(
                        weight * branch
                        for weight, branch in zip(weights, branches, strict=True)
                    )
                    update = update / torch.clamp(weight_sum, min=1.0e-6)
            return functional.gelu(x + self.drop_path(update))

    class FactorizedBandOperator(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.input_shape = in_shape
            self.output_shape = out_shape
            self.head_kind = normalize_head_kind(head_kind)
            self.lane_conditioned = bool(lane_conditioned)
            self.lift = nn.Conv2d(in_channels, model_width, kernel_size=1)
            self.lane_embedding = (
                nn.Embedding(lane_count, lane_dim) if self.lane_conditioned else None
            )
            self.blocks = nn.ModuleList(
                FactorizedOperatorBlock(rate)
                for rate in drop_path_rates(n_blocks, float(drop_path))
            )
            self.norm = nn.GroupNorm(groups, model_width)
            self.head = make_band_head(
                torch=torch,
                nn=nn,
                latent_dim=model_width,
                output_shape=out_shape,
                head_kind=self.head_kind,
                k_points=k_points,
                head_hidden_dim=int(head_hidden_dim),
                band_embedding_dim=int(band_embedding_dim),
                fourier_frequencies=fourier_frequencies,
                dropout=float(dropout),
                dense_hidden_dim=dense_head_hidden_dim,
            )
            if spectral_basis_rank is not None:
                if self.head_kind != "dense" or dense_head_hidden_dim is not None:
                    raise ValueError("spectral basis requires the linear dense head")
                from phc2d.models.spectral_basis_head import make_spectral_basis_head

                self.head = make_spectral_basis_head(
                    torch=torch, nn=nn, latent_dim=model_width, output_shape=out_shape,
                    rank=spectral_basis_rank, mode=spectral_basis_mode,
                )
            if region_readout is not None:
                if spectral_basis_rank is not None or dense_head_hidden_dim is not None:
                    raise ValueError("region readout cannot be combined with another head")
                from phc2d.models.band.region_readout import make_region_readout

                self.head = make_region_readout(
                    torch=torch, nn=nn, functional=functional, latent_dim=model_width,
                    output_shape=out_shape, k_points=k_points, grid=region_grid,
                    mode=region_readout, hidden_dim=int(head_hidden_dim),
                    band_embedding_dim=int(band_embedding_dim),
                    frequencies=fourier_frequencies, heads=int(region_heads),
                )

        def set_component_mask(self, disabled_branches: Any = ()) -> None:
            """Apply a frozen diagnostic branch mask without changing parameters."""

            disabled = {str(value) for value in disabled_branches}
            if any(value not in branch_order for value in disabled):
                raise ValueError(f"disabled branches must be a subset of {branch_order}")
            for block in self.blocks:
                block.branch_intervention = None
                block.runtime_disabled_branches = disabled.intersection(block.active_branches)

        def set_branch_intervention(self, mode: str = "full") -> None:
            """Apply a frozen Global/Local intervention without changing parameters."""

            normalized = str(mode).strip().lower()
            allowed = {
                "full",
                "g_off_raw",
                "l_off_raw",
                "g_off_renorm",
                "l_off_renorm",
            }
            if normalized not in allowed:
                raise ValueError(f"branch intervention must be one of {sorted(allowed)}")
            if active_branches != ("spectral", "local") or fusion_kind != "fixed_mean":
                raise ValueError(
                    "branch intervention requires fixed-mean spectral/local branches"
                )
            for block in self.blocks:
                block.runtime_disabled_branches = set()
                block.branch_intervention = normalized

        def _lane_features(self, lane_id: Any | None, *, batch: int, device: Any) -> Any | None:
            if not self.lane_conditioned:
                if lane_id is not None:
                    raise ValueError(f"{model_name} does not accept lane_id")
                return None
            if lane_id is None:
                raise ValueError("dual_lane_band_operator_v1 requires lane_id")
            lane = torch.as_tensor(lane_id, dtype=torch.long, device=device).reshape(-1)
            if int(lane.numel()) != batch:
                raise ValueError(f"lane_id must contain {batch} values")
            if bool(torch.any((lane < 0) | (lane >= lane_count)).item()):
                raise ValueError(f"lane_id values must be in [0, {lane_count - 1}]")
            return self.lane_embedding(lane)

        def encode_structure(
            self,
            x: Any,
            *,
            lane_id: Any | None = None,
        ) -> Any:
            """Encode each structure once for one or more wavevector queries."""
            if x.ndim == 3:
                x = x.unsqueeze(1)
            if x.ndim != 4 or int(x.shape[1]) != in_channels:
                raise ValueError(f"expected image input with {in_channels} channels")
            lane_features = self._lane_features(
                lane_id,
                batch=int(x.shape[0]),
                device=x.device,
            )
            features = self.lift(x)
            for block in self.blocks:
                features = block(features, lane_features)
            normalized = functional.gelu(self.norm(features))
            return normalized if region_readout is not None else normalized.mean(dim=(-2, -1))

        def forward(
            self,
            x: Any,
            *,
            k_points: Any | None = None,
            lane_id: Any | None = None,
        ) -> Any:
            latent = self.encode_structure(x, lane_id=lane_id)
            return self.head(latent, k_points)

    FactorizedBandOperator.__phc2d_architecture_module__ = "phc2d.models.full_cell_upgrades"
    model = FactorizedBandOperator()
    if region_readout == "spectral_attention":
        model.__phc2d_architecture_variant__ = "spectral_attention_v1"
    return model


def build_factorized_band_operator(**kwargs: Any) -> Any:
    """Public composition seam; retain legacy nested class identities and schemas."""
    return _build_factorized_band_operator(**kwargs)


def build_tfno2d_band_v3(
    *,
    input_shape: Any,
    output_shape: Any,
    width: int = 64,
    depth: int = 6,
    modes: Any = (12, 12),
    factorization_rank: float = 0.75,
    norm_groups: int = 8,
    channel_expansion: int = 2,
    local_kernel: int = 3,
    drop_path: float = 0.1,
    head_kind: str = "dense",
    k_points: Any | None = None,
    head_hidden_dim: int = 256,
    band_embedding_dim: int = 32,
    fourier_frequencies: Any = (1, 2, 4, 8),
    dropout: float = 0.05,
    enabled_branches: Any = ("spectral", "local", "channel"),
    local_operator_kind: str = "dense",
    branch_fusion: str = "learned_sigmoid",
) -> Any:
    """Build the Tucker-factorized two-sided FNO-style Full-Wh upgrade."""

    return _build_factorized_band_operator(
        model_name="tfno2d_band_v3",
        input_shape=input_shape,
        output_shape=output_shape,
        width=width,
        depth=depth,
        modes=modes,
        factorization_rank=factorization_rank,
        norm_groups=norm_groups,
        channel_expansion=channel_expansion,
        local_kernel=local_kernel,
        drop_path=drop_path,
        head_kind=head_kind,
        k_points=k_points,
        head_hidden_dim=head_hidden_dim,
        band_embedding_dim=band_embedding_dim,
        fourier_frequencies=fourier_frequencies,
        dropout=dropout,
        lane_conditioned=False,
        num_lanes=2,
        lane_embedding_dim=16,
        enabled_branches=enabled_branches,
        local_operator_kind=local_operator_kind,
        branch_fusion=branch_fusion,
    )


def build_dual_lane_band_operator_v1(
    *,
    input_shape: Any,
    output_shape: Any,
    width: int = 64,
    depth: int = 6,
    modes: Any = (12, 12),
    factorization_rank: float = 0.75,
    norm_groups: int = 8,
    channel_expansion: int = 2,
    local_kernel: int = 3,
    drop_path: float = 0.1,
    num_lanes: int = 2,
    lane_embedding_dim: int = 16,
    head_kind: str = "dense",
    k_points: Any | None = None,
    head_hidden_dim: int = 256,
    band_embedding_dim: int = 32,
    fourier_frequencies: Any = (1, 2, 4, 8),
    dropout: float = 0.05,
    enabled_branches: Any = ("spectral", "local", "channel"),
    local_operator_kind: str = "dense",
    branch_fusion: str = "learned_sigmoid",
) -> Any:
    """Build the binary/graded FiLM-conditioned shared band operator."""

    return _build_factorized_band_operator(
        model_name="dual_lane_band_operator_v1",
        input_shape=input_shape,
        output_shape=output_shape,
        width=width,
        depth=depth,
        modes=modes,
        factorization_rank=factorization_rank,
        norm_groups=norm_groups,
        channel_expansion=channel_expansion,
        local_kernel=local_kernel,
        drop_path=drop_path,
        head_kind=head_kind,
        k_points=k_points,
        head_hidden_dim=head_hidden_dim,
        band_embedding_dim=band_embedding_dim,
        fourier_frequencies=fourier_frequencies,
        dropout=dropout,
        lane_conditioned=True,
        num_lanes=num_lanes,
        lane_embedding_dim=lane_embedding_dim,
        enabled_branches=enabled_branches,
        local_operator_kind=local_operator_kind,
        branch_fusion=branch_fusion,
    )


def build_global_local_band_operator_v1(
    *,
    input_shape: Any,
    output_shape: Any,
    width: int = 64,
    depth: int = 6,
    modes: Any = (12, 12),
    factorization_rank: float = 0.75,
    norm_groups: int = 8,
    channel_expansion: int = 4,
    local_kernel: int = 7,
    drop_path: float = 0.1,
    head_kind: str = "dense",
    k_points: Any | None = None,
    head_hidden_dim: int = 256,
    band_embedding_dim: int = 32,
    fourier_frequencies: Any = (1, 2, 4, 8),
    dropout: float = 0.05,
    enabled_branches: Any = ("spectral", "local"),
    dense_head_hidden_dim: int | None = None,
    spectral_basis_rank: int | None = None,
    spectral_basis_mode: str = "fixed",
    region_readout: str | None = None,
    region_grid: Any = (4, 4),
    region_heads: int = 4,
) -> Any:
    """Build the fixed-fusion spectral and periodic large-kernel bridge."""

    return _build_factorized_band_operator(
        model_name="global_local_band_operator_v1",
        input_shape=input_shape,
        output_shape=output_shape,
        width=width,
        depth=depth,
        modes=modes,
        factorization_rank=factorization_rank,
        norm_groups=norm_groups,
        channel_expansion=channel_expansion,
        local_kernel=local_kernel,
        drop_path=drop_path,
        head_kind=head_kind,
        k_points=k_points,
        head_hidden_dim=head_hidden_dim,
        band_embedding_dim=band_embedding_dim,
        fourier_frequencies=fourier_frequencies,
        dropout=dropout,
        lane_conditioned=False,
        num_lanes=2,
        lane_embedding_dim=16,
        enabled_branches=enabled_branches,
        local_operator_kind="convnext",
        branch_fusion="fixed_mean",
        dense_head_hidden_dim=dense_head_hidden_dim,
        spectral_basis_rank=spectral_basis_rank,
        spectral_basis_mode=spectral_basis_mode,
        region_readout=region_readout,
        region_grid=region_grid,
        region_heads=region_heads,
    )
