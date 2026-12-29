"""Execute the reference pages against the shipped synthetic configuration."""

import json
from pathlib import Path
import re
import shlex
import shutil

import pytest

from phc2d.cli import main


ROOT = Path(__file__).resolve().parents[1]


def _blocks(page, language):
    text = (ROOT / "docs/参考" / page).read_text(encoding="utf-8")
    return re.findall(rf"^```{language}\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)


@pytest.fixture
def synthetic(tmp_path, monkeypatch, capsys):
    config = tmp_path / "configs/smoke"
    config.mkdir(parents=True)
    for name in ("synthetic_dataset.yaml", "forward_synthetic_res_mlp.yaml"):
        shutil.copyfile(ROOT / "configs/smoke" / name, config / name)
    monkeypatch.chdir(tmp_path)
    commands = _blocks("CLI与配置.md", "bash")[0].splitlines()
    assert commands[0] == _blocks("API.md", "bash")[0].strip()
    generated, inspected = commands
    main(shlex.split(generated)[3:])
    manifest = json.loads(capsys.readouterr().out)
    assert manifest["evidence_status"] == "synthetic_nonphysical_smoke"
    assert manifest["Wh_shape"] == [24, 9, 4]
    main(shlex.split(inspected)[3:])
    schema = json.loads(capsys.readouterr().out)
    assert schema["kind"] == "npz_forward"
    assert schema["wh_shape"] == manifest["Wh_shape"]
    assert schema["splits"] == {"idx_train": 16, "idx_val": 4, "idx_test": 4}


@pytest.mark.parametrize("page", ["API.md", "CLI与配置.md", "TargetSpec.md", "数据模式与运行产物.md"])
def test_reference_output(page, synthetic, capsys):
    exec(compile(_blocks(page, "python")[0], page, "exec"), {})
    assert capsys.readouterr().out == _blocks(page, "text")[0]


def test_api_forward_shape(synthetic):
    pytest.importorskip("torch")
    namespace = {}
    for block in _blocks("API.md", "python"):
        exec(compile(block, "API.md", "exec"), namespace)
    assert tuple(namespace["prediction"].shape) == (4, 9, 4)


def test_gap_and_home_examples_match_the_displayed_results(capsys):
    for path in ("开始/从能带判断设计是否合格.md", "index.md"):
        content = (ROOT / "docs" / path).read_text(encoding="utf-8")
        ns = {}
        for code in re.findall(r"^```python\n(.*?)^```$", content, re.M | re.S):
            exec(compile(code, path, "exec"), ns)
        expected = "".join(re.findall(r"^```text\n(.*?)^```$", content, re.M | re.S))
        assert expected and capsys.readouterr().out == expected
        if path == "index.md":
            bounds = re.findall(r'data-low="([^"]+)" data-high="([^"]+)"', content)
            assert list(ns["gaps"].values()) == [(float(lo), float(hi)) for lo, hi in bounds]
        else:
            assert ns["check"](ns["bands"][:2], 0.471)
            assert not ns["check"](ns["bands"], 0.471)
            capsys.readouterr()
