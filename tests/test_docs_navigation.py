"""Regression tests for the documentation navigation assets.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess

import pytest
import yaml


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


def _load_mkdocs_config() -> dict[str, object]:
    text = (REPOSITORY_ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    text = text.replace(
        "!!python/name:pymdownx.superfences.fence_div_format", "fence_div_format"
    )
    return yaml.safe_load(text)


def _find_nav_group(nav: list[object], title: str) -> list[object]:
    for item in nav:
        if isinstance(item, dict) and title in item:
            value = item[title]
            assert isinstance(value, list)
            return value
    raise AssertionError(f"missing navigation group: {title}")


def _flatten_nav_paths(items: list[object]) -> list[str]:
    paths: list[str] = []
    for item in items:
        if isinstance(item, str):
            paths.append(item)
        elif isinstance(item, dict):
            for value in item.values():
                if isinstance(value, str):
                    paths.append(value)
                elif isinstance(value, list):
                    paths.extend(_flatten_nav_paths(value))
    return paths


def test_book_navigation_groups_articles_under_chapters() -> None:
    config = _load_mkdocs_config()
    nav = config["nav"]
    assert [next(iter(group)) for group in nav] == [
        "开始使用", "数据建设", "正向预测", "逆向设计", "物理验证", "参考手册",
        "研究索引", "工程维护",
    ]
    paths = _flatten_nav_paths(nav)
    assert len(paths) == len(set(paths))
    domains = {
        "数据建设": "data", "正向预测": "forward", "逆向设计": "inverse",
        "物理验证": "physics", "工程维护": "engineering",
    }
    for chapter in nav:
        chapter_title, entries = next(iter(chapter.items()))
        overview = next(iter(entries[0].values()))
        assert isinstance(overview, str)
        for group in entries[1:]:
            articles = next(iter(group.values()))
            assert articles and all(isinstance(next(iter(article.values())), str) for article in articles)
        if chapter_title in domains:
            domain = domains[chapter_title]
            assert overview == f"{domain}/README.md"
            assert f"{domain}/planning/README.md" in _flatten_nav_paths(entries)
            assert f"{domain}/results.md" in _flatten_nav_paths(entries)
    start = _find_nav_group(nav, "开始使用")
    assert "开始/第一次正向预测.md" in _flatten_nav_paths(_find_nav_group(start, "首次使用"))
    inverse = _find_nav_group(nav, "逆向设计")
    assert _flatten_nav_paths(_find_nav_group(inverse, "复算与进展")) == [
        "指南/MPB回放已有候选.md", "inverse/results.md", "inverse/evidence/README.md",
        "inverse/planning/README.md",
    ]
    reference = _find_nav_group(nav, "参考手册")
    assert "参考/TargetSpec.md" in _flatten_nav_paths(_find_nav_group(reference, "接口与配置"))
    assert "not_in_nav" not in config
    assert not any("/EXP-" in path for path in paths)
    for path in paths:
        assert (REPOSITORY_ROOT / "docs" / path).is_file(), path


def test_homepages_link_the_same_task_destinations() -> None:
    paths = (
        "开始/第一次正向预测.md",
        "指南/MPB回放已有候选.md",
        "指南/逆向候选与回放.md",
        "结果/README.md",
        "inverse/planning/README.md",
        "参考/README.md",
    )
    for page in ("docs/index.md", "docs/README.md"):
        content = (REPOSITORY_ROOT / page).read_text(encoding="utf-8")
        for path in paths:
            assert f"]({path})" in content, (page, path)


def test_shared_planning_nav_links_overview_and_history() -> None:
    nav = _load_mkdocs_config()["nav"]
    research = _find_nav_group(nav, "研究索引")
    assert _find_nav_group(research, "结果与复现")[-1] == {"研究规划总览": "planning/README.md"}
    assert "planning/历史计划索引.md" in _flatten_nav_paths(_find_nav_group(research, "历史记录"))
    shared = REPOSITORY_ROOT / "docs/planning"
    active_pages = [
        path for path in shared.rglob("*.md")
        if re.search(r"^plan_state:[ \t]+active[ \t]*$", path.read_text(encoding="utf-8"), re.MULTILINE)
    ]
    assert active_pages == []


def test_material_uses_chinese_search_and_local_math() -> None:
    config = _load_mkdocs_config()
    assert config["theme"]["name"] == "material"
    assert config["theme"]["language"] == "zh"
    features = set(config["theme"]["features"])
    assert {"navigation.path", "navigation.footer", "toc.follow", "content.code.copy"} <= features
    assert features.isdisjoint({"navigation.tabs", "navigation.expand", "navigation.indexes", "toc.integrate"})
    toc = next(extension["toc"] for extension in config["markdown_extensions"] if "toc" in extension)
    assert toc["toc_depth"] == "2-3"
    assert "src/phc2d" in config["watch"]
    search = next(plugin["search"] for plugin in config["plugins"] if "search" in plugin)
    assert set(search["lang"]) == {"zh", "en"}
    assert "src/phc2d/reporting/site_links.py" in config["hooks"]
    scripts = config["extra_javascript"]
    assert scripts.index("assets/javascripts/mathjax.js") < scripts.index(
        "assets/javascripts/mathjax-vendor/tex-svg-full.js"
    )
    assert "assets/javascripts/redirect.js" in scripts
    assert "assets/javascripts/search-input.js" in scripts
    local_mermaid = "assets/javascripts/mermaid-vendor/mermaid.min.js"
    assert scripts.index(local_mermaid) < scripts.index("assets/javascripts/mermaid.js")
    assert (REPOSITORY_ROOT / "docs" / local_mermaid).is_file()
    assert not any("mermaid" in path and "://" in path for path in scripts)


def test_generated_targetspec_matches_public_constructor(tmp_path: Path) -> None:
    pytest.importorskip("mkdocstrings_handlers.python")
    from dataclasses import fields
    from mkdocs.commands.build import build
    from mkdocs.config import load_config
    from phc2d.data import TargetSpec

    docs = tmp_path / "docs"
    docs.mkdir()
    page = REPOSITORY_ROOT / "docs/参考/TargetSpec.md"
    (docs / "index.md").write_text(page.read_text(encoding="utf-8"), encoding="utf-8")
    (docs / "公共API与兼容性.md").write_text("# 公共 API\n", encoding="utf-8")
    api = next(
        settings for settings in _load_mkdocs_config()["plugins"] if "mkdocstrings" in settings
    )
    handler = api["mkdocstrings"]["handlers"]["python"]
    assert handler["options"]["allow_inspection"] is False
    handler["paths"] = [str(REPOSITORY_ROOT / "src")]
    config_path = tmp_path / "mkdocs.yml"
    config_path.write_text(yaml.safe_dump({
        "site_name": "API", "theme": "material", "plugins": [api],
    }), encoding="utf-8")
    build(load_config(str(config_path)))

    html = (tmp_path / "site/index.html").read_text(encoding="utf-8")
    assert 'id="phc2d.data.TargetSpec"' in html
    assert 'class="doc-signature' in html
    signature = html.split('class="doc-signature', 1)[1].split("</pre>", 1)[0]
    for field in fields(TargetSpec):
        assert field.name in signature
    assert "Number of sampled wave vectors" in html
    assert "Metadata for the scaling or normalization" in html


@pytest.mark.parametrize(
    ("page_name", "commands"),
    [
        ("MPB回放已有候选.md", ["replay mpb"]),
        ("逆向候选与回放.md", ["inverse sample", "inverse rerank"]),
    ],
)
def test_guide_cli_commands_are_available(
    page_name: str, commands: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    from phc2d.cli import main

    guide = (REPOSITORY_ROOT / "docs/指南" / page_name).read_text(encoding="utf-8")
    documented = re.findall(r"^python -m phc2d\.cli (.+?) --config ", guide, re.MULTILINE)
    assert documented == commands
    for command in documented:
        with pytest.raises(SystemExit) as exc:
            main([*command.split(), "--help"])
        assert exc.value.code == 0
        assert "--config" in capsys.readouterr().out


def test_legacy_replay_section_links_to_the_new_guide() -> None:
    guide = REPOSITORY_ROOT / "docs/指南/逆向候选与回放.md"
    section = guide.read_text(encoding="utf-8").split("## real-MPB replay\n", 1)[1]
    assert "](MPB回放已有候选.md)" in section.split("\n## ", 1)[0]


def test_first_forward_tutorial_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pytest.importorskip("torch")
    import numpy as np

    from phc2d.cli import main

    page = REPOSITORY_ROOT / "docs/开始/第一次正向预测.md"
    content = page.read_text(encoding="utf-8")
    example_data_config = "configs/smoke/synthetic_dataset.yaml"
    for config in (example_data_config, "configs/smoke/forward_synthetic_res_mlp.yaml"):
        destination = tmp_path / config
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPOSITORY_ROOT / config, destination)
    monkeypatch.chdir(tmp_path)

    command = re.search(r"^python -m phc2d\.cli data make-smoke .+$", content, re.MULTILINE)
    assert command is not None
    main(shlex.split(command.group())[3:])
    blocks = re.findall(r"^```python\n(.*?)^```$", content, re.MULTILINE | re.DOTALL)
    assert len(blocks) == 2
    namespace: dict[str, object] = {}
    for block in blocks:
        exec(compile(block, str(page), "exec"), namespace)

    eval_dir = namespace["eval_dir"]
    assert isinstance(eval_dir, Path)
    metrics = json.loads((eval_dir / "metrics.json").read_text(encoding="utf-8"))
    assert metrics["checkpoint_loaded"] is True
    assert namespace["predicted"].shape == namespace["target"].shape == (4, 9, 4)
    data = namespace["data"]
    assert namespace["sample_id"] == int(data.idx_test[0])
    np.testing.assert_array_equal(namespace["target"][0], data.Wh[namespace["sample_id"]])


def test_redirect_forwards_old_anchor_and_uses_target_without_an_anchor(tmp_path: Path) -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is needed to exercise the browser redirect script")
    script = REPOSITORY_ROOT / "docs/assets/javascripts/redirect.js"
    harness = """
const assert = require("node:assert/strict");
const vm = require("node:vm");
const source = require("node:fs").readFileSync(process.argv[2], "utf8");
for (const anchor of ["#旧锚点", ""]) {
  let result;
  const href = "https://example.org/phc2d/inverse/results.html";
  vm.runInNewContext(source, {
    URL,
    document: { querySelector: () => ({ href }) },
    location: { hash: anchor, replace: value => { result = value; } },
  });
  assert.equal(decodeURI(result), href + anchor);
}
"""
    check = tmp_path / "check.cjs"
    check.write_text(harness, encoding="utf-8")
    subprocess.run([node, str(check), str(script)], check=True)


def test_material_refreshes_keyless_search_after_composition(tmp_path: Path) -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is needed to exercise search input events")
    script = REPOSITORY_ROOT / "docs/assets/javascripts/search-input.js"
    check = tmp_path / "search.cjs"
    check.write_text("""
const assert = require("node:assert/strict");
const vm = require("node:vm");
const input = new EventTarget();
let next = 0;
const timers = new Map();
vm.runInNewContext(require("node:fs").readFileSync(process.argv[2], "utf8"), {
  Event, document: { querySelector: () => input },
  setTimeout: callback => { timers.set(++next, callback); return next; },
  clearTimeout: id => timers.delete(id),
});
let queries = 0;
input.addEventListener("keyup", () => ++queries);
function emit(type, fields) {
  input.dispatchEvent(Object.assign(new Event(type), fields));
}
function flush() {
  for (const callback of Array.from(timers.values())) callback();
}
emit("input", { inputType: "insertFromPaste" });
flush();
assert.equal(queries, 1);
emit("input", { inputType: "insertText" });
emit("keyup");
flush();
assert.equal(queries, 2);
emit("input", { inputType: "insertText" });
emit("compositionstart");
emit("input", { inputType: "insertCompositionText", isComposing: true });
flush();
assert.equal(queries, 2);
emit("compositionend");
emit("input", { inputType: "insertText" });
flush();
assert.equal(queries, 3);
""", encoding="utf-8")
    subprocess.run([node, str(check), str(script)], check=True)


def test_core_navigation_module_names_exist() -> None:
    root = Path(__file__).resolve().parents[1]
    page = root / "docs/参考/核心代码导航.md"
    names = re.findall(r"`(phc2d(?:\.[a-zA-Z_][a-zA-Z_0-9]*)+)`", page.read_text(encoding="utf-8"))
    assert names
    for name in names:
        path = root / "src" / Path(*name.split("."))
        assert path.with_suffix(".py").is_file() or (path / "__init__.py").is_file(), name
