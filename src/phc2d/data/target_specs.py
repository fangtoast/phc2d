"""Task target names and lightweight target metadata.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from collections.abc import Mapping
from typing import Any, Literal

InputRepresentation = Literal[
    "rho_wedge",
    "rho_grid",
    "epsilon_grid",
    "image_binary",
    "image_epsilon",
    "param_vector",
    "multimodal",
    "field_conditioned",
]

OutputTarget = Literal[
    "Wh",
    "band_query",
    "gap_descriptors",
    "near_field_te",
    "near_field_tm",
    "near_field_te_tm",
    "scalar_fom",
    "multi_task",
]

InverseObjective = Literal[
    "maximize_complete_gap",
    "target_band_gap",
    "target_frequency_gap",
    "multi_target",
]


@dataclass(frozen=True)
class TargetSpec:
    """Metadata describing one supervised or evaluation target.

    Attributes:
        output_target: Kind of prediction, such as `Wh` for a band spectrum.
        shape: Tensor dimensions for one target, in the dataset's axis order.
        k_points: Number of sampled wave vectors, when the target includes a k axis.
        n_bands: Number of bands, when the target includes a band axis.
        polarization: Polarization label from the data or solver protocol.
        field_components: Ordered component labels for field targets.
        units: Physical unit or dimensionless frequency convention of the target.
        normalization: Metadata for the scaling or normalization used by the workflow.
    """

    output_target: OutputTarget
    shape: tuple[int, ...] | None = None
    k_points: int | None = None
    n_bands: int | None = None
    polarization: str | None = None
    field_components: tuple[str, ...] = ()
    units: str | None = None
    normalization: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class InverseTargetSpec:
    """Serializable target contract for generative inverse-design tasks."""

    target_id: str
    objective_type: InverseObjective
    band_indices: tuple[int, int]
    polarization: str = "TE"
    frequency_units: str = "a/lambda"
    target_frequency: float | None = None
    target_gap: float | None = None
    tolerance: float | None = None
    constraints: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.objective_type not in {
            "maximize_complete_gap",
            "target_band_gap",
            "target_frequency_gap",
            "multi_target",
        }:
            raise ValueError(f"unsupported inverse objective: {self.objective_type}")
        if not self.target_id.strip():
            raise ValueError("target_id must not be empty")
        if len(self.band_indices) != 2 or any(int(band) < 1 for band in self.band_indices):
            raise ValueError("band_indices must contain two positive one-based band indices")
        if self.band_indices[0] >= self.band_indices[1]:
            raise ValueError("band_indices must be strictly increasing")
        if self.objective_type == "target_frequency_gap" and self.target_frequency is None:
            raise ValueError("target_frequency_gap requires target_frequency")
        if self.objective_type == "target_band_gap" and self.target_gap is None:
            raise ValueError("target_band_gap requires target_gap")
        for name, value in (
            ("target_frequency", self.target_frequency),
            ("target_gap", self.target_gap),
            ("tolerance", self.tolerance),
        ):
            if value is not None and not float(value) >= 0.0:
                raise ValueError(f"{name} must be non-negative when provided")

    @classmethod
    def from_mapping(cls, value: Mapping[str, Any]) -> "InverseTargetSpec":
        """Build a target from a JSON/YAML-compatible mapping."""

        bands = value.get("band_indices")
        if not isinstance(bands, (list, tuple)):
            raise ValueError("band_indices must be a list or tuple")
        return cls(
            target_id=str(value["target_id"]),
            objective_type=str(value["objective_type"]),  # type: ignore[arg-type]
            band_indices=(int(bands[0]), int(bands[1])),
            polarization=str(value.get("polarization", "TE")),
            frequency_units=str(value.get("frequency_units", "a/lambda")),
            target_frequency=(
                None
                if value.get("target_frequency") is None
                else float(value["target_frequency"])
            ),
            target_gap=None if value.get("target_gap") is None else float(value["target_gap"]),
            tolerance=None if value.get("tolerance") is None else float(value["tolerance"]),
            constraints=dict(value.get("constraints") or {}),
        )

    def to_mapping(self) -> dict[str, Any]:
        """Return a stable JSON-compatible representation."""

        return {
            "target_id": self.target_id,
            "objective_type": self.objective_type,
            "band_indices": list(self.band_indices),
            "polarization": self.polarization,
            "frequency_units": self.frequency_units,
            "target_frequency": self.target_frequency,
            "target_gap": self.target_gap,
            "tolerance": self.tolerance,
            "constraints": dict(self.constraints),
        }


__all__ = [
    "InputRepresentation",
    "InverseObjective",
    "InverseTargetSpec",
    "OutputTarget",
    "TargetSpec",
]
