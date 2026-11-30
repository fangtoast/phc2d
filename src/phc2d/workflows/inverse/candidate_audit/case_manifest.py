"""Read one frozen candidate under its original geometry and solver contract."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

import numpy as np

from phc2d.data.full_cell_spec import FullCellStructureSpec
from phc2d.solvers.full_cell import FullCellMpbBandSolverConfig


@dataclass(frozen=True)
class AuditCase:
    record: Mapping[str, Any]
    structure: FullCellStructureSpec
    solver_config: FullCellMpbBandSolverConfig
    k_points: np.ndarray


def select_case(manifest: Mapping[str, Any], case_index: int) -> AuditCase:
    rows = manifest["rows"]
    if isinstance(case_index, bool) or not isinstance(case_index, int) or not 0 <= case_index < len(rows):
        raise ValueError("case index out of bounds")
    record = rows[case_index]
    structure = FullCellStructureSpec.from_mapping(record["structure"])
    if structure.parameter_hash != record["parameter_hash"]:
        raise ValueError("candidate parameter identity mismatch")
    return AuditCase(
        record=record,
        structure=structure,
        solver_config=FullCellMpbBandSolverConfig(**manifest["solver_config"]),
        k_points=np.asarray(manifest["k_points"], dtype=np.float64),
    )
