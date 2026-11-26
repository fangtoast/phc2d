"""Regression tests for Git-tracked repository hygiene.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import subprocess
from pathlib import Path, PurePosixPath


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
VERSIONED_DATA_FILES = {"data/README.md", "data/catalog.yaml"}
VERSIONED_RUN_FILES = {"runs/README.md"}
VERSIONED_REPRESENTATION_REPORTS = {
    "docs/results/representation_benchmark_20260803.md",
    "docs/results/representation_benchmark_20260813.md",
    "docs/results/representation_benchmark_20260817.md",
    "docs/results/representation_benchmark_20260819.md",
    "docs/results/representation_benchmark_20260820.md",
    "docs/results/representation_benchmark_20260821.md",
    "docs/results/representation_benchmark_20260825.md",
}
LOCAL_ONLY_DIRECTORIES = (
    ".agent/",
    ".codex_tmp/",
    ".cursor/",
    "checkpoints/",
    "reference/",
    "site/",
    "tmp/",
)
LOCAL_BINARY_SUFFIXES = {".ckpt", ".h5", ".hdf5", ".npz", ".pt", ".pth"}


def _tracked_files() -> set[str]:
    result = subprocess.run(
        ["git", "ls-files"],
        cwd=REPOSITORY_ROOT,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return {line for line in result.stdout.splitlines() if line}


def test_tracked_tree_excludes_local_artifacts() -> None:
    tracked = _tracked_files()
    offenders = []
    for name in tracked:
        path = PurePosixPath(name)
        if name.startswith(LOCAL_ONLY_DIRECTORIES):
            offenders.append(name)
        elif path.suffix.lower() in LOCAL_BINARY_SUFFIXES:
            offenders.append(name)
        elif (
            name.startswith("docs/results/representation_benchmark_")
            and name.endswith(".md")
            and name not in VERSIONED_REPRESENTATION_REPORTS
        ):
            offenders.append(name)
        elif name.startswith("data/") and name not in VERSIONED_DATA_FILES:
            offenders.append(name)
        elif name.startswith("runs/") and name not in VERSIONED_RUN_FILES:
            offenders.append(name)
    assert offenders == []


def test_metadata_allowlist_remains_versioned() -> None:
    tracked = _tracked_files()
    assert VERSIONED_DATA_FILES | VERSIONED_RUN_FILES <= tracked
