"""Validation for the Git-tracked catalog of local scientific datasets.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import hashlib
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any

import yaml


_REQUIRED_FIELDS = ("path", "category", "format", "sample_count", "status")
_LIFECYCLES = {"active", "frozen", "superseded", "rebuildable"}


def load_data_catalog(path: Path) -> dict[str, Any]:
    """Load one YAML data catalog without opening any referenced dataset."""

    catalog_path = Path(path)
    with catalog_path.open("r", encoding="utf-8") as stream:
        payload = yaml.safe_load(stream)
    if not isinstance(payload, dict):
        raise ValueError("catalog root must be a mapping")
    return payload


def _repository_path(value: Any) -> PurePosixPath | None:
    if not isinstance(value, str) or not value.strip() or "\\" in value:
        return None
    path = PurePosixPath(value)
    if path.is_absolute() or PureWindowsPath(value).is_absolute() or ".." in path.parts:
        return None
    return path


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def audit_data_catalog(
    path: Path, *, check_local: bool = False, repository_root: Path | None = None
) -> dict[str, Any]:
    """Validate catalog metadata and optionally verify files under a data workspace root."""

    catalog_path = Path(path)
    errors: list[str] = []
    datasets: list[Any] = []
    try:
        payload = load_data_catalog(catalog_path)
        if not isinstance(payload.get("schema_version"), str):
            errors.append("catalog missing field schema_version")
        datasets = payload.get("datasets", [])
        if not isinstance(datasets, list):
            errors.append("catalog datasets must be a list")
            datasets = []
    except (OSError, ValueError, yaml.YAMLError) as exc:
        errors.append(f"catalog load failed: {exc}")

    seen: set[str] = set()
    checked = 0
    local_failures = 0
    data_root = (
        Path(repository_root).resolve()
        if repository_root is not None
        else catalog_path.resolve().parent.parent
    )
    for index, entry in enumerate(datasets):
        prefix = f"dataset[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{prefix} must be a mapping")
            continue
        for field in _REQUIRED_FIELDS:
            if field not in entry:
                errors.append(f"{prefix} missing field {field}")
        relative = _repository_path(entry.get("path"))
        raw_path = entry.get("path")
        if relative is None:
            errors.append(f"{prefix} invalid repository-relative path: {raw_path}")
            continue
        if relative.as_posix() in seen:
            errors.append(f"{prefix} duplicate path: {relative.as_posix()}")
        seen.add(relative.as_posix())
        for field in ("category", "format", "status"):
            if field in entry and (not isinstance(entry[field], str) or not entry[field].strip()):
                errors.append(f"{prefix} field {field} must be a non-empty string")
        for field in ("sample_count", "bytes"):
            if field in entry and (
                isinstance(entry[field], bool)
                or not isinstance(entry[field], int)
                or entry[field] < 0
            ):
                errors.append(f"{prefix} field {field} must be a non-negative integer")
        lifecycle = entry.get("lifecycle")
        if lifecycle is not None and lifecycle not in _LIFECYCLES:
            errors.append(f"{prefix} unsupported lifecycle: {lifecycle}")
        checksum = entry.get("sha256")
        if checksum is not None and (
            not isinstance(checksum, str)
            or len(checksum) != 64
            or any(character not in "0123456789abcdef" for character in checksum.lower())
        ):
            errors.append(f"{prefix} sha256 must contain 64 hexadecimal characters")
        manifest = entry.get("manifest")
        manifest_path = _repository_path(manifest) if manifest is not None else None
        if manifest is not None and manifest_path is None:
            errors.append(f"{prefix} invalid manifest path: {manifest}")

        if not check_local:
            continue
        checked += 1
        errors_before = len(errors)
        data_path = data_root / relative
        if not data_path.is_file():
            errors.append(f"{prefix} missing data: {relative.as_posix()}")
        else:
            if "bytes" in entry and isinstance(entry["bytes"], int):
                actual_bytes = data_path.stat().st_size
                if actual_bytes != entry["bytes"]:
                    errors.append(
                        f"{prefix} bytes mismatch: expected {entry['bytes']}, got {actual_bytes}"
                    )
            if isinstance(checksum, str) and len(checksum) == 64:
                actual_sha256 = _file_sha256(data_path)
                if actual_sha256 != checksum.lower():
                    errors.append(
                        f"{prefix} sha256 mismatch: expected {checksum}, got {actual_sha256}"
                    )
        if manifest_path is not None and not (data_root / manifest_path).is_file():
            errors.append(f"{prefix} missing manifest: {manifest_path.as_posix()}")
        if len(errors) > errors_before:
            local_failures += 1

    return {
        "status": "fail" if errors else "pass",
        "errors": errors,
        "dataset_count": len(datasets),
        "local_checks": {
            "enabled": check_local,
            "checked": checked,
            "failures": local_failures,
        },
    }
