"""Run the candidate-ranking tutorial directly from its Markdown.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import shutil
import tempfile

import pytest


def test_inverse_tutorial_reduces_selection_without_resampling(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pytest.importorskip("torch")
    root = Path(__file__).resolve().parents[1]
    guide = root / "docs/指南/逆向候选与回放.md"
    content = guide.read_text(encoding="utf-8")
    example = content.split("<!-- tutorial:start -->", 1)[1].split(
        "<!-- tutorial:end -->", 1
    )[0]
    blocks = re.findall(r"^```python\n(.*?)^```$", example, re.MULTILINE | re.DOTALL)
    assert len(blocks) == 3

    smoke = Path("configs/smoke")
    (tmp_path / smoke).mkdir(parents=True)
    for name in ("synthetic_dataset.yaml", "generative_inverse_tiny_cvae.yaml"):
        shutil.copyfile(root / smoke / name, tmp_path / smoke / name)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    ns = {}
    for block in blocks:
        exec(compile(block, str(guide), "exec"), ns)

    assert ns["data"]["Wh_shape"] == [24, 9, 4]
    assert ns["data"]["rho_shape"] == [24, 36]
    assert ns["first"]["sample_id"] == "synthetic-smoke-0020"
    assert len(ns["winner"]) == 36
    assert ns["run"] != ns["single_run"]
    for key, top_m in (("run", 2), ("single_run", 1)):
        directory = ns[key]
        assert directory.is_relative_to(tmp_path)
        meta = json.loads((directory / "run.meta.json").read_text(encoding="utf-8"))
        assert meta["validation_boundary"] == "inverse_chain_smoke"
        assert meta["resolved_device"] == "cpu"
        assert (directory / "ranked_candidates.csv").is_file()
        records = json.loads((directory / "candidates.json").read_text(encoding="utf-8"))["targets"]
        assert [record["target_index"] for record in records] == [20, 21, 22, 23]
        for record in records:
            assert len(record["raw_candidates"]) == 4
            assert record["selected_indices"] == record["ranked_indices"][:top_m]
            assert len(record["selected_indices"]) == top_m
            assert record["candidates"] == ns["records"][record["local_pos"]]["candidates"]
            errors = record["surrogate_metrics"]["selected_reconstruction_errors"]
            assert len(errors) == top_m and errors == sorted(errors)
