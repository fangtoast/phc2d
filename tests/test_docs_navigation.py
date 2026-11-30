"""Regression tests for the documentation navigation assets.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from pathlib import Path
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


def test_five_tabs_link_the_domain_plans_and_results() -> None:
    config = _load_mkdocs_config()
    nav = config["nav"]
    assert [next(iter(group)) for group in nav] == [
        "快速开始", "概念与方法", "核心参考", "研究规划", "实验结果",
    ]
    paths = _flatten_nav_paths(nav)
    assert len(paths) == len(set(paths))
    domains = ("forward", "inverse", "data", "engineering")
    planning = _flatten_nav_paths(_find_nav_group(nav, "研究规划"))
    results = _flatten_nav_paths(_find_nav_group(nav, "实验结果"))
    for domain in domains:
        assert f"{domain}/README.md" in paths
        assert f"{domain}/planning/README.md" in planning
        assert f"{domain}/results.md" in results
    assert "参考/TargetSpec.md" in paths
    assert "not_in_nav" not in config
    assert not any("/EXP-" in path for path in paths)
    for path in paths:
        assert (REPOSITORY_ROOT / "docs" / path).is_file(), path


def test_material_uses_chinese_search_and_local_math() -> None:
    config = _load_mkdocs_config()
    assert config["theme"]["name"] == "material"
    assert config["theme"]["language"] == "zh"
    assert {"navigation.tabs", "navigation.indexes"} <= set(config["theme"]["features"])
    assert "navigation.expand" not in config["theme"]["features"]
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
    import re

    root = Path(__file__).resolve().parents[1]
    page = root / "docs/参考/核心代码导航.md"
    names = re.findall(r"`(phc2d(?:\.[a-zA-Z_][a-zA-Z_0-9]*)+)`", page.read_text(encoding="utf-8"))
    assert names
    for name in names:
        path = root / "src" / Path(*name.split("."))
        assert path.with_suffix(".py").is_file() or (path / "__init__.py").is_file(), name
