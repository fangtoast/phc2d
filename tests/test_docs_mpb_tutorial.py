"""Check the standalone lesson and its real-MPB output when PyMeep is available.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from pathlib import Path
import re
from xml.etree import ElementTree

import pytest


DOCS = Path(__file__).resolve().parents[1] / "docs"
PAGE = DOCS / "开始/用MPB计算第一张能带图.md"
FIGURE = "mpb-first-bands.svg"


def _example() -> tuple[str, str]:
    text = PAGE.read_text(encoding="utf-8")
    scripts = re.findall(r"^```python\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
    assert len(scripts) == 1
    return text, scripts[0]


def test_first_mpb_lesson_is_self_contained() -> None:
    text, script = _example()
    compile(script, "first_bands.py", "exec")
    assert "tutorial_script: first_bands.py" in text
    assert "python first_bands.py" in text
    assert f"](../assets/figures/{FIGURE})" in text
    svg = ElementTree.parse(DOCS / "assets/figures" / FIGURE)
    assert svg.getroot().tag == "{http://www.w3.org/2000/svg}svg"


def test_first_mpb_lesson_reproduces_both_radii(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    pytest.importorskip("meep.mpb")
    pytest.importorskip("matplotlib")
    import numpy as np

    text, script = _example()
    monkeypatch.chdir(tmp_path)
    namespace = {"__name__": "__main__"}
    exec(compile(script, "first_bands.py", "exec"), namespace)

    assert (tmp_path / FIGURE).is_file()
    assert namespace["target"] == 0.38
    axes = namespace["axes"]
    assert len(axes) == 2
    expected = [(0.28095, 0.41711), (0.24570, 0.34286)]
    for ax, (lower, upper) in zip(axes, expected, strict=True):
        # The horizontal target line has only two points.
        W = np.column_stack([line.get_ydata() for line in ax.lines if len(line.get_xdata()) == 31])
        assert W.shape == (31, 4)
        assert np.isfinite(W).all()
        np.testing.assert_allclose(W[0], W[-1], atol=1e-4)
        assert (W[:, 0].argmax(), W[:, 1].argmin()) == (20, 10)
        np.testing.assert_allclose([W[:, 0].max(), W[:, 1].min()], [lower, upper], atol=5e-4)

    pattern = r"^r/a=(\S+) +shape=\(31, 4\) +L=(\S+) +U=(\S+) +width=(\S+) +hit=(True|False)$"
    printed = re.findall(pattern, capsys.readouterr().out, re.MULTILINE)
    documented = re.findall(pattern, text, re.MULTILINE)
    assert len(printed) == len(documented) == 2
    assert [row[-1] for row in printed] == ["True", "False"]
    for actual, reference in zip(printed, documented, strict=True):
        assert actual[-1] == reference[-1]
        np.testing.assert_allclose(
            np.array(actual[:-1], dtype=float), np.array(reference[:-1], dtype=float), atol=5e-4
        )
