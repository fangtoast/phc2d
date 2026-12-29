"""Build small standalone sites and check their links, reading paths and search."""

import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

import pytest
import yaml

pytest.importorskip("mkdocs")
from mkdocs.commands.build import build
from mkdocs.config import load_config
from mkdocs.exceptions import Abort


HOOK = Path(__file__).resolve().parents[1] / "src/phc2d/reporting/site_links.py"


def test_standalone_links_preserve_sources_and_validate_unknown_targets(tmp_path, caplog):
    repo = tmp_path / "project"
    page = repo / "docs" / "guides" / "index.md"
    source = repo / "experiments" / "晶胞.md"
    source.parent.mkdir(parents=True)
    source.write_text("# An experiment\n", encoding="utf-8")
    job = repo / "jobs" / "replay.sh"
    job.parent.mkdir()
    job.write_text("#!/bin/sh\necho replay\n", encoding="utf-8")
    (job.parent / "local.sh").write_text("# Local setup\n", encoding="utf-8")
    page.parent.mkdir(parents=True)
    page.write_text(
        "[Protocol][source]\n\n[source]: ../../experiments/晶胞.md\n\n"
        "[Replay job](../../jobs/replay.sh)\n\n[Local job](../../jobs/local.sh)\n\n"
        "[Trace](../../runs/20261123/run/metrics.json)\n\n"
        "[Scratch](../../.codex_tmp/analysis.json)\n\n"
        "[Guide](../../docs/usage.md#section)\n\n"
        "[Home](../README.md)\n\n[Directory](../../docs/README.md)\n\n"
        "[Paper](https://example.org/reference)\n\n"
        "`[literal](../../missing.md)`\n",
        encoding="utf-8",
    )
    (repo / "docs" / "usage.md").write_text("# Section\n", encoding="utf-8")
    (repo / "docs" / "README.md").write_text("# GitHub directory\n", encoding="utf-8")
    (repo / "docs" / "index.md").write_text("# Home\n", encoding="utf-8")
    config_file = repo / "mkdocs.yml"
    config_file.write_text(
        f"site_name: Test\nstrict: true\nuse_directory_urls: false\nexclude_docs: |\n  /README.md\n"
        f"hooks:\n  - '{HOOK.as_posix()}'\nvalidation:\n  links:\n    anchors: warn\n",
        encoding="utf-8",
    )
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(["git", "add", "--", "experiments", "jobs/replay.sh"], cwd=repo, check=True)
    build(load_config(str(config_file)))
    site = repo / "site"
    html = (site / "guides/index.html").read_text(encoding="utf-8")
    assert 'href="../repository-source/experiments/%E6%99%B6%E8%83%9E.md.txt"' in html
    assert (site / "repository-source/experiments/晶胞.md.txt").read_bytes() == source.read_bytes()
    assert 'href="../repository-source/jobs/replay.sh.txt"' in html
    assert (site / "repository-source/jobs/replay.sh.txt").read_bytes() == job.read_bytes()
    assert "<code>jobs/local.sh</code>" in html
    assert not (site / "repository-source/jobs/local.sh.txt").exists()
    assert "<code>runs/20261123/run/metrics.json</code>" in html
    assert "<code>.codex_tmp/analysis.json</code>" in html
    assert 'href="../usage.html#section"' in html
    assert 'href="../index.html">Home</a>' in html
    assert 'href="../index.html">Directory</a>' in html
    assert 'href="https://example.org/reference"' in html
    assert "[literal](../../missing.md)" in html
    assert not (site / "runs").exists()

    with page.open("a", encoding="utf-8") as stream:
        stream.write("\n[Typo](../../experiments/missing.md)\n\n[Bad anchor](../usage.md#missing)\n")
    with pytest.raises(Abort):
        build(load_config(str(config_file)))
    assert "experiments/missing.md" in caplog.text
    assert "#missing" in caplog.text


@pytest.fixture(scope="module")
def reading_site(tmp_path_factory):
    pytest.importorskip("material")
    repo = tmp_path_factory.mktemp("reading-site")
    articles = {
        "index.md": "# 首页",
        "inverse/README.md": (
            "# 逆向设计\n\n## 何时计算 **带隙**\n\n## 另一节\n\n## 重复标题\n\n## 重复标题"
        ),
        "inverse/method.md": "---\nsearch:\n  boost: 4\n---\n# 设计方法\n\n## 目标\n\n### 频率",
        "inverse/results.md": "# 逆向结论",
        "forward/results.md": "# 正向结论",
        "data/results.md": "# 数据结论",
        "physics/results.md": "# 物理结论",
        "结果/README.md": "# 研究索引",
        "results/inverse/EXP-INV-037.md": "---\npage_type: evidence\n---\n# EXP-INV-037\n\n原始记录",
        "inverse/evidence/old.md": "---\npage_type: archive\n---\n# 历史记录",
        "results/data-provenance/record.md": "# 数据记录",
        "results/query/record.md": "# 查询记录",
        "结果/EXP-PHY-001.md": "# 物理记录",
        "旧入口.md": (
            "---\nsearch:\n  exclude: true\n---\n# 已迁移 { #plan-moved }\n\n"
            '<div data-phc-redirect markdown="1">\n\n[新入口](inverse/README.md)\n\n</div>\n\n'
            '<a id="plan-moved"></a>\n<a id="何时计算-带隙"></a>\n<a id="重复标题"></a>'
        ),
    }
    for uri, markdown in articles.items():
        source = repo / "docs" / uri
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text(markdown, encoding="utf-8")
    data = {
        "site_name": "Test", "strict": True, "use_directory_urls": False,
        "theme": {"name": "material", "features": [
            "navigation.tabs", "navigation.sections", "navigation.footer", "navigation.path",
        ]},
        "markdown_extensions": ["md_in_html", "attr_list", {"toc": {"toc_depth": "2-3"}}],
        "plugins": ["search"],
        "hooks": [HOOK.as_posix()],
        "nav": [
            {"首页": "index.md"},
            {"逆向设计": [
                {"目标与方法": [{"简介": "inverse/README.md"}, {"设计方法": "inverse/method.md"}]},
                {"复核": [{"结论": "inverse/results.md"}]},
            ]},
            {"研究索引": [{"研究进展": [
                {"当前结论": "结果/README.md"}, {"数据": "data/results.md"},
                {"正向": "forward/results.md"}, {"物理": "physics/results.md"},
            ]}]},
        ],
        # The reading path deliberately differs from menu order.
        "extra": {"reading_path": ["index.md", "inverse/method.md", "inverse/README.md"]},
    }
    config = repo / "mkdocs.yml"
    config.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    build(load_config(str(config)))
    return repo / "site"


def test_material_expands_the_active_sections_and_only_paginates_the_reading_path(reading_site):
    def html(name):
        return (reading_site / name).read_text(encoding="utf-8")

    method = html("inverse/method.html")
    assert 'class="md-tabs__link"' in method
    assert method.count("md-nav__item--section") >= 3  # Chapter and both sibling groups.
    assert 'data-md-level="2"' in method and 'data-md-level="3"' not in method
    assert "目标与方法" in method and "复核" in method
    assert 'class="md-nav md-nav--secondary"' in method
    assert re.search(r'href="inverse/method.html" class="[^"]*md-footer__link--next', html("index.html"))
    assert re.search(r'href="../index.html" class="[^"]*md-footer__link--prev', method)
    assert re.search(r'href="(?:\./)?index.html" class="[^"]*md-footer__link--next', method)
    assert "md-footer__link--next" not in html("inverse/index.html")
    assert "md-footer__link" not in html("inverse/results.html")
    assert "phc-context" not in method


def test_deep_links_preserve_context_without_polluting_search_results(reading_site):
    for name, target in (
        ("results/inverse/EXP-INV-037.html", "../../inverse/results.html"),
        ("inverse/evidence/old.html", "../results.html"),
        ("results/data-provenance/record.html", "../../data/results.html"),
        ("results/query/record.html", "../../forward/results.html"),
        ("结果/EXP-PHY-001.html", "../physics/results.html"),
    ):
        page = unquote((reading_site / name).read_text(encoding="utf-8"))
        assert '<nav class="phc-context"' in page
        assert f'href="{target}">返回' in page
        assert 'href="index.html">研究索引' in page or 'href="../../结果/index.html">研究索引' in page
        assert "md-footer__link" not in page
    redirect = unquote((reading_site / "旧入口.html").read_text(encoding="utf-8"))
    assert 'data-phc-redirect' in redirect and 'href="inverse/index.html">新入口' in redirect
    index = json.loads((reading_site / "search/search_index.json").read_text(encoding="utf-8"))
    records = {unquote(row["location"]): row for row in index["docs"]}
    assert records["inverse/index.html"]["boost"] > 1
    assert records["inverse/method.html"]["boost"] == 4
    assert 0 < records["inverse/evidence/old.html"]["boost"] < 1
    assert "旧入口.html" not in records
    evidence = records["results/inverse/EXP-INV-037.html"]
    assert "EXP-INV-037" in evidence["title"]
    assert "返回" not in evidence["text"] and "原始记录" in evidence["text"].replace("\u200b", "")


def test_migration_aliases_only_target_unique_matching_sections(reading_site):
    notice = (reading_site / "旧入口.html").read_text(encoding="utf-8")
    article = (reading_site / "inverse/index.html").read_text(encoding="utf-8")
    assert notice.count('id="plan-moved"') == 1
    assert re.search(r'<h1 id="[^"]+"><a id="plan-moved"></a>', article)
    assert '<h2 id="_2"><a id="何时计算-带隙"></a>' in article
    assert 'id="另一节"' not in article
    assert 'id="重复标题"' not in article


@pytest.mark.parametrize("path", [["index.md", "absent.md"], ["index.md", "index.md"], ["other.md"]])
def test_rejects_broken_reading_sequences(tmp_path, path):
    from mkdocs.exceptions import BuildError
    from mkdocs.structure.files import get_files
    from mkdocs.structure.nav import get_navigation

    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/index.md").write_text("# Home", encoding="utf-8")
    site = tmp_path / "mkdocs.yml"
    site.write_text(f"site_name: Test\nhooks:\n  - '{HOOK.as_posix()}'\n", encoding="utf-8")
    config = load_config(str(site))
    config.extra["reading_path"] = path
    files = get_files(config)
    with pytest.raises(BuildError, match="extra.reading_path"):
        config.plugins.on_nav(get_navigation(files, config), config=config, files=files)


def test_nested_home_lesson_downloads_and_separate_footers(tmp_path, caplog):
    pytest.importorskip("material")
    docs = tmp_path / "docs"
    (docs / "start").mkdir(parents=True)
    (docs / "index.md").write_text("# Home", encoding="utf8")
    (docs / "intro.md").write_text("# Research", encoding="utf8")
    (docs / "start" / "example.md").write_text(
        "---\ntutorial_script: demo.py\n---\n# Example\n\n"
        "<!-- tutorial:start -->\n\n```python\nn = 4\n```\n\n"
        "```python\nprint(n + 2)\n```\n\n<!-- tutorial:end -->\n\n"
        "```python\nprint(other_script)\n```\n",
        encoding="utf8",
    )
    (docs / "finish.md").write_text("# Finish", encoding="utf8")
    config = {
        "site_name": "Test", "use_directory_urls": False, "strict": True,
        "theme": {"name": "material", "features": [
            "navigation.tabs", "navigation.sections", "navigation.footer",
        ]},
        "hooks": [HOOK.as_posix()],
        "nav": [{"Start": [
            {"Read": ["index.md", "intro.md", "finish.md"]}, {"Learn": ["start/example.md"]},
        ]}],
        "extra": {
            "reading_path": ["index.md", "intro.md"],
            "tutorial_path": ["start/example.md", "finish.md"],
        },
    }
    file = tmp_path / "mkdocs.yml"
    file.write_text(yaml.safe_dump(config), encoding="utf8")
    build(load_config(str(file)))
    site = tmp_path / "site"
    lesson = (site / "start/example.html").read_text(encoding="utf8")
    assert 'href="../examples/demo.py" download="demo.py"' in lesson
    assert (site / "examples/demo.py").read_text(encoding="utf8") == "n = 4\n\nprint(n + 2)\n"
    assert 'aria-current="page">Example' in lesson and "1 / 2" in lesson
    assert re.search(r'href="../finish.html" class="[^"]*md-footer__link--next', lesson)
    assert "md-footer__link--prev" not in lesson
    assert "md-footer__link--next" not in (site / "intro.html").read_text(encoding="utf8")
    home = (site / "index.html").read_text(encoding="utf8")
    assert "md-nav__item--section" in home
    assert home.count('href="finish.html"') == 2

    invalid = load_config(str(file))
    invalid.extra["tutorial_path"].append("intro.md")
    with pytest.raises(Abort):
        build(invalid)
    assert "extra.tutorial_path must not repeat pages" in caplog.text
