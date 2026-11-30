"""Contracts for the shared sampled-bandgap operator and its dependency boundary.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

import ast
from importlib.util import resolve_name
from pathlib import Path

import numpy as np
import pytest

from phc2d import physics
from phc2d.forward import full_cell_metrics
from phc2d.physics.bandgaps import AdjacentBandGap, enumerate_adjacent_gaps


def test_forward_compatibility_and_sampled_edges():
    assert physics.AdjacentBandGap is full_cell_metrics.AdjacentBandGap is AdjacentBandGap
    assert physics.enumerate_adjacent_gaps is full_cell_metrics.enumerate_adjacent_gaps
    assert physics.enumerate_adjacent_gaps is enumerate_adjacent_gaps
    bands = np.array([[1, 4, 10], [3, 5, 9], [3, 4, 8]])
    # A tied extremum retains its first sampled k index.
    assert enumerate_adjacent_gaps(bands) == (
        AdjacentBandGap(1, 2, 1, 0, 3, 4, 3.5, 1, "complete_gap"),
        AdjacentBandGap(2, 3, 1, 2, 5, 8, 6.5, 3, "complete_gap"),
    )


@pytest.mark.parametrize("high,width", [(3.0, 0.0), (2.5, -0.5)])
def test_selected_pair_preserves_zero_and_negative_widths(high, width):
    bands = np.array([[0, 2, high], [1, 3, 4]])
    (gap,) = enumerate_adjacent_gaps(
        bands, lower_band_min_one_based=2, lower_band_max_one_based=2
    )
    assert gap.status == "pseudo_gap"
    assert gap.lower_band_one_based == 2
    assert gap.signed_width == width


def test_physics_modules_do_not_import_forward():
    src = Path(__file__).resolve().parents[1] / "src"
    forbidden = "phc2d.forward"
    for path in (src / "phc2d/physics").rglob("*.py"):
        package = ".".join(path.parent.relative_to(src).parts)
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                targets = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                base = resolve_name("." * node.level + (node.module or ""), package)
                targets = [base, *(f"{base}.{alias.name}" for alias in node.names)]
            else:
                continue
            for target in targets:
                assert target != forbidden and not target.startswith(forbidden + "."), (
                    f"{path.relative_to(src)}:{node.lineno} imports {target}"
                )
