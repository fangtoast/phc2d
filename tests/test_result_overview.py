from pathlib import Path

import pytest

from phc2d.reporting.result_overview import update_result_overview


def test_overview_updates_and_detects_stale_content(tmp_path: Path) -> None:
    output = tmp_path / "docs/结果/README.md"
    output.parent.mkdir(parents=True)
    output.write_text("before\n<!-- result-overview:start -->\n<!-- result-overview:end -->\nafter\n", encoding="utf-8")
    for domain in ("forward", "inverse", "data", "physics", "engineering"):
        page = tmp_path / "docs" / domain / "results.md"
        page.parent.mkdir(parents=True)
        page.write_text("| 结论与条件 | 比较或验收门 | 决定与证据 |\n|---|---|---|\n| 条件 | 比较 | [证据](../results/example.md) |\n", encoding="utf-8")
    with pytest.raises(ValueError, match="stale"):
        update_result_overview(tmp_path, check=True)
    update_result_overview(tmp_path)
    result = output.read_text(encoding="utf-8")
    assert result.startswith("before\n") and result.endswith("\nafter\n")
    assert result.count("[证据](../results/example.md)") == 5
    update_result_overview(tmp_path, check=True)
