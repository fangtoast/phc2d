"""Contract tests for the lightweight local data catalog audit.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
import yaml

from phc2d.cli import main as cli_main
from phc2d.data import audit_data_catalog, load_data_catalog


def _entry(path: str = "data/active/example.h5", **overrides: object) -> dict[str, object]:
    entry: dict[str, object] = {
        "path": path,
        "category": "test_fixture",
        "format": "hdf5",
        "sample_count": 2,
        "status": "active",
        "manifest": "data/active/manifest.json",
    }
    entry.update(overrides)
    return entry


def _write_catalog(path: Path, datasets: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(
            {"schema_version": "phc2d.data_catalog.v1", "datasets": datasets},
            allow_unicode=True,
            sort_keys=False,
        ),
        encoding="utf-8",
    )


def test_catalog_loads_and_metadata_audit_does_not_require_local_data(
    tmp_path: Path,
) -> None:
    catalog = tmp_path / "data" / "catalog.yaml"
    _write_catalog(catalog, [_entry()])

    loaded = load_data_catalog(catalog)
    result = audit_data_catalog(catalog)

    assert loaded["schema_version"] == "phc2d.data_catalog.v1"
    assert result == {
        "status": "pass",
        "errors": [],
        "dataset_count": 1,
        "local_checks": {"enabled": False, "checked": 0, "failures": 0},
    }


def test_local_audit_checks_existence_and_optional_sha256(tmp_path: Path) -> None:
    catalog = tmp_path / "data" / "catalog.yaml"
    payload = tmp_path / "data" / "active" / "example.h5"
    payload.parent.mkdir(parents=True)
    payload.write_bytes(b"small test payload")
    manifest = tmp_path / "data" / "active" / "manifest.json"
    manifest.write_text("{}", encoding="utf-8")
    _write_catalog(
        catalog,
        [_entry(sha256=hashlib.sha256(payload.read_bytes()).hexdigest(), bytes=18)],
    )

    result = audit_data_catalog(catalog, check_local=True)

    assert result["status"] == "pass"
    assert result["local_checks"] == {"enabled": True, "checked": 1, "failures": 0}


@pytest.mark.parametrize("path", ["/absolute/data.h5", "../outside.h5", r"C:\data\file.h5"])
def test_catalog_rejects_paths_outside_repository(tmp_path: Path, path: str) -> None:
    catalog = tmp_path / "data" / "catalog.yaml"
    _write_catalog(catalog, [_entry(path=path)])

    result = audit_data_catalog(catalog)

    assert result["status"] == "fail"
    assert any("path" in error and str(path) in error for error in result["errors"])


def test_catalog_reports_duplicate_missing_and_negative_fields(tmp_path: Path) -> None:
    catalog = tmp_path / "data" / "catalog.yaml"
    missing = _entry(path="data/duplicate.h5")
    del missing["status"]
    negative = _entry(path="data/duplicate.h5", sample_count=-1)
    _write_catalog(catalog, [missing, negative])

    result = audit_data_catalog(catalog)

    assert result["status"] == "fail"
    assert any("duplicate path" in error for error in result["errors"])
    assert any("missing field status" in error for error in result["errors"])
    assert any("sample_count" in error for error in result["errors"])


def test_local_audit_reports_missing_files_and_hash_mismatch(tmp_path: Path) -> None:
    catalog = tmp_path / "data" / "catalog.yaml"
    payload = tmp_path / "data" / "active" / "example.h5"
    payload.parent.mkdir(parents=True)
    payload.write_bytes(b"actual")
    _write_catalog(catalog, [_entry(sha256="0" * 64), _entry(path="data/missing.h5")])

    result = audit_data_catalog(catalog, check_local=True)

    assert result["status"] == "fail"
    assert result["local_checks"]["failures"] == 2
    assert any("sha256" in error for error in result["errors"])
    assert any("missing data" in error for error in result["errors"])
    assert any("missing manifest" in error for error in result["errors"])


def test_local_audit_accepts_a_separate_workspace_root(tmp_path: Path) -> None:
    catalog = tmp_path / "metadata" / "catalog.yaml"
    _write_catalog(catalog, [_entry()])
    data_root = tmp_path / "external"
    payload = data_root / "data" / "active" / "example.h5"
    payload.parent.mkdir(parents=True)
    payload.write_bytes(b"external")
    manifest = data_root / "data" / "active" / "manifest.json"
    manifest.write_text("{}", encoding="utf-8")

    result = audit_data_catalog(catalog, check_local=True, repository_root=data_root)

    assert result["status"] == "pass"
    assert result["local_checks"]["checked"] == 1


def test_catalog_audit_fails_closed_on_malformed_yaml(tmp_path: Path) -> None:
    catalog = tmp_path / "data" / "catalog.yaml"
    catalog.parent.mkdir(parents=True)
    catalog.write_text("datasets: [", encoding="utf-8")

    result = audit_data_catalog(catalog)

    assert result["status"] == "fail"
    assert result["dataset_count"] == 0
    assert result["errors"]


def test_catalog_audit_cli_emits_structured_result(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    catalog = tmp_path / "data" / "catalog.yaml"
    _write_catalog(catalog, [_entry()])

    cli_main(["data", "audit-catalog", "--catalog", str(catalog)])

    output = json.loads(capsys.readouterr().out)
    assert output["status"] == "pass"
    assert output["dataset_count"] == 1
