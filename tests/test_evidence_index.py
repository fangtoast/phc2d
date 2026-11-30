"""Exercise the public evidence-index command against a small research tree.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

import os
import re
from pathlib import Path
from xml.etree import ElementTree

import pytest

from phc2d.cli import main


START = "<!-- evidence-index:start -->"
END = "<!-- evidence-index:end -->"
COMMAND = ["report", "evidence-index", "--domain", "inverse"]
PLAN = "docs/inverse/planning/README.md"
OLD_RECORD = "docs/results/inverse/EXP-INV-022-首次.md"
NEW_RECORD = "docs/inverse/evidence/EXP-INV-022-复验 (A).md"
SHORT_RECORD = "docs/结果/EXP-INV-004-早期.md"
REFERENCE = "docs/results/inverse/EXP-INV-024-预检.md"


def write(root, path, text):
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(text.encode("utf-8"))
    return file


def page(kind="evidence", *, day="2026-10-30", sync="completed", ref=PLAN):
    common = f"""---
title: 比较 | 复验
summary: 未达到原判据。
page_type: {kind}
last_reviewed: 2026-11-30
"""
    if kind == "evidence":
        common += f"""evidence_date: {day}
evidence_level: solver_replay
evidence_status: blocked
planning_sync: {sync}
planning_ref: '{ref}'
"""
    return common + '---\n\n<a id="outcome"></a>\n# 证据\n'


@pytest.fixture
def tree(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    write(tmp_path, PLAN, '<a id="gate"></a>\n# 规划\n')
    write(tmp_path, OLD_RECORD, page())
    write(tmp_path, NEW_RECORD, page(day="2026-11-01", sync="pending", ref=PLAN + "#gate"))
    write(tmp_path, SHORT_RECORD, page())
    write(tmp_path, REFERENCE, page("reference"))
    write(tmp_path, "docs/结果/EXP-FWD-012-正向.md", page())
    write(tmp_path, "docs/results/inverse/旧批次.md", page())
    write(tmp_path, "docs/inverse/evidence/README.md", page("landing"))
    return write(tmp_path, "docs/inverse/results.md", f"# 标题\r\n{START}\r\n{END}\r\n正文\r\n")


def test_writes_deterministic_tables_without_touching_prose_or_check_mode(tree):
    before = tree.read_bytes()
    with pytest.raises(SystemExit, match="stale evidence index"):
        main([*COMMAND, "--check"])
    assert tree.read_bytes() == before
    main(COMMAND)
    generated = tree.read_bytes()
    assert generated.startswith(before.split(START.encode())[0] + START.encode())
    assert generated.endswith(END.encode() + before.split(END.encode())[1])
    assert b"\n" not in generated.replace(b"\r\n", b"")
    table, reference = generated.decode().split("<summary>预检与参考")
    assert '<details markdown="1">\r\n<summary>全部实验记录（3 条）</summary>\r\n\r\n|' in table
    assert table.count("EXP-INV-022-") == 2
    assert "evidence/EXP-INV-022-复验%20%28A%29.md" in table
    assert "../结果/EXP-INV-004-早期.md" in table
    assert "旧批次" not in table and "正向" not in table
    assert "2026-11-30" not in table
    assert table.index("EXP-INV-004") < table.index("EXP-INV-022")
    assert table.index("EXP-INV-022-首次") < table.index("EXP-INV-022-复验")
    assert "solver_replay / blocked" in table
    assert "比较 &#124; 复验" in table and "[pending](planning/README.md#gate)" in table
    assert "预检.md" not in table and "预检.md" in reference
    assert "2026-11-30" in reference and "completed" not in reference
    stamp = tree.stat().st_mtime_ns
    main([*COMMAND, "--check"])
    main(COMMAND)
    assert tree.read_bytes() == generated and tree.stat().st_mtime_ns == stamp


def test_mkdocs_renders_each_collapsed_table(tree):
    pytest.importorskip("mkdocs", reason="the documentation builder is an optional dependency")
    from mkdocs.commands.build import build
    from mkdocs.config import load_config

    main(COMMAND)
    config = write(
        Path.cwd(),
        "mkdocs.yml",
        (
            "site_name: Evidence\nuse_directory_urls: false\n"
            "markdown_extensions: [md_in_html, tables]\nnav:\n  - Results: inverse/results.md\n"
        ),
    )
    build(load_config(config_file=str(config)))
    rendered = (Path("site") / "inverse" / "results.html").read_text(encoding="utf-8")
    sections = [
        ElementTree.fromstring(fragment)
        for fragment in re.findall(r"<details\b[^>]*>.*?</details>", rendered, flags=re.DOTALL)
    ]
    assert [section.findtext("summary") for section in sections] == [
        "全部实验记录（3 条）",
        "预检与参考（1 条）",
    ]
    assert all("open" not in section.attrib for section in sections)
    assert [len(section.findall("./table/tbody/tr")) for section in sections] == [3, 1]


@pytest.mark.parametrize(
    ("changes", "error"),
    [
        ({"ref": PLAN + "#missing"}, "missing planning_ref anchor"),
        ({"ref": "docs/inverse/../结果/EXP-INV-004-早期.md"}, "invalid planning_ref"),
        ({"ref": "https://example.com/planning.md"}, "invalid planning_ref"),
        ({"sync": "done"}, "planning_sync must be"),
        ({"day": "yesterday"}, "invalid evidence_date"),
    ],
)
def test_invalid_metadata_fails_without_regenerating(tree, changes, error):
    before = tree.read_bytes()
    write(Path.cwd(), OLD_RECORD, page(**changes))
    with pytest.raises(SystemExit, match=error):
        main(COMMAND)
    assert tree.read_bytes() == before


def test_closure_must_link_evidence_on_the_checked_line(tree):
    target = "../../results/inverse/EXP-INV-022-首次.md"
    plan = '<a id="gate"></a>\n- [ ] 待验证\n~~~markdown\n- [x] 语法示例\n~~~\n'
    write(Path.cwd(), PLAN, plan + f"- [x] 已比较，[证据]({target}#outcome)。\n")
    main(COMMAND)
    write(
        Path.cwd(),
        PLAN,
        plan + "- [x] 已比较跨方向基线，[正向证据](../../结果/EXP-FWD-012-正向.md#outcome)。\n",
    )
    main([*COMMAND, "--check"])
    for invalid in (
        "- [x] [预检](../../results/inverse/EXP-INV-024-预检.md)",
        f"- [x] 已比较\n[证据]({target})",
        f"- [x] 例文 \x60[证据]({target})\x60",
        f"- [x] [证据]({target}#wrong)",
    ):
        write(Path.cwd(), PLAN, plan + invalid + "\n")
        with pytest.raises(SystemExit, match="closed TODO|missing evidence anchor"):
            main([*COMMAND, "--check"])


def test_generated_region_must_be_unambiguous(tree):
    for invalid in (END + "\n" + START, START + "\n" + END + END):
        tree.write_text(invalid, encoding="utf-8")
        with pytest.raises(SystemExit, match="pair of evidence-index markers"):
            main(COMMAND)
        assert tree.read_text(encoding="utf-8") == invalid


def test_failed_replace_keeps_original_and_cleans_temporary(tree, monkeypatch):
    before = tree.read_bytes()
    children = set(tree.parent.iterdir())

    def fail(source, target):
        raise OSError("simulated write failure")

    monkeypatch.setattr(os, "replace", fail)
    with pytest.raises(SystemExit, match="simulated write failure"):
        main(COMMAND)
    assert tree.read_bytes() == before
    assert set(tree.parent.iterdir()) == children
