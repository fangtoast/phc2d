"""Tests for the registry-complete phc2d model architecture atlas.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from pathlib import Path

import pytest

from phc2d.models import list_models
from phc2d.plot import model_architecture_atlas


def test_model_architecture_atlas_covers_live_registry() -> None:
    coverage = model_architecture_atlas.registry_coverage()
    assert coverage["missing"] == []
    assert coverage["extra"] == []
    assert set(coverage["registered"]) == set(list_models())
    assert "global_local_band_operator_v1" in coverage["registered"]


def test_model_architecture_atlas_renders_eight_figures(monkeypatch, tmp_path: Path) -> None:
    labels = {}

    def fake_save(_figure, output_base: Path, formats):
        import matplotlib.pyplot as plt

        labels[output_base.name] = [text.get_text() for text in _figure.axes[0].texts]
        plt.close(_figure)
        paths = []
        for suffix in formats:
            path = output_base.with_suffix(f".{suffix}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("figure", encoding="utf-8")
            paths.append(path)
        return paths

    monkeypatch.setattr(model_architecture_atlas, "_save_figure", fake_save)
    result = model_architecture_atlas.build_model_architecture_atlas(
        output_dir=tmp_path,
        formats=("png", "svg"),
    )

    assert result["status"] == "model_architecture_atlas_completed"
    assert result["figure_count"] == 8
    assert result["registered_model_count"] == len(list_models())
    assert result["artifact_count"] == 17
    assert (tmp_path / "atlas_manifest.json").is_file()

    overview = labels["figure_1_model_registry_overview"]
    assert all(overview.count(name) == 1 for name in list_models())
    poster = labels["figure_0_model_architecture_poster"]
    assert any(f"{len(list_models())} registered models" in text for text in poster)
    full_cell = labels["figure_5_full_cell_upgrades"]
    for name, stage in (
        ("global_local_region_query_v1", "cross-attention"),
        ("global_local_spectral_basis_v1", "spectral basis"),
        ("hybrid_bloch_pwe_gl_v1", "Bloch PWE"),
    ):
        assert any(text.endswith(name) for text in full_cell)
        assert stage in full_cell
    inverse = labels["figure_7_component_and_inverse_models"]
    assert any(text.startswith("periodic_seam_dit") for text in inverse)
    assert "circular 3x3" in inverse


def test_model_architecture_atlas_rejects_unknown_format(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Unsupported model-atlas figure formats"):
        model_architecture_atlas.build_model_architecture_atlas(
            output_dir=tmp_path,
            formats=("eps",),
        )
