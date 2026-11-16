"""Validation for configurable generative inverse target manifests.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from phc2d.data.target_specs import InverseTargetSpec


@dataclass(frozen=True)
class TargetManifest:
    """Immutable manifest containing shared physics and inverse targets."""

    schema_version: str
    experiment_id: str
    status: str
    physics: dict[str, Any]
    targets: tuple[InverseTargetSpec, ...]
    selection: dict[str, Any]

    @classmethod
    def from_mapping(cls, value: Mapping[str, Any]) -> "TargetManifest":
        targets_raw = value.get("targets")
        if not isinstance(targets_raw, list) or not targets_raw:
            raise ValueError("target manifest requires a non-empty targets list")
        physics = dict(value.get("physics") or {})
        if physics.get("lattice") != "square":
            raise ValueError("INV-GEN-001 target manifests require square lattice")
        if not bool(physics.get("require_complete_bz")):
            raise ValueError("target manifest must require complete BZ evaluation")
        return cls(
            schema_version=str(value.get("schema_version", "")),
            experiment_id=str(value["experiment_id"]),
            status=str(value.get("status", "draft")),
            physics=physics,
            targets=tuple(InverseTargetSpec.from_mapping(item) for item in targets_raw),
            selection=dict(value.get("selection") or {}),
        )

    @classmethod
    def from_path(cls, path: str | Path) -> "TargetManifest":
        """Load and validate a JSON target manifest."""

        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(payload, Mapping):
            raise ValueError("target manifest root must be an object")
        return cls.from_mapping(payload)


__all__ = ["TargetManifest"]
