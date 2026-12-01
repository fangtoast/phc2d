"""Fingerprint the frozen MPB solver implementation and environment archive.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations

import hashlib
from pathlib import Path


def solver_protocol_identity(root: Path, environment_sha256: str) -> dict:
    """Hash MPB adapters and geometry/grid code used by full-cell mask replay."""
    if len(environment_sha256) != 64 or any(c not in '0123456789abcdef' for c in environment_sha256):
        raise ValueError('invalid solver environment hash')
    base = root / 'src/phc2d'
    paths = sorted([*(base / 'solvers').rglob('*.py'), *(base / 'generators').rglob('*.py'),
                    *(base / 'physics').rglob('*.py'), *(base / 'data').glob('full_cell_*.py'),
                    base / 'replay/generated_masks.py'])
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.relative_to(base).as_posix().encode() + b'\0')
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return {'environment_archive_sha256': environment_sha256, 'solver_source_sha256': digest.hexdigest()}
