"""Regression tests for the documentation navigation assets.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

from pathlib import Path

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


def test_navigation_initializes_before_math_and_diagram_assets() -> None:
    config = (REPOSITORY_ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    navigation_index = config.index("  - assets/javascripts/navigation.js")
    script_indices = [
        config.index("  - assets/javascripts/mathjax.js"),
        config.index("  - https://cdn.jsdelivr.net/npm/mermaid"),
    ]

    assert navigation_index < min(script_indices)


def test_navigation_preserves_accessibility_and_motion_preferences() -> None:
    script = (REPOSITORY_ROOT / "docs/assets/javascripts/navigation.js").read_text(
        encoding="utf-8"
    )
    stylesheet = (REPOSITORY_ROOT / "docs/assets/stylesheets/extra.css").read_text(
        encoding="utf-8"
    )

    assert 'setAttribute("aria-expanded"' in script
    assert "prefers-reduced-motion: reduce" in script
    assert "requestAnimationFrame" in script
    assert "sessionStorage" in script
    assert "height 180ms" in stylesheet
    assert "@media (prefers-reduced-motion: reduce)" in stylesheet


def test_research_routes_are_reachable_once_from_navigation() -> None:
    nav = _load_mkdocs_config()["nav"]
    assert isinstance(nav, list)
    research_routes = _flatten_nav_paths(_find_nav_group(nav, "研究路线"))
    all_paths = _flatten_nav_paths(nav)
    expected_pages = {
        "概念/项目全景.md",
        "方法/正向与查询代理.md",
        "planning/生成式逆向/逆向设计研究方案.md",
        "planning/鲁棒带隙逆向/研究总方案.md",
        "collaboration.md",
    }

    assert expected_pages.issubset(research_routes)
    for path in expected_pages:
        assert all_paths.count(path) == 1, path
        assert (REPOSITORY_ROOT / "docs" / path).is_file(), path


def test_evidence_navigation_uses_indices_and_a_small_current_whitelist() -> None:
    nav = _load_mkdocs_config()["nav"]
    assert isinstance(nav, list)
    evidence = set(_flatten_nav_paths(_find_nav_group(nav, "实验与证据库")))

    assert evidence == {
        "results/README.md",
        "results/forward/README.md",
        "results/inverse/README.md",
        "results/data-provenance/README.md",
        "results/field-physics/README.md",
        "results/V2-10k正式结果.md",
        "results/全胞数据正式结果.md",
        "results/forward/EXP-FWD-032-单域分支消融.md",
        "results/forward/EXP-FWD-023-七种训练制度十二域完整结果.md",
        "results/inverse/EXP-INV-016-独立来源与物理反馈结果.md",
        "results/inverse/EXP-INV-020-条件扩散与物理复核.md",
        "results/field-physics/EXP-PHY-007-validation带隙标签门.md",
    }


def test_planning_navigation_uses_topic_indices() -> None:
    nav = _load_mkdocs_config()["nav"]
    assert isinstance(nav, list)
    planning = set(_flatten_nav_paths(_find_nav_group(nav, "计划与治理")))

    assert planning == {
        "planning/README.md",
        "planning/仓库治理与维护.md",
        "planning/时间线.md",
        "planning/早期研究索引.md",
        "planning/full_cell_forward_inverse_training/README.md",
        "planning/数据验证/README.md",
        "planning/项目代码结构重构/README.md",
        "planning/全胞逆向索引.md",
        "planning/生成式逆向/README.md",
        "planning/reference/README.md",
        "conventions.md",
    }


def test_maintenance_api_and_history_snapshot_are_navigable() -> None:
    nav = _load_mkdocs_config()["nav"]
    assert isinstance(nav, list)
    paths = _flatten_nav_paths(nav)
    expected = {
        "指南/维护与发布.md",
        "参考/公共API与兼容性.md",
        "reports/项目地图历史快照_20261126.md",
    }

    assert expected <= set(paths)
    for path in expected:
        assert paths.count(path) == 1
        assert (REPOSITORY_ROOT / "docs" / path).is_file()
