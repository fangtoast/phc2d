"""Build a small standalone site and open its repository references."""

from pathlib import Path
import subprocess

import pytest

pytest.importorskip("mkdocs")
from mkdocs.commands.build import build
from mkdocs.config import load_config
from mkdocs.exceptions import Abort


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
    hook = Path(__file__).resolve().parents[1] / "src/phc2d/reporting/site_links.py"
    config_file = repo / "mkdocs.yml"
    config_file.write_text(
        f"site_name: Test\nstrict: true\nuse_directory_urls: false\nexclude_docs: |\n  /README.md\n"
        f"hooks:\n  - '{hook.as_posix()}'\nvalidation:\n  links:\n    anchors: warn\n",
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
