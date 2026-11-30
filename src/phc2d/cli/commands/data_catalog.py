"""CLI adapter for local data-catalog audits.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def configure_catalog_audit(sub: Any) -> None:
    """Register the data-catalog audit command."""

    parser = sub.add_parser(
        "audit-catalog",
        help="Validate dataset metadata without opening large arrays.",
        description=(
            "Validate the Git-tracked data catalog; --check-local additionally checks "
            "local paths, byte counts, and optional SHA-256 hashes."
        ),
    )
    parser.add_argument("--catalog", type=Path, default=Path("data/catalog.yaml"))
    parser.add_argument("--check-local", action="store_true")
    parser.add_argument(
        "--repository-root",
        type=Path,
        default=None,
        help="Workspace containing catalog paths; defaults to the catalog's repository.",
    )
    parser.set_defaults(command="data audit-catalog")


def run_catalog_audit(ns: Any) -> bool:
    """Run the catalog audit when selected by the CLI parser."""

    if ns.command != "data audit-catalog":
        return False
    from phc2d.data.catalog import audit_data_catalog

    result = audit_data_catalog(
        ns.catalog, check_local=ns.check_local, repository_root=ns.repository_root
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["status"] != "pass":
        raise SystemExit(1)
    return True
