"""Immutable bytes and durable single-write records for physical search journals."""

import json
import os
from pathlib import Path
from typing import Any


def journal_bytes(value: Any) -> bytes:
    """Encode using the historical compact, sorted-key journal format."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf8")


def write_once(path: Path, raw: bytes) -> None:
    """Preserve existing records and fail closed after partial writes."""
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
