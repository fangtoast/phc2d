"""Read an immutable JSON object with byte-level SHA-256 verification."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


def read_checked_json(path: str | Path, expected: str) -> tuple[dict[str, Any], str]:
    """Load an immutable JSON object after verifying its declared digest."""
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected:
        raise ValueError("input SHA-256 mismatch")
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError("input must be a JSON object")
    return value, digest
