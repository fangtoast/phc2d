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
from urllib.parse import unquote

import pytest
import yaml

from phc2d.reporting.docs_audit import markdown_front_matter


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


def _page_type(path: str) -> str:
    content = (REPOSITORY_ROOT / "docs" / path).read_text(encoding="utf-8")
    metadata = markdown_front_matter(content)
    assert metadata is not None, path
    return metadata["page_type"]


def test_roadmap_checkboxes_preserve_adjacent_evidence_links() -> None:
    # Otherwise autorefs treats the checkbox and its link as one reference.
    assert "pymdownx.tasklist" in _load_mkdocs_config()["markdown_extensions"]
    markdown = pytest.importorskip("markdown")
    pytest.importorskip("pymdownx.tasklist")
    html = markdown.markdown(
        "- [x] [Evidence](../evidence/result.md)", extensions=["pymdownx.tasklist"]
    )
    assert 'type="checkbox"' in html
    assert '<a href="../evidence/result.md">Evidence</a>' in html


def test_home_and_chapters_share_the_three_level_navigation() -> None:
    config = _load_mkdocs_config()
    nav = config["nav"]
    assert _flatten_nav_paths(nav[0]["项目入门"])[0] == "index.md"
    paths = _flatten_nav_paths(nav)
    assert len(paths) == len(set(paths))
    for chapter in nav:
        groups = next(iter(chapter.values()))
        assert isinstance(groups, list) and groups
        for group in groups:
            articles = next(iter(group.values()))
            assert isinstance(articles, list) and articles
            assert all(isinstance(next(iter(item.values())), str) for item in articles)
    tutorials = config["extra"]["tutorial_path"]
    assert len(tutorials) == len(set(tutorials)) and set(tutorials) <= set(paths)
    assert [_page_type(p) for p in tutorials] == ["tutorial"] * 4 + ["how-to"] * 2
    assert set(tutorials).isdisjoint(config["extra"]["reading_path"])
    for path in paths:
        assert (REPOSITORY_ROOT / "docs" / path).is_file(), path
        assert not Path(path).name.startswith("EXP-"), path
    reading = config["extra"]["reading_path"]
    assert reading[0] == "index.md" and len(reading) > 1
    assert len(reading) == len(set(reading)) and set(reading) <= set(paths)
    assert not any(_page_type(p) in {"plan", "archive", "evidence", "asset-index"} for p in reading)


def test_chapters_surface_the_tasks_and_conclusions_readers_need() -> None:
    nav = _load_mkdocs_config()["nav"]
    tasks = {
        "项目入门": {"开始/第一次正向预测.md", "概念/项目全景.md"},
        "逆向设计": {"指南/逆向候选与回放.md"},
        "物理与器件": {"指南/MPB回放已有候选.md"},
        "研究索引": {"结果/README.md", "planning/README.md", "planning/历史计划索引.md"},
        "参考手册": {"参考/README.md", "参考/TargetSpec.md"},
    }
    for chapter, domain in (
        ("数据建设", "data"), ("正向预测", "forward"), ("逆向设计", "inverse"),
        ("物理与器件", "physics"), ("工程维护", "engineering"),
    ):
        tasks.setdefault(chapter, set()).update({f"{domain}/README.md", f"{domain}/results.md"})
    for chapter, expected in tasks.items():
        entries = _flatten_nav_paths(_find_nav_group(nav, chapter))
        assert expected <= set(entries), chapter
        if chapter != "研究索引":
            assert not any(_page_type(path) == "plan" for path in entries), chapter


def test_homepages_link_the_same_task_destinations() -> None:
    paths = (
        "开始/第一次正向预测.md",
        "指南/MPB回放已有候选.md",
        "指南/逆向候选与回放.md",
        "结果/README.md",
        "概念/项目全景.md",
        "参考/README.md",
    )
    for page in ("docs/index.md", "docs/README.md"):
        content = (REPOSITORY_ROOT / page).read_text(encoding="utf-8")
        for path in paths:
            assert f"]({path})" in content, (page, path)


def test_compatibility_pages_are_search_excluded_and_point_to_a_live_article() -> None:
    docs = REPOSITORY_ROOT / "docs"
    redirects = set()
    for source in docs.rglob("*.md"):
        content = source.read_text(encoding="utf-8")
        if "<div data-phc-redirect" not in content:
            continue
        redirects.add(source.relative_to(docs).as_posix())
        metadata = markdown_front_matter(content)
        assert metadata and metadata["search"]["exclude"] is True, source
        block = content.split("<div data-phc-redirect", 1)[1].split("</div>", 1)[0]
        link = re.search(r"\]\(([^)]+)\)", block)
        assert link, source
        target = source.parent / unquote(link.group(1).partition("#")[0])
        assert target.is_file() and "<div data-phc-redirect" not in target.read_text(encoding="utf-8")
    assert {"方法/全胞双路线.md", "方法/正向与查询代理.md"} <= redirects
    assert redirects.isdisjoint(_flatten_nav_paths(_load_mkdocs_config()["nav"]))


def test_active_plans_are_owned_by_their_domains() -> None:
    shared = REPOSITORY_ROOT / "docs/planning"
    active_pages = [
        path for path in shared.rglob("*.md")
        if re.search(r"^plan_state:[ \t]+active[ \t]*$", path.read_text(encoding="utf-8"), re.MULTILINE)
    ]
    assert active_pages == []


def test_material_uses_chinese_search_and_local_math() -> None:
    config = _load_mkdocs_config()
    assert config["use_directory_urls"] is False
    assert config["strict"] is True
    assert config["theme"]["name"] == "material"
    assert config["theme"]["language"] == "zh"
    features = set(config["theme"]["features"])
    assert {"navigation.path", "navigation.footer", "toc.follow", "content.code.copy"} <= features
    assert {"navigation.tabs", "navigation.sections"} <= features
    assert "toc.integrate" not in features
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


def _run_browser_script(tmp_path: Path, asset: str, harness: str) -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip(f"Node.js is needed to exercise {asset}")
    script = REPOSITORY_ROOT / "docs/assets/javascripts" / asset
    check = tmp_path / "check.cjs"
    check.write_text("""
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const source = fs.readFileSync(process.argv[2], "utf8");
""" + harness, encoding="utf-8")
    subprocess.run([node, str(check), str(script), str(REPOSITORY_ROOT / "docs/index.md")], check=True)


def test_redirect_forwards_old_anchor_and_uses_target_without_an_anchor(tmp_path: Path) -> None:
    _run_browser_script(tmp_path, "redirect.js", """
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
""")


def test_material_refreshes_keyless_search_after_composition(tmp_path: Path) -> None:
    _run_browser_script(tmp_path, "search-input.js", """
const input = new EventTarget();
let next = 0;
const timers = new Map();
vm.runInNewContext(source, {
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
""")


def test_topic_groups_stay_expanded_without_disabling_the_drawer_or_toc(tmp_path: Path) -> None:
    assert "assets/javascripts/sections.js" in _load_mkdocs_config()["extra_javascript"]
    _run_browser_script(tmp_path, "sections.js", """
const title = { control: { checked: false }, removeAttribute(key) { delete this[key]; }, tabindex: 0 };
const group = {
  getAttribute(key) { return key === "aria-labelledby" ? "title" : null; },
  setAttribute(key, value) { this[key] = value; },
};
vm.runInNewContext(source, { document: {
  querySelectorAll(selector) {
    assert.equal(selector, '.md-nav--primary nav[data-md-level="2"]');
    return [group];
  },
  getElementById(id) { return id === "title" ? title : null; },
} });
assert.equal(title.control.checked, true);
assert.equal(title.control.disabled, true);
assert.equal(title.tabindex, undefined);
assert.equal(group["aria-expanded"], "true");
""")


def test_homepage_frequency_examples_and_open_gap_boundaries(tmp_path: Path) -> None:
    assert "assets/javascripts/band-demo.js" in _load_mkdocs_config()["extra_javascript"]
    _run_browser_script(tmp_path, "band-demo.js", r"""
const home = fs.readFileSync(process.argv[3], "utf8");
function element(fields = {}) {
  return Object.assign(new EventTarget(), {
    style: { setProperty(key, value) { this[key] = value; } },
    setAttribute(key, value) { this[key] = value; },
    classList: { add() {}, toggle() {} },
  }, fields);
}
const samples = Array.from(home.matchAll(/data-low="([^"]+)" data-high="([^"]+)"/g),
  ([, low, high], i) => {
    const nodes = { strong: {}, b: { textContent: i === 0 ? "晶胞 A" : "晶胞 B" } };
    return element({ dataset: { low, high }, querySelector: key => nodes[key] });
  });
const choices = Array.from(home.matchAll(/data-set="(\d+)"/g), ([, set]) => element({ dataset: { set } }));
const slider = element(Object.fromEntries(
  Array.from(home.match(/<input[^>]+type="range"[^>]*>/)[0].matchAll(/(\w+)="([^"]+)"/g), m => m.slice(1))
));
const controls = { input: slider, output: {}, ".phc-control": { hidden: true }, ".phc-answer": {} };
const demo = element({
  querySelector: key => controls[key],
  querySelectorAll: key => key === "button" ? choices : samples,
});
vm.runInNewContext(source, { document: { querySelector: key => key === ".phc-demo" ? demo : null } });
assert.equal(controls[".phc-control"].hidden, false);
const hits = () => samples.map(sample => sample.querySelector("strong").textContent === "覆盖");
assert.deepEqual(hits(), [true, true]);
for (const [value, expected] of [["600", [true, false]], ["620", [false, false]], ["570", [true, true]]]) {
  const choice = choices.find(button => button.dataset.set === value);
  choice.dispatchEvent(new Event("click"));
  assert.deepEqual(hits(), expected);
  assert.equal(choice["aria-pressed"], "true");
  assert.equal(slider["aria-valuetext"], "0." + value);
}
samples[0].dataset.low = "0.570";
samples[1].dataset.high = "0.570";
slider.dispatchEvent(new Event("input"));
assert.deepEqual(hits(), [false, false]);
""")


def test_core_navigation_module_names_exist() -> None:
    root = Path(__file__).resolve().parents[1]
    page = root / "docs/参考/核心代码导航.md"
    names = re.findall(r"`(phc2d(?:\.[a-zA-Z_][a-zA-Z_0-9]*)+)`", page.read_text(encoding="utf-8"))
    assert names
    for name in names:
        path = root / "src" / Path(*name.split("."))
        assert path.with_suffix(".py").is_file() or (path / "__init__.py").is_file(), name
