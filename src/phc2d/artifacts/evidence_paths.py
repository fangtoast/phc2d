"""Resolve and record portable paths for campaign evidence."""

from pathlib import Path


def resolve_evidence_path(root: Path, value: str | Path) -> Path:
    """Resolve an input path relative to the recorded repository root."""
    path = Path(value)
    return path if path.is_absolute() else root / path


def relative_evidence_path(root: Path, path: Path) -> str:
    """Record a portable path relative to the root when it lies inside it."""
    try:
        return str(path.resolve().relative_to(root.resolve())).replace("\\", "/")
    except ValueError:
        return str(path.resolve()).replace("\\", "/")
