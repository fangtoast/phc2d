"""Regression checks for portable native-comparison figure exports.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree

from phc2d.plot.native_comparison import main, render_native_comparison


def test_import_does_not_load_matplotlib():
    subprocess.run(
        [sys.executable, "-c", "import sys, phc2d.plot.native_comparison; assert 'matplotlib' not in sys.modules"],
        check=True,
    )


def test_native_comparison_writes_all_formats_from_curated_csv(tmp_path: Path):
    root = Path(__file__).resolve().parents[1]
    source = root / "docs/reports/assets/global_local_native_comparison_20261012/binary_native_grouped_average_source.csv"
    paths = render_native_comparison(source, tmp_path / "comparison")
    assert {path.suffix for path in paths} == {".png", ".svg", ".pdf"}
    assert all(path.stat().st_size > 1000 for path in paths)
    assert "Bands 2" in (tmp_path / "comparison.svg").read_text(encoding="utf-8")


def test_archived_cli_writes_named_exports_and_restores_font_style(tmp_path: Path):
    import matplotlib

    assets = Path(__file__).resolve().parents[1] / "docs/reports/assets/global_local_native_comparison_20261012"
    source = assets / "graded_native_grouped_average_source.csv"
    with matplotlib.rc_context({"svg.fonttype": "none"}):
        main(["--archived-layout", "--output-dir", str(tmp_path), str(source)])
        assert matplotlib.rcParams["svg.fonttype"] == "none"
    stem = "graded_native_grouped_average_regen"
    assert {p.name for p in tmp_path.iterdir()} == {f"{stem}.{ext}" for ext in ("png", "svg", "pdf")}
    svg = ElementTree.parse(tmp_path / f"{stem}.svg")
    assert not svg.findall(".//{http://www.w3.org/2000/svg}text")
